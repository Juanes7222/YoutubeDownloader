import asyncio
from io import StringIO
from unittest.mock import Mock

import pytest
from rich.console import Console

from ytdl_core.cli.arg_parser import parse_args
from ytdl_core.cli.recheck import run_recheck
from ytdl_core.cli.tui import Dashboard
from ytdl_core.cli.tui_events import TerminalEvents
from ytdl_core.cli.tui_session import History, library
from ytdl_core.config import Config
from ytdl_core.core import MusicDownloader
from ytdl_core.state import save_state


def test_recheck_prefers_the_tui_and_requires_decider(monkeypatch):
    monkeypatch.setattr("ytdl_core.cli.commands.interactive_terminal", lambda: True)
    command = ["review", "--recheck-alerts", "--decider"]
    assert parse_args(command).tui
    assert parse_args([*command, "--tui"]).tui
    assert not parse_args([*command, "--cli"]).tui
    with pytest.raises(SystemExit):
        parse_args(["review", "--recheck-alerts"])


def test_recheck_only_clears_matching_alerts_and_binds_verdict_to_local_file(tmp_path):
    artist = "Grupo"
    titles = ["Aceptable", "Otra versión", "Conforme", "Confirmada", "Conflicto"]
    songs = {artist: titles}
    records = {}
    history = History(tmp_path)
    for i, title in enumerate(titles):
        path = tmp_path / f"{title}.mp3"
        path.write_bytes(b"local")
        identifier = str(i).zfill(11)
        row = dict(
            status="downloaded", file_path=str(path), source="youtube", source_title=title,
            final_candidate_id=identifier, decision_needs_review=title != "Conforme",
        )
        if title == "Confirmada":
            row["human_verified"] = True
        if title == "Conflicto":
            row["audio_evidence"] = {"reason": "Versión distinta"}
        records[f"{artist}::{title}"] = row
        candidate = dict(id=identifier, title=title, duration=200, source="youtube", channel=artist)
        history.save([((artist, title), "Descarga", row, [candidate])])
    history.close()
    config = Config()
    save_state({"downloads": records}, tmp_path, config.STATE_FILE)
    state_path = tmp_path / config.STATE_FILE
    previous_state = state_path.read_bytes()
    args = parse_args(["review", "--recheck-alerts", "--decider", "--output", str(tmp_path)])
    dl = MusicDownloader(config=config)

    def select(artist, song, candidates, **kwargs):
        best = dict(
            candidates[0], _decision_provider="Decider", _decision_approved=True,
            _decision_stable=True, _decision_probability=0.95, _decision_threshold=0.35,
        )
        if song == "Otra versión":
            best["id"] = "different"
        return best, [(best, best["_composite_score"], best["_score_breakdown"])]

    dl.decision_classifier = Mock()
    dl.decision_classifier.select.side_effect = select
    output = StringIO()
    run_recheck(args, dl, songs, Console(file=output))
    assert [call.args[1] for call in dl.decision_classifier.select.call_args_list] == titles[:2]
    assert "1 alertas resueltas" in output.getvalue()
    assert state_path.read_bytes() == previous_state
    assert all(path.read_bytes() == b"local" for path in tmp_path.glob("*.mp3"))

    history = History(tmp_path)
    try:
        rechecks = history.rechecks()
        assert set(rechecks) == {(artist, "Aceptable")}
        _, pending = library(args, config, songs, entries=records, rechecks=rechecks)
        assert not pending[artist, "Aceptable"]["suspect"]
        assert pending[artist, "Otra versión"]["suspect"]

        dl.decision_classifier.reset_mock()
        run_recheck(args, dl, songs, Console(file=StringIO()))
        assert [call.args[1] for call in dl.decision_classifier.select.call_args_list] == ["Otra versión"]

        (tmp_path / "Aceptable.mp3").write_bytes(b"changed")
        _, pending = library(args, config, songs, entries=records, rechecks=rechecks)
        assert pending[artist, "Aceptable"]["suspect"]
    finally:
        history.close()


def test_dashboard_runs_recheck_and_refreshes_the_alert_queue(tmp_path, monkeypatch):
    pair = ("Grupo", "Canción")
    path = tmp_path / "cancion.mp3"
    path.write_bytes(b"local")
    row = dict(
        status="downloaded", file_path=str(path), source="youtube", source_title=pair[1],
        final_candidate_id="abcdefghijk", decision_needs_review=True,
    )
    config = Config()
    save_state({"downloads": {"::".join(pair): row}}, tmp_path, config.STATE_FILE)
    history = History(tmp_path)
    history.save([(pair, "Descarga", row, [dict(id="abcdefghijk", source="youtube")])])
    history.close()
    args = parse_args(["review", "--recheck-alerts", "--decider", "--tui", "--output", str(tmp_path)])
    pick = Mock(return_value=0.95)
    monkeypatch.setattr("ytdl_core.cli.recheck.recheck_pick", pick)
    app = Dashboard(args, config, {pair[0]: [pair[1]]}, TerminalEvents(), Mock(config=config))
    resume = Mock()
    monkeypatch.setattr(app, "restore_review_downloads", resume)

    async def scenario():
        async with app.run_test() as pilot:
            for _ in range(40):
                if not app.rechecking:
                    break
                await pilot.pause(0.05)
            assert app.view == 2 and not app.rechecking
            assert app.review.items[pair]["kind"] == "local"
            assert pair not in app.keys
            assert "1 alertas resueltas" in app.last_review

    asyncio.run(scenario())
    pick.assert_called_once()
    resume.assert_not_called()
    assert path.read_bytes() == b"local"
