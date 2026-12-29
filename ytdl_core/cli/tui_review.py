"""Manual review is a pass over a list, independent of the download queue."""

from __future__ import annotations

from collections import Counter
from contextlib import suppress
from hashlib import sha256
import json
from pathlib import Path

from rich.text import Text

from ..active_review import priority
from ..matching import media_id, platform, rule_key, playlist_release_conflict
from ..state import PRESENT_STATUSES
from ..utils import format_duration
from .manual import candidate_url
from .review_status import file_missing, manually_confirmed, prior_choice, recording_confirmed
from .tui_detail import FAILURES
from .tui_events import failure_code, plain

RETRYABLE = {"connection_reset", "timeout", "server_error", "http_429"}
UNAVAILABLE = {"http_403", "drm", "unavailable"}
SONG_DECISIONS = {
    "Sin versión": "Ninguna versión satisfactoria",
    "Excluida": "Ya no quiero esta canción",
}


def retry_choice(pair, item, rules, history, candidates):
    """Select an exact, previously approved recording for a missing download."""
    if item["path"] or item["kind"] not in ("failed", "missing"):
        return None
    if item["kind"] == "failed" and item["row"].get("failure_code") not in RETRYABLE:
        return None
    entry = item["entry"]
    rule = rules.get(rule_key(*pair), {})
    options = {f"{platform(row)}:{media_id(row)}": row for row in candidates if media_id(row)}
    actual = f"{platform(entry)}:{media_id(entry)}" if media_id(entry) else None
    if actual and manually_confirmed(entry):
        options[actual] = dict(options.get(actual, {}), id=media_id(entry), source=platform(entry))
    approved = (
        [actual]
        if actual
        else [
            history.get(rule_key(*pair)),
            *(
                event.get("media")
                for event in reversed(rule.get("history", ()))
                if event.get("accepted")
            ),
            *(
                code
                for code in rule.get("accept", ())
                if code == f"youtube:{rule.get('youtube_id')}"
            ),
        ]
    )
    if not actual and len(rule.get("accept", ())) == 1:
        approved.extend(rule["accept"])
    for code in dict.fromkeys(filter(None, approved)):
        source, _, identifier = code.partition(":")
        row = options.get(code, dict(id=identifier, source=source))
        if code in rule.get("reject", ()) or playlist_release_conflict(row, rule):
            continue
        if not (code == actual and manually_confirmed(entry)) and not prior_choice(
            row, pair, rules, history
        ):
            continue
        try:
            candidate_url(row)
        except ValueError:
            continue
        return {"title": entry.get("source_title") or pair[1], **row}
    return None


def review_action(item, retry=None, completed=False, *, failure=None):
    if retry:
        return "Reintentar versión elegida"
    if failure in UNAVAILABLE:
        return "Buscar otra fuente"
    if item["kind"] == "local" and manually_confirmed(item["row"]) and not completed:
        return "Continuar"
    return "Comparar" if item["path"] else "Buscar versiones"


def download_error(exc):
    # Download exceptions may contain signed URLs. Show only public categories.
    code = failure_code({"status": "failed", "reason": str(exc)})
    if code in FAILURES:
        return FAILURES[code][0]
    if "cambió" in str(exc):
        return "El archivo o la ficha cambió. Actualiza con F5."
    if isinstance(exc, OSError):
        return "No se pudo guardar el archivo."
    return "No se pudo descargar o verificar la versión."


def reasons(item):
    if item["kind"] == "local":
        if manually_confirmed(item["row"]):
            return ["Elegida por ti"]
        if item["row"].get("recheck_score") is not None:
            return ["Reevaluada por Decider"]
        return ["Grabación confirmada" if recording_confirmed(item["row"]) else "Sin confirmar"]
    signals = item.get("reasons") or priority(item)[1]
    specific = [
        reason
        for reason in signals
        if reason not in ("revisión pendiente", "La decisión original solicitó revisión")
    ]
    return specific or ["El selector no pudo confirmar esta versión"]


def review_card(pair, item, accent, decision=None, error=None, action=None):
    row = item["row"]
    card = Text()
    card.append(plain(pair[1]) + "\n", "bold")
    card.append(plain(pair[0]) + "\n", accent)
    if decision in SONG_DECISIONS:
        card.append("\n" + SONG_DECISIONS[decision] + "\n", "bold yellow")
        card.append("Fuera de las descargas del TUI\n", "dim")
        if item["path"]:
            card.append("Archivo local conservado\nL  Escuchar\n", "dim")
        if action:
            card.append("\nIntro o S  Retomar canción", accent)
        return card
    if error:
        card.append("\nCAMBIO FALLIDO\n", "bold red")
        card.append(error + "\nC para elegir otra versión\n")
    if decision:
        card.append(
            f"\n{decision} en esta revisión\n", "yellow" if decision == "Rechazada" else "green"
        )
    kind = item["kind"]
    heading = {
        "failed": "DESCARGA FALLIDA",
        "missing": "SIN ARCHIVO",
        "new": "SIN DESCARGA",
        "alert": "POR COMPROBAR",
        "local": "ESTADO",
    }[kind]
    card.append(
        "\n" + heading + "\n",
        "bold " + ("yellow" if kind in ("alert", "missing", "failed") else accent),
    )
    for reason in dict.fromkeys(reasons(item)):
        card.append("• " + plain(reason) + "\n", "")
    if kind == "failed" and row["failure_code"] in FAILURES:
        card.append(FAILURES[row["failure_code"]][1] + "\n", "dim")
    if item["path"]:
        card.append("\nARCHIVO LOCAL\n", "bold " + accent)
        card.append(
            plain(row.get("source_title") or row.get("matched_title") or item["path"].name) + "\n",
            "",
        )
        duration = row.get("duration_seconds")
        info = [
            row.get("channel"),
            row.get("source"),
            format_duration(duration) if duration else "",
        ]
        card.append(" · ".join(plain(v) for v in info if v) + "\n", "dim")
        hint = "L  Escuchar    C  Cambiar versión"
    else:
        hint = "C  Elegir versión    S  Aplazar"
    card.append("\n" + hint, accent)
    if action:
        card.append("\nIntro  " + action + "    I  Detalle", "bold " + accent)
    return card


def review_items(songs, records, entries, pending, failures, attempts=None, *, closed=()):
    """Include retry-only rows, but never import unrelated requests into a list."""
    pairs = (
        [(a, t) for a, titles in songs.items() for t in titles]
        if songs
        else list(dict.fromkeys([*records, *failures, *closed]))
    )
    items = {}
    for pair in pairs:
        key = "::".join(pair)
        row = records.get(pair, {})
        candidate = pending.get(pair)
        if candidate:
            item = dict(candidate)
        else:
            path = Path(row["file_path"]) if row.get("file_path") else None
            item = dict(
                key=key,
                artist=pair[0],
                song=pair[1],
                entry=entries.get(key, {}),
                path=None,
                suspect=False,
            )
            if path and path.is_file():
                with suppress(OSError):
                    stat = path.stat()
                    item.update(path=path, version=(stat.st_size, stat.st_mtime_ns))
        if pair in failures:
            code = failures[pair]
            row = dict(row, status="failed", failure_code=code, reason=None)
            item.update(
                kind="failed",
                attempt=(attempts or {}).get(pair),
                path=None,
                suspect=False,
                reasons=[FAILURES.get(code, ("Fallo de descarga",))[0]],
            )
        elif row.get("status") not in PRESENT_STATUSES and not item["path"]:
            row = dict(row, status="Sin registro")
            item.update(kind="new", reasons=["Sin descarga registrada"])
        elif not item["path"] or file_missing(item.get("audit")):
            item.update(
                kind="missing",
                suspect=True,
                reasons=["El archivo registrado ya no está disponible"],
            )
        else:
            item["kind"] = "alert" if item["suspect"] else "local"
        item["row"] = row
        items[pair] = item
    # Preserve active-review priority among alerts and list order within each group.
    priority = {pair: i for i, pair in enumerate(pending)}
    order = {"missing": 0, "alert": 1, "failed": 2, "new": 3, "local": 4}
    return dict(
        sorted(
            items.items(),
            key=lambda kv: (
                order[kv[1]["kind"]],
                priority.get(kv[0], 0) if kv[1]["kind"] == "alert" else 0,
            ),
        )
    )


def signature(item):
    row = item["row"]
    return [
        item["kind"],
        item.get("attempt"),
        row.get("status"),
        platform(row),
        media_id(row),
        row.get("md5"),
        row.get("timestamp"),
        list(item.get("version") or ()),
        row.get("failure_code"),
        row.get("human_verified"),
        row.get("fingerprint_label"),
        (item.get("audit") or {}).get("codes", []),
    ]


class ReviewPass:
    """Track review progress and decisions about whole songs."""

    def __init__(self, args, history, songs):
        self.history = history
        source = str(args.file.resolve()) if args.file else json.dumps(songs, sort_keys=True)
        self.key = "review:" + sha256(source.encode()).hexdigest()
        self.scope = getattr(args, "review_scope", None) or "partial"
        self.items = {}
        self.done = {}
        self.closed = {}
        self.downloads = {}
        self.active = None
        self.external = set()
        self.errors = {}
        self.deferred = set()
        self.partial = set()
        self.loaded = False

    def load(self, items, external=None, *, closed=None):
        saved = self.history.preference(self.key) if not self.loaded else self.snapshot()
        self.loaded = True
        self.items = items
        self.external = set(external or {})
        if external:
            self.items.update(external)
        self.done.clear()
        self.closed = closed or {}
        self.deferred.clear()
        self.partial = {
            p
            for p, item in items.items()
            if p not in self.external
            and (
                item["kind"] in ("alert", "failed", "missing")
                or p in self.errors
                or p in self.closed
            )
        }
        for pair, item in items.items():
            if pair in self.closed:
                self.done[pair] = self.closed[pair]
                continue
            record = saved.get(item["key"]) if isinstance(saved, dict) else None
            if not isinstance(record, dict) or record.get("version") != signature(item):
                continue
            if record.get("partial"):
                self.partial.add(pair)
            if record.get("action") == "defer":
                self.deferred.add(pair)
            elif record.get("action"):
                self.done[pair] = record["action"]

    def snapshot(self):
        return {
            self.items[p]["key"]: dict(
                version=signature(self.items[p]),
                action=self.done.get(p, "defer"),
                partial=p in self.partial,
            )
            for p in self.done.keys() | self.deferred
            if p in self.items and p not in self.closed
        }

    def save(self):
        self.history.preference(self.key, self.snapshot())

    def decide_song(self, pair, decision):
        self.history.set_song_decision(pair, decision)
        if decision is None:
            self.closed.pop(pair, None)
            self.done.pop(pair, None)
            if self.items[pair]["kind"] in ("local", "new"):
                self.partial.discard(pair)
        else:
            self.closed[pair] = self.done[pair] = decision
            self.partial.add(pair)
            self.deferred.discard(pair)
            self.errors.pop(pair, None)
        self.save()

    def complete(self, pair, action, was_partial, origin=None):
        if pair not in self.items:
            return
        self.errors.pop(pair, None)
        if origin and origin != self.key:
            progress = self.history.preference(origin) or {}
            item = self.items[pair]
            progress[item["key"]] = dict(
                version=signature(item), action=action, partial=was_partial
            )
            self.history.preference(origin, progress)
        if pair in self.external:
            return
        if was_partial:
            self.partial.add(pair)
        self.deferred.discard(pair)
        self.done[pair] = action
        self.save()

    def scope_keys(self):
        if self.scope == "partial":
            return self.partial
        return self.items.keys() - self.external if self.external else self.items.keys()

    def enqueue(self, job, *, save=True):
        pair = job.pair
        self.downloads[pair] = job
        self.errors.pop(pair, None)
        self.deferred.discard(pair)
        self.done.pop(pair, None)
        if save:
            self.save()

    def waiting(self):
        return self.scope_keys() - self.done.keys() - self.downloads.keys()

    def transfer_status(self, pair):
        if pair in self.downloads:
            return "Descargando" if pair == self.active else "En cola"
        if pair in self.errors:
            return "Falló cambio"
        return None

    def counts(self):
        selected = self.scope_keys()
        remaining = self.waiting()
        counts = Counter(self.items[key]["kind"] for key in remaining)
        return counts, len(remaining), len(selected), len(remaining & self.deferred)
