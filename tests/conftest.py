import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["HAUSLA_AI_OFFLINE"] = "1"
os.environ.pop("FIREBASE_SERVICE_ACCOUNT", None)

import pytest  # noqa: E402

from hausla import store  # noqa: E402


@pytest.fixture
def db():
    return store.MemoryStore()


def adult(db, email="asha@example.com", band="26-59", name="Asha Rao", city="Pune"):
    from hausla import services

    uid = services.uid_of(email)
    return uid, services.save_profile(db, uid, name, band, city)
