import re

from hausla import content, i18n


def test_every_item_has_three_languages():
    def walk(x, path=""):
        if isinstance(x, dict):
            if set(x) >= {"en", "hi", "ur"} and set(x) <= {"en", "hi", "ur"}:
                for lang in ("en", "hi", "ur"):
                    assert x[lang].strip(), f"empty {lang} at {path}"
                assert re.search(r"[\u0900-\u097f]", x["hi"]) or not re.search(r"[A-Za-z]{4}", x["en"]), path
                assert re.search(r"[\u0600-\u06ff]", x["ur"]) or not re.search(r"[A-Za-z]{4}", x["en"]), path
            for k, v in x.items():
                walk(v, f"{path}.{k}")
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{path}[{i}]")

    for name in ("helplines", "rights", "schemes", "guides"):
        walk(content._load(name), name)


def test_helplines_by_age():
    teen = [h["number"] for h in content.helplines_for("13-17")]
    assert teen[:2] == ["112", "1098"]
    assert "14490" not in teen and "14567" not in teen
    senior = [h["number"] for h in content.helplines_for("60+")]
    assert "14567" in senior and "1098" not in senior
    assert all(h["tel"].isdigit() for h in content.helplines())


def test_rights_by_age():
    teen = [r["id"] for r in content.rights_for("13-17")]
    assert teen[0] == "girls"
    assert not {"dv", "dowry", "posh", "maternity", "equal_pay"} & set(teen)
    assert [r["id"] for r in content.rights_for("60+")][0] == "seniors"
    assert "girls" not in [r["id"] for r in content.rights_for("26-59")]
    for r in content.rights():
        assert r["link"].startswith("https://")
        assert all(content.helpline(h) for h in r["helplines"])


def test_bns_not_ipc():
    text = str(content._load("rights"))
    assert "Bharatiya Nyaya Sanhita" in text
    assert "498A" not in text.replace("old 498A", "").replace("(498A)", "") or "BNS" in text


def test_schemes_finder():
    ids = [s["id"] for s in content.find_schemes("26-59", ["business"])]
    assert ids[:2] == ["mudra", "standup"]
    assert "mssc" not in [s["id"] for s in content.find_schemes()]
    assert "mssc" in [s["id"] for s in content.find_schemes(include_closed=True)]
    assert {s["status"] for s in content.schemes()} <= {"open", "announced", "closed"}
    assert all(s["link"].startswith("https://") for s in content.schemes())
    assert content.find_schemes("13-17", ["student"])


def test_digital_and_wellness_filters():
    assert {w["id"] for w in content.wellness_for("13-17")} >= {"periods"}
    assert "menopause" not in {w["id"] for w in content.wellness_for("13-17")}
    assert "menopause" in {w["id"] for w in content.wellness_for("60+")}
    assert len(content.digital_for("26-59")) >= 5


def test_ui_text_complete():
    for key, row in i18n.S.items():
        assert len(row) == 3 and all(x.strip() for x in row), key
        assert set(re.findall(r"\{(\w+)\}", row[0])) == set(re.findall(r"\{(\w+)\}", row[1])) == \
            set(re.findall(r"\{(\w+)\}", row[2])), key
    assert i18n.translate("missing_key") == "missing_key"
    assert "5" in i18n.translate("limit_ai", "hi", minutes=5)


def test_every_ui_key_and_error_exists():
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    used = set()
    for f in list((root / "views").glob("*.py")) + [root / "app.py", root / "hausla" / "ui.py"]:
        used |= set(re.findall(r"\bt\([\"']([a-z_0-9+-]+)[\"']", f.read_text(encoding="utf-8")))
    for f in (root / "hausla").glob("*.py"):
        used |= set(re.findall(r"Problem\(\"([a-z_]+)\"\)", f.read_text(encoding="utf-8")))
    used |= {f"band_{b}" for b in content.AGE_BANDS} | {f"size_{s}" for s in ("normal", "large", "xl")}
    used |= {f"nav_{p}" for p in ("home", "safety", "rights", "letters", "digital", "schemes", "work", "money", "business", "mentors",
                                  "stories", "reviews", "wellness", "leaders", "impact", "account", "feedback", "about", "admin")}
    missing = sorted(k for k in used if k not in i18n.S)
    assert not missing, missing
