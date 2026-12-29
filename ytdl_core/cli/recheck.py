"""Reassess saved recordings from their candidate metadata and current rules."""

from __future__ import annotations

import sqlite3
from collections import Counter

from ..active_review import capture_competition
from ..adaptive import trace_selection
from ..editions import unresolved
from ..jev import JevEvaluationError
from ..matching import media_id, platform, rule_key
from ..result import DownloadResult
from ..scorer import rank_results
from ..state import PRESENT_STATUSES
from ..utils import file_matches_hash
from .review_status import manually_confirmed, recheck_signature
from .tui_session import History, library

METADATA_FIELDS = (
    "id", "title", "duration", "channel", "channel_id", "artist", "artists", "artist_ids",
    "album", "album_id", "year", "recording_id", "language",
)


def recheck_pick(dl, pair, entry, candidates, rule):
    local = (platform(entry), media_id(entry))
    raw = [
        {**{k: row[k] for k in METADATA_FIELDS if row.get(k) is not None}, "_source": row["source"]}
        for row in candidates if row.get("source") and row.get("id") and row.get("title")
    ]
    ranked = rank_results(raw, *pair, None, dl.config)
    if not any((platform(row), media_id(row)) == local for row, _, _ in ranked):
        return None
    reference = {k: rule[k] for k in ("album", "language") if rule.get(k)}
    best, judged = dl.decision_classifier.select(
        *pair, [row for row, _, _ in ranked], reference_metadata=reference, runs=dl.decision_runs,
    )
    if (
        not best
        or (platform(best), media_id(best)) != local
        or not best.get("_decision_approved")
        or not best.get("_decision_stable")
        or best.get("_decision_probability", 0) < 0.80
        or unresolved(best)
    ):
        return None
    capture_competition(judged)
    result = DownloadResult(*pair, selection_trace=trace_selection(judged, best, dl.score_threshold))
    dl._apply_decision(result, best)
    return None if result.decision_needs_review else result.decision_probability


class RecheckError(RuntimeError):
    pass


def recheck_alerts(args, dl, songs, progress, *, stop=None):
    if not (args.output / ".ytdl-history.sqlite3").is_file():
        return "No hay historial local de candidatos para reevaluar."
    history = History(args.output)
    try:
        records, pending = library(
            args, dl.config, songs, history=history.manual_choices(), rechecks=history.rechecks(),
        )
        closed = history.song_decisions()
        if history.error:
            raise ValueError(history.error)
        targets = [
            (pair, candidate) for pair, candidate in pending.items()
            if candidate["suspect"] and candidate["path"] and pair not in closed
            and records[pair].get("status") in PRESENT_STATUSES
            and not manually_confirmed(records[pair])
        ]
        progress(f"Archivos con alerta para reevaluar · {len(targets)}")
        stats = Counter()
        for index, (pair, candidate) in enumerate(targets, 1):
            if stop and stop.is_set():
                break
            entry = candidate["entry"]
            rule = dl.config.SELECTION_RULES.get(rule_key(*pair), {})
            audio = entry.get("audio_evidence") or {}
            if (
                set(candidate["audit"]["codes"]) - {"unresolved", "model_veto"}
                or audio.get("reason")
                or (rule.get("reference_audio") and audio.get("verdict") != "match")
                or (not entry.get("fingerprint_verified") and entry.get("fingerprint_confidence"))
                or entry.get("fingerprint_label") == "recording rejected manually"
            ):
                stats["conflict"] += 1
                continue
            candidates = history.choices(pair)
            if history.error:
                raise ValueError(history.error)
            local = (platform(entry), media_id(entry))
            if not local[1] or not any((platform(row), media_id(row)) == local for row in candidates):
                stats["no_history"] += 1
                continue
            signature = recheck_signature(entry, rule)
            if signature is None:
                continue
            progress(f"Decider · {index}/{len(targets)} · {pair[0]} · {pair[1]}")
            score = recheck_pick(dl, pair, entry, candidates, rule)
            if stop and stop.is_set():
                break
            if score is None:
                continue
            if entry.get("md5") and not file_matches_hash(candidate["path"], entry["md5"]):
                continue
            if signature == recheck_signature(entry, rule):
                history.save_recheck(pair, signature, score)
                stats["cleared"] += 1
        return (
            f"{stats['cleared']} alertas resueltas · "
            f"{len(targets) - stats['cleared']} siguen pendientes "
            f"({stats['conflict']} con conflicto previo, {stats['no_history']} sin historial)"
        )
    except (JevEvaluationError, OSError, ValueError, sqlite3.Error) as exc:
        raise RecheckError(f"Reevaluación interrumpida · {exc}") from exc
    finally:
        history.close()


def run_recheck(args, dl, songs, console):
    def progress(message):
        console.print(message, markup=False)

    try:
        progress(recheck_alerts(args, dl, songs, progress))
    except RecheckError as exc:
        raise SystemExit(str(exc)) from exc
