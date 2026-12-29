import pytest

from ytdl_core.config import Config
from ytdl_core.decision_questions import TYPESAFE_DIALECT
from ytdl_core.matching import catalogue_credit_fields
from ytdl_core.question_evidence import inspect_metadata
from ytdl_core.recording import questions_for
from ytdl_core.scorer import rank_results
from ytdl_core.search import _dedup_results, supplement_catalog


MELISSA = "UCrGBSjQ18_Gbqhe2uoCi2GA"
DUO = "UCQnRzuufGxgrRJz8pXEV2Xw"
TRIO = "UC-Zt2k7P2Z5xsFkpKFU-Gpw"


def track(name="Melissa", artist_id=MELISSA, **fields):
    return {
        "id": "abcdefghijk",
        "title": "Mi Pastor",
        "artists": [name],
        "artist_ids": [artist_id],
        "album": "Anhelo oír la voz",
        "duration": 299,
        "_source": "ytmusic_api",
        **fields,
    }


def rank(row, artist="Melissa Quiles", song="Mi Pastor", config=None):
    return rank_results([row], artist, song, None, config or Config())[0][0]


def test_catalogue_alias_provides_credit_to_scorer_and_model():
    row = rank(track())
    assert row["_artist_credit"]
    assert row["_score_breakdown"]["artist_match"] == 100
    assert "_review_reason" not in row
    target = {"artist": "Melissa Quiles"}
    row["_question_evidence"] = inspect_metadata(row, target["artist"], "Mi Pastor", target)
    credit = questions_for(row, TYPESAFE_DIALECT, target)["artist"]["instructions"]["candidate"]
    assert credit["verified_catalogue_name_for_requested_artist"] == "Melissa"


@pytest.mark.parametrize("changes, reason", [
    ({"artist_ids": ["different-profile"]}, "different_credit"),
    ({"artist_ids": []}, "different_credit"),
    ({"_source": "soundcloud"}, "different_credit"),
    ({"artists": ["Melissa", "Otra cantante"], "artist_ids": [MELISSA]}, "different_credit"),
    ({"artists": ["Otra cantante", "Melissa"], "artist_ids": ["other", MELISSA],
      "artist_roles": ["lead", "guest"]}, "not_lead"),
    ({"artist_roles": ["composer"]}, "not_lead"),
    ({"title": "Mi Pastor (feat. Melissa)"}, "guest_only"),
    ({"title": "Mi Pastor (Remix)"}, "unrequested_remix"),
    ({"title": "Mi Pastor (Cover)"}, "unrequested_cover"),
    ({"title": "Mi Pastor (Medley)"}, "unrequested_medley"),
])
def test_alias_does_not_override_performer_or_version_veto(changes, reason):
    row = rank(track(**changes))
    assert row["_review_reason"] == reason
    assert row["_composite_score"] == -9999


def test_formation_requires_unambiguous_catalogue_title():
    duo = track("Dúo Hermanos Devia", DUO)
    trio = track("Trío Hermanos Devia", TRIO)
    cfg = Config(ARTIST_INDEX={
        "duo hermanos devia": {"channel": DUO, "titles": ["Mi Pastor"]},
        "trio hermanos devia": {"channel": TRIO, "titles": ["Otro Título"]},
    })
    assert rank(duo, "Hermanos Devia", config=cfg)["_artist_credit"]
    assert rank(trio, "Hermanos Devia", config=cfg)["_review_reason"] == "different_artist_id"
    cfg.ARTIST_INDEX["trio hermanos devia"]["titles"].append("Mi Pastor")
    for row in (duo, trio):
        assert rank(row, "Hermanos Devia", config=cfg)["_review_reason"] == "ambiguous_artist_profile"


def test_instrumental_still_fails_the_hard_score_gate():
    row = rank(track(title="Mi Pastor (Instrumental)"))
    assert row["_score_breakdown"] == {"hard_reject_instrumental": -9999}
    assert row["_composite_score"] == -9999


def test_missing_ids_keep_their_credit_position_and_cannot_move_on_dedup():
    names, ids = catalogue_credit_fields([{"name": "Otra cantante"}, {"name": "Melissa", "id": MELISSA}])
    assert names == ["Otra cantante", "Melissa"]
    assert ids == [None, MELISSA]
    row = rank(track(artists=names, artist_ids=ids))
    assert row["_role_risk"]
    assert not row["_artist_credit"]
    merged, = _dedup_results([track(), track("Otra Melissa", artist_ids=[])])
    assert merged["artist_ids"] == []
    assert rank(merged)["_review_reason"] == "different_credit"


def test_same_spelling_with_contradictory_catalogue_ids_is_rejected():
    merged, = _dedup_results([track(artist_id="other"), track()])
    assert merged["_credit_conflict"]
    assert rank(merged)["_composite_score"] == -9999


def test_explicit_lead_note_must_name_the_verified_alias_or_requested_artist():
    for name, issues in [("Melissa", []), ("Melissa Reyes", ["conflicting_lead"])]:
        row = rank(track(description=f"Interpretado por: {name}"))
        assert inspect_metadata(row, "Melissa Quiles", "Mi Pastor", {})["issues"] == issues


def test_local_catalogue_recovers_alias_without_pinning_the_track():
    entry = track(_source="ytmusic_album")
    cfg = Config(ARTIST_INDEX={"melissa": {"channel": MELISSA, "tracks": [entry]}})
    rows = supplement_catalog([], "Melissa Quiles", "Mi Pastor", cfg, {}, cache=False)
    row = rank(rows[0], config=cfg)
    assert row["_artist_credit"]
    assert not row["_confirmed"]
