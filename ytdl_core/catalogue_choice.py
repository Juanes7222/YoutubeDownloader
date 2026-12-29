"""Resolve an abstention using release credits, without claiming an audio match."""

from __future__ import annotations

import csv
import re

from .editions import edition_tags, release_key
from .matching import catalogue_artist_profile, guest, media_id, norm, platform, rule_key

_CATALOGUE = {"ytmusic_api", "ytmusic_album"}
_COLLECTION = re.compile(
    r"\b(?:coleccion|grandes exitos|mejores exitos|exitos de|lo mejor de|greatest hits|"
    r"best of|antologia|recopilacion|\d+ anos de (?:ministerio|carrera))\b"
)


def load_references(path):
    """Only corroborated, unchanged requests. An audit is never a human approval."""
    records: dict[str, set[tuple[str, str]]] = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream, delimiter=";"):
            if row["Resultado"] != "Confirmada" or row["Acción"] != "Conservar":
                continue
            link = re.fullmatch(
                r"https://www\.youtube\.com/watch\?v=([\w-]{11})", row["Enlace"], re.ASCII
            )
            if not link or not re.match(
                r"https://(?:music\.apple\.com|(?:www\.)?deezer\.com)/", row["Otro enlace"]
            ):
                continue
            artist, song = row["Artista solicitado"], row["Canción solicitada"]
            credited = norm(row["Crédito encontrado"])
            profile, _ = catalogue_artist_profile(artist, song, {})
            if norm(song) != norm(row["Título encontrado"]) or not (
                credited == norm(artist) or (profile and not guest(artist) and credited == norm(profile[0]))
            ):
                continue
            if row["Álbum"]:
                key = rule_key(artist, song)
                records.setdefault(key, set()).add((link[1], norm(row["Álbum"])))
    return {key: next(iter(items)) for key, items in records.items() if len(items) == 1}


def _safe(row, threshold):
    dims = row.get("_decision_dimensions") or {}
    # The seven performer categories can split confidence. A lead must
    # outscore both the sum of contrary roles and the uncertainty option.
    lead = dims.get("artist.requested", 0) + dims.get("artist.shared", 0)
    contrary = sum(dims.get("artist." + k, 0) for k in ("guest", "author", "other", "conflict"))
    documented = (
        _catalogue(row)
        and dims.get("song", 0) >= 0.85
        and lead > max(contrary, dims.get("artist.unknown", 0))
    )
    return (
        row.get("_decision_evaluated")
        and row.get("_decision_stable")
        and row.get("_decision_score", 0) >= max(0.75, threshold)
        and dims.get("song", 0) >= 0.7
        and (lead >= 0.65 or documented)
        and row.get("_title_similarity") == 1
        and row.get("_main_title")
        and row.get("duration")
        and media_id(row)
        and not re.search(r"\bao vivo\b", norm(row.get("album") or ""))
        and not row.get("_risk_before_release", row.get("_edition_risk"))
        and not any(
            row.get(k)
            for k in (
                "_role_risk",
                "_language_hint",
                "_language_required",
                "_required_recording",
                "_review_reason",
                "_credit_conflict",
                "_confirmed",
            )
        )
        and set(row.get("_edition_tags") or ()) <= {"live", "acoustic", "remaster"}
    )


def _catalogue(row):
    return (
        row.get("_source") in _CATALOGUE
        and row.get("_artist_credit")
        and row.get("artists")
        and row.get("artist_ids")
        and row["artist_ids"][0]
        and row.get("album")
    )


def prefer_catalogue_release(a, b, metadata, song):
    """Return the reason for preferring a over b, or abstain."""
    if not _catalogue(a) or a["_main_title"] != b["_main_title"]:
        return None
    guests = guest(a["title"]), guest(b["title"])
    if guests[0] != guests[1] and all(guests):
        return None
    if guests[0] != guests[1] and (
        guest(song)
        or guest(metadata.get("artist") or "")
        or norm(a["album"]) != norm(b.get("album") or "")
        or not _catalogue(b)
        or a["artist_ids"] != b["artist_ids"]
    ):
        return None
    for key in ("artist_ids", "recording_id", "language"):
        if a.get(key) and b.get(key) and a[key] != b[key]:
            return None
    if b.get("artists") and [norm(n) for n in a["artists"]] != [norm(n) for n in b["artists"]]:
        return None
    album = norm(a["album"])
    other = norm(b.get("album") or "")
    tags = set(a.get("_edition_tags") or ())
    other_tags = set(b.get("_edition_tags") or ())
    requested = norm(metadata.get("album") or a.get("_reference_album") or "")
    if requested and album != requested:
        return None
    if edition_tags(song, requested) and tags != other_tags:
        return None
    gap = abs(float(a["duration"]) - float(b["duration"]))
    if not _catalogue(b):
        # Prefer a credited album track over an uncredited repost, never
        # reinterpret a conflicting or incomplete catalogue credit.
        if (
            b.get("_source") in {"youtube", "channel", "soundcloud"}
            and tags == other_tags
            and gap <= 3
            and (not other or other == album)
        ):
            return "credited_track"
        return None
    if requested and requested != other:
        return "requested_album"
    years = [str(r.get("year") or "") for r in (a, b)]
    dated = all(re.fullmatch(r"(?:19|20)\d\d", year) for year in years)
    if dated and years[0] > years[1]:
        return None
    if not tags and other_tags and not _COLLECTION.search(album):
        if (gap <= 8 and release_key(album) == release_key(other)) or (
            dated and years[0] < years[1]
        ):
            return "standard_release"
    if tags != other_tags:
        return None
    if album == other:
        if a["_source"] == b["_source"] and (
            not a.get("album_id") or a["album_id"] != b.get("album_id")
        ):
            return None
        if gap > 3 or (dated and years[0] != years[1]):
            return None
        if a.get("album_id") and b.get("album_id") and a["album_id"] != b["album_id"]:
            return None

        # Use stable source priority and ID only for otherwise comparable listings.
        def key(row):
            return (row["_source"] != "ytmusic_album", -row["_heuristic_score"], media_id(row))

        return "catalogue_duration" if key(a) < key(b) else None
    if not _COLLECTION.search(album):
        if _COLLECTION.search(other) and gap <= 5:
            return "album_before_collection"
        if dated and years[0] < years[1] and gap <= 5:
            return "earlier_release"
    return None


def _corroborated_reference(judged, metadata, song, threshold, votes):
    choices = [row for row in judged if row.get("_catalogue_reference")]
    if len(choices) != 1:
        return None
    winner = choices[0]
    directed = votes & {"A", "B"}
    requested_album = norm(metadata.get("album") or winner.get("_reference_album") or "")
    if (
        not _catalogue(winner)
        or not _safe(winner, threshold)
        or (directed and winner.get("_decision_finalist") not in directed)
        or (requested_album and norm(winner["album"]) != requested_album)
        or set(winner.get("_edition_tags") or ()) != set(edition_tags(song, requested_album))
    ):
        return None
    gates = winner.get("_decision_failed_gates")
    if winner.get("_decision_approved") and gates == []:
        return winner
    if gates == ["conflicting_releases"] and winner.get("_release_conflict") and any(
        winner.get("_conflict_with") == media_id(peer) for peer in judged if peer is not winner
    ):
        return winner
    return None


def _resolve(winner, pair, judged, reason, ground, votes):
    comparison = winner.get("_decision_comparison") or {"votes": votes}
    comparison.update(result=ground, abstention=reason)
    winner.update(
        _decision_comparison=comparison,
        _decision_failed_gates=[],
        _decision_eligible=True,
        _decision_approved=True,
        _release_conflict=False,
        _edition_risk=False,
        _fp_risk=True,
        _composite_score=round(winner["_decision_score"] * 100),
    )
    winner["_resolved_peers"] = [
        (platform(row), media_id(row)) for row in pair if row is not winner
    ]
    judged.insert(0, judged.pop(judged.index(winner)))
    return winner


def resolve_catalogue(judged, metadata, song, threshold, reason):
    """Resolve only a catalogue tie or a release-only conflict. Keep all other gates."""
    if reason in {"finalists_unknown", "finalists_inconsistent"}:
        pair = judged[:2]
        if len(pair) != 2 or not all(
            r.get("_decision_approved") and not r.get("_decision_failed_gates") for r in pair
        ):
            return None
        votes = (pair[0].get("_decision_comparison") or {}).get("votes", [])
        directions = set(votes) & {"A", "B"}
        if not votes or set(votes) - {"unknown", "equivalent", "A", "B"} or len(directions) > 1:
            return None
    elif reason == "conflicting_releases":
        pair = [r for r in judged if r.get("_release_conflict")]
        if len(pair) < 2 or any(
            r.get("_decision_failed_gates") != ["conflicting_releases"]
            or not any(
                r.get("_conflict_with") == media_id(other) for other in pair if other is not r
            )
            for r in pair
        ):
            return None
        votes = []
        directions = set()
    else:
        return None
    # The audit documents the exact release independently of the rival listings.
    # A model comparison can be inconclusive between two reposts while a third,
    # corroborated catalogue entry is blocked only by the release conflict.
    if winner := _corroborated_reference(judged, metadata, song, threshold, set(votes)):
        for row in judged:
            if row is not winner and row.get("_decision_eligible"):
                row["_decision_failed_gates"] = ["uncorroborated_release"]
                row["_decision_approved"] = row["_decision_eligible"] = False
                row["_composite_score"] = 0
        return _resolve(winner, pair, judged, reason, "corroborated_release", votes)
    if not all(_safe(r, threshold) for r in pair):
        return None
    for winner in pair:
        if directions and winner.get("_decision_finalist") not in directions:
            continue
        grounds = [
            prefer_catalogue_release(winner, r, metadata, song) for r in pair if r is not winner
        ]
        if all(grounds):
            return _resolve(winner, pair, judged, reason, grounds[0], votes)
    return None
