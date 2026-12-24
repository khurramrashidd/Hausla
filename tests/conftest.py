"""Test setup. The tests must never touch real data: they ignore this computer's .streamlit/secrets.toml and its
keys, keep everything in memory, and stop with an error if anything tries to connect to Firebase."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["HAUSLA_AI_OFFLINE"] = "1"
for _k in list(os.environ):
    if _k.endswith(("_API_KEY", "_API_TOKEN")) or _k.startswith(("FIREBASE", "GOOGLE_APPLICATION")):
        os.environ.pop(_k)

import firebase_admin  # noqa: E402
import pytest  # noqa: E402
import streamlit as st  # noqa: E402

st.secrets = {}  # the developer's real secrets.toml is never read


def _no_firebase(*args, **kwargs):
    raise RuntimeError("A test tried to connect to the real Firebase project.")


firebase_admin.initialize_app = _no_firebase

from hausla import store  # noqa: E402


@pytest.fixture
def db():
    return store.MemoryStore()


def adult(db, email="asha@example.com", band="26-59", name="Asha Rao", city="Pune"):
    from hausla import services

    uid = services.uid_of(email)
    return uid, services.save_profile(db, uid, name, band, city)
