"""Map full IATA cabin letters (J, D, I, R, P, A, ...) to ICEC's four classes.

This is one of the most-requested features from the April 2026 ICAO
training: GDS / ERP exports use a long letter alphabet, but ICEC v6
only accepts Y / W / C / F. Behaviour:

* The default table (DEFAULT_MAP) covers the common conventions.
* Each agency may override per-letter via `cabin_mappings` (admin UI).
* Letters not in the active mapping are returned in the
  `unresolved` list — never silently defaulted to economy.

The mapper is deterministic; the same inputs and overrides always
produce the same outputs in the same order.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .types import CabinClass


# Source for these defaults: airline reservation booking class
# conventions documented in IATA's TBC (ticketing) guides plus the
# common GDS letters seen in UN-agency travel exports. Letters that
# are inherently ambiguous (P, E) default per the most common usage
# and can be overridden per-agency.
DEFAULT_MAP: dict[str, CabinClass] = {
    # --- Economy family ---
    "Y": "Y", "B": "Y", "M": "Y", "H": "Y", "K": "Y", "L": "Y",
    "Q": "Y", "T": "Y", "V": "Y", "X": "Y", "N": "Y", "S": "Y",
    "G": "Y", "U": "Y", "O": "Y",
    # --- Premium economy ---
    "W": "W", "E": "W", "P": "W",
    # --- Business ---
    "C": "C", "J": "C", "D": "C", "I": "C", "Z": "C", "R": "C",
    # --- First ---
    "F": "F", "A": "F",
}


@dataclass(frozen=True, slots=True)
class MappingDecision:
    raw: str
    mapped: CabinClass | None
    source: str  # "default" | "override" | "unresolved"
    note: str | None = None


@dataclass(frozen=True, slots=True)
class MappingDiff:
    decisions: tuple[MappingDecision, ...]

    @property
    def unresolved(self) -> tuple[MappingDecision, ...]:
        return tuple(d for d in self.decisions if d.mapped is None)

    @property
    def overridden(self) -> tuple[MappingDecision, ...]:
        return tuple(d for d in self.decisions if d.source == "override")


def map_letter(
    raw: str,
    overrides: dict[str, CabinClass] | None = None,
) -> MappingDecision:
    """Map a single raw letter, preferring agency overrides over defaults."""
    raw_norm = (raw or "").strip().upper()
    if not raw_norm or len(raw_norm) != 1:
        return MappingDecision(raw=raw, mapped=None, source="unresolved", note="empty or multi-char")
    overrides = overrides or {}
    if raw_norm in overrides:
        return MappingDecision(raw=raw_norm, mapped=overrides[raw_norm], source="override")
    if raw_norm in DEFAULT_MAP:
        return MappingDecision(raw=raw_norm, mapped=DEFAULT_MAP[raw_norm], source="default")
    return MappingDecision(raw=raw_norm, mapped=None, source="unresolved", note="letter not in mapping")


def map_letters(
    letters: Iterable[str],
    overrides: dict[str, CabinClass] | None = None,
) -> MappingDiff:
    return MappingDiff(decisions=tuple(map_letter(letter, overrides) for letter in letters))
