"""Running the tests on a computer with real keys must not read or write the real database."""

import firebase_admin
import pytest
import streamlit as st

from hausla import config, store


def test_real_secrets_are_ignored():
    assert not st.secrets
    assert config.firebase_credentials() is None
    assert isinstance(store.open_store(), store.MemoryStore)


def test_connecting_to_firebase_is_blocked():
    with pytest.raises(RuntimeError):
        firebase_admin.initialize_app()


def test_clean_up_removes_only_the_made_up_people(db):
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parent.parent / "scripts" / "clean_test_data.py"
    spec = importlib.util.spec_from_file_location("clean_test_data", path)
    clean = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(clean)
    from hausla import services

    fake, real = services.uid_of(clean.TEST_PEOPLE[0]), services.uid_of("someone.real@gmail.com")
    for uid in (fake, real):
        db.insert("users", {"name": "x"}, uid)
        db.insert("stories", {"uid": uid, "title": "t"})
        db.insert("feedback", {"by": uid, "text": "t"})
    rows = clean.find(db)
    assert len(rows) == 3
    clean.remove(db, rows)
    assert clean.find(db) == [] and db.get("users", real)
    assert len(db.all("stories")) == len(db.all("feedback")) == 1
