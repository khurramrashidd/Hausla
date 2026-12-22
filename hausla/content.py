"""Checked content (helplines, rights, schemes, guides) and the filters that pick what fits
a woman's age band and situation."""

from __future__ import annotations

import json
from functools import cache

from . import DATA

LANGS = ("en", "hi", "ur")
AGE_BANDS = ("13-17", "18-25", "26-59", "60+")


@cache
def _load(name: str) -> dict:
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def tr(value, lang: str = "en") -> str:
    """Pick the language from an {en, hi, ur} dict (falls back to English)."""
    if isinstance(value, dict):
        return value.get(lang) or value.get("en") or ""
    return value or ""


def helplines() -> list[dict]:
    return _load("helplines")["items"]


def helpline(hid: str) -> dict | None:
    return next((h for h in helplines() if h["id"] == hid), None)


def _fits_age(rule: str, band: str | None) -> bool:
    if not band or rule in ("all", "", None):
        return True
    if rule == "under18":
        return band == "13-17"
    if rule == "18+":
        return band != "13-17"
    if rule == "60+":
        return band == "60+"
    return True


def helplines_for(band: str | None) -> list[dict]:
    """Every helpline that fits the band, most urgent first. Under-18s see CHILDLINE before NCW."""
    rows = [h for h in helplines() if _fits_age(h["ages"], band)]
    if band == "13-17":
        rows.sort(key=lambda h: (h["id"] != "112", h["id"] != "1098"))
    return rows


def rights() -> list[dict]:
    return _load("rights")["items"]


def right(rid: str) -> dict | None:
    return next((r for r in rights() if r["id"] == rid), None)


def rights_for(band: str | None) -> list[dict]:
    """Guides for this age band. A 13-17 band sees the girls' guide first and no adult-only guides."""
    rows = [r for r in rights() if _fits_age(r["ages"], band)]
    if band == "13-17":
        rows.sort(key=lambda r: r["id"] != "girls")
    if band == "60+":
        rows.sort(key=lambda r: r["id"] != "seniors")
    return rows


def schemes() -> list[dict]:
    return _load("schemes")["items"]


def situations() -> dict:
    return _load("schemes")["situations"]


def find_schemes(band: str | None = None, situations_: list[str] | None = None, include_closed: bool = False) -> list[dict]:
    """Schemes that fit the age band, ranked by how many chosen situations they match.
    With no situations every scheme for the band is listed. Closed schemes only when asked."""
    want = set(situations_ or [])
    out = []
    for s in schemes():
        if s["status"] == "closed" and not include_closed:
            continue
        if band and band not in s["ages"]:
            continue
        hits = len(want & set(s["tags"]))
        if want and not hits:
            continue
        out.append((hits, s["status"] == "open", s))
    out.sort(key=lambda x: (-x[0], not x[1]))
    return [s for _, _, s in out]


def guides() -> dict:
    return _load("guides")


def wellness_for(band: str | None) -> list[dict]:
    rows = guides()["wellness"]
    return [w for w in rows if not band or band in w["ages"]]


def digital_for(band: str | None) -> list[dict]:
    rows = guides()["digital"]
    return [d for d in rows if d.get("ages") != "under18" or band in (None, "13-17")]


def checked() -> str:
    return _load("helplines")["checked"]
