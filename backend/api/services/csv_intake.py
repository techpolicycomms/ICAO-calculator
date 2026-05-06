"""CSV/XLSX intake: detect delimiter+encoding, preview, run mapping diff.

Used by the inventory upload flow. Pure utility — no DB access.
"""
from __future__ import annotations

import csv
import io
from collections.abc import Iterable
from dataclasses import dataclass

from icec_engine.cabin_mapping import map_letters
from icec_engine.types import CabinClass


SUPPORTED_ENCODINGS = ("utf-8", "utf-8-sig", "latin-1")


@dataclass(slots=True)
class ParsedCSV:
    encoding: str
    delimiter: str
    headers: list[str]
    rows: list[dict[str, str]]


def parse_csv_bytes(raw: bytes) -> ParsedCSV:
    text = _decode(raw)
    sample = text[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    headers = [(h or "").strip() for h in (reader.fieldnames or [])]
    rows = [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in reader]
    return ParsedCSV(encoding=_last_encoding, delimiter=delimiter, headers=headers, rows=rows)


_last_encoding = "utf-8"


def _decode(raw: bytes) -> str:
    global _last_encoding
    for enc in SUPPORTED_ENCODINGS:
        try:
            decoded = raw.decode(enc)
            _last_encoding = enc
            return decoded
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("csv", raw, 0, 1, "unsupported encoding")


def build_mapping_diff(
    rows: Iterable[dict[str, str]],
    *,
    cabin_column: str = "cabin_class",
    overrides: dict[str, CabinClass] | None = None,
) -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    for i, row in enumerate(rows, start=2):  # +2 because header is row 1
        raw = row.get(cabin_column, "") or row.get("ticket_class_raw", "")
        decision = map_letters([raw], overrides=overrides).decisions[0]
        out.append(
            {
                "row_number": i,
                "raw": raw or "",
                "mapped": decision.mapped,
                "source": decision.source,
                "note": decision.note,
            }
        )
    return out
