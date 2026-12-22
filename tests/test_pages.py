from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
PAGES = ["home", "safety", "rights", "letters", "digital", "schemes", "work", "money", "business", "mentors", "stories", "reviews",
         "wellness", "leaders", "impact", "account", "feedback", "about"]


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    monkeypatch.setenv("HAUSLA_DEV_LOGIN", "1")
    st.cache_resource.clear()
    yield
    st.cache_resource.clear()


def app(page="home", lang="en", band="", email=""):
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["lang"] = lang
    if band:
        at.session_state["guest_band"] = band
    if email:
        at.session_state["dev_email"] = email
    at.switch_page(f"views/{page}.py")
    return at.run()


@pytest.mark.parametrize("lang", ["en", "hi", "ur"])
@pytest.mark.parametrize("page", PAGES)
def test_every_page_renders(page, lang):
    at = app(page, lang)
    assert not at.exception, at.exception
    assert not at.error


@pytest.mark.parametrize("band", ["13-17", "60+"])
def test_pages_for_teens_and_seniors(band):
    for page in PAGES:
        at = app(page, band=band)
        assert not at.exception, (page, at.exception)


def test_teen_sees_safer_choices():
    at = app("letters", band="13-17")
    assert "posh" not in at.selectbox[0].options and "Police" in " ".join(at.selectbox[0].options)
    assert len(app("work", band="13-17").tabs) == 4
    at = app("home", band="13-17")
    assert "CHILDLINE 1098" in " ".join(m.value for m in at.markdown)


def test_sign_in_profile_and_admin():
    at = app("account", email="riya@example.com")
    assert at.text_input[0].value == "Riya"
    at.text_input[0].set_value("Riya Sen")
    at.radio[0].set_value("13-17")
    submit = [b for b in at.button if "Save" in b.label]
    submit[0].click()
    at.run()
    from hausla import services, ui

    p = services.profile(ui.db(), services.uid_of("riya@example.com"))
    assert p and p["band"] == "13-17" and p["name"] == "Riya Sen"
    at = app("admin", email="riya@example.com")
    assert "Admin" not in [str(p) for p in at.session_state] and not at.exception
    admin = app("admin", email="khurramrashid0786@gmail.com")
    assert not admin.exception and any("Storage" in c.value for c in admin.caption)


def test_rights_question_and_letter():
    at = app("rights")
    at.text_area[0].set_value("My boss at the office touches me and sends messages")
    at.button[0].click()
    at = at.run()
    assert any("SHe-Box" in m.value for m in at.markdown)
    at = app("letters")
    at.text_input[0].set_value("Asha")
    at.text_input[1].set_value("Pune")
    at.text_area[0].set_value("On 1 December a man followed me from the station to my home.")
    [b for b in at.button if "Write my letter" in b.label][0].click()
    at = at.run()
    assert "Asha" in at.text_area[-1].value and "Pune Police Station" in at.text_area[-1].value
    assert not at.exception


def test_crisis_story_shows_helplines():
    at = app("stories", email="asha@example.com")
    at.text_input[0].set_value("Asha")
    at.radio[0].set_value("26-59")
    [b for b in at.button if "Save" in b.label][0].click()
    at = at.run()
    at = app("stories", email="asha@example.com")
    at.text_input[0].set_value("Hard nights")
    at.text_area[0].set_value("For a long time after the divorce I felt I want to die, but my sister and a counsellor helped me "
                              "find work again.")
    [b for b in at.button if "Send for checking" in b.label][0].click()
    at = at.run()
    text = " ".join(m.value for m in at.markdown)
    assert "14416" in text and not at.exception


def test_device_tools_budget_and_periods():
    at = app("money")
    at.number_input[0].set_value(20000)
    at.number_input[1].set_value(9000)
    [b for b in at.button if "Work it out" in b.label][0].click()
    at = at.run()
    assert any("11,000" in m.value for m in at.markdown) and not at.exception
    assert at.session_state["_ds_pend_budget"][1].startswith('{"income": 20000')
    at = app("wellness")
    at.date_input[0].set_value("2026-11-01")
    [b for b in at.button if b.label == "Add"][0].click()
    at = at.run()
    at.date_input[0].set_value("2026-11-29")
    [b for b in at.button if b.label == "Add"][0].click()
    at = at.run()
    assert any("28 days" in m.value for m in at.markdown) and not at.exception


def test_admin_moderates_a_story():
    from hausla import services, ui

    at = app("stories", email="asha@example.com")
    at.text_input[0].set_value("Asha")
    at.radio[0].set_value("26-59")
    [b for b in at.button if "Save" in b.label][0].click()
    at.run()
    at = app("stories", email="asha@example.com")
    at.text_input[0].set_value("My first shop")
    at.text_area[0].set_value("With a Mudra Shishu loan of thirty thousand rupees I opened a small tailoring shop near the bus stand.")
    [b for b in at.button if "Send for checking" in b.label][0].click()
    at.run()
    assert services.stories(ui.db()) == []
    admin = app("admin", email="khurramrashid0786@gmail.com")
    [b for b in admin.button if b.label == "Approve"][0].click()
    admin.run()
    assert not admin.exception
    assert [s["title"] for s in services.stories(ui.db())] == ["My first shop"]
    at = app("stories")
    assert any("Mudra Shishu" in m.value for m in at.markdown)
