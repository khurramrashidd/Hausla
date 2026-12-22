"""Where community data lives: mentors, mentorships and their messages, businesses,
stories, workplace reviews, reports, feedback and user profiles.

- With a Firebase service account in the secrets: the shared IbtidaaSDG Firestore,
  under apps/hausla/<collection>/<id>, next to the other Ibtidaa Tech SDG apps.
- Without one: an in-memory store shared by everyone on this server (fine for trying
  the app; it is emptied when the server restarts).

Nothing about abuse or a safety plan is ever stored. Period, budget and savings
trackers are kept in the browser (localStorage), not here."""

from __future__ import annotations

import copy
import threading
import time
import uuid
from datetime import UTC, datetime

from . import config

COLLECTIONS = ("users", "mentors", "mentorships", "messages", "businesses", "stories", "reviews", "reports",
               "feedback", "meta")


def now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def new_id() -> str:
    return uuid.uuid4().hex[:16]


class MemoryStore:
    kind = "memory"

    def __init__(self):
        self._lock = threading.Lock()
        self._data: dict[str, dict[str, dict]] = {c: {} for c in COLLECTIONS}

    def insert(self, coll: str, doc: dict, doc_id: str | None = None) -> dict:
        doc = dict(doc)
        doc_id = doc_id or doc.pop("id", None) or new_id()
        doc.setdefault("created", now_iso())
        with self._lock:
            self._data[coll][doc_id] = copy.deepcopy(doc)
        return {**doc, "id": doc_id}

    def get(self, coll: str, doc_id: str) -> dict | None:
        with self._lock:
            row = self._data[coll].get(doc_id)
            return {**copy.deepcopy(row), "id": doc_id} if row is not None else None

    def update(self, coll: str, doc_id: str, **fields) -> dict | None:
        with self._lock:
            row = self._data[coll].get(doc_id)
            if row is None:
                return None
            row.update(copy.deepcopy(fields))
            return {**copy.deepcopy(row), "id": doc_id}

    def delete(self, coll: str, doc_id: str) -> None:
        with self._lock:
            self._data[coll].pop(doc_id, None)

    def where(self, coll: str, **match) -> list[dict]:
        with self._lock:
            rows = [{**copy.deepcopy(v), "id": k} for k, v in self._data[coll].items()
                    if all(v.get(f) == want for f, want in match.items())]
        return sorted(rows, key=lambda r: r.get("created", ""), reverse=True)

    def all(self, coll: str) -> list[dict]:
        return self.where(coll)


class FirestoreStore:
    """apps/hausla/<coll>/<id> in the shared ibtidaasdg project. Reads are cached for a few
    seconds per collection so a busy page does not spend the free daily read quota."""

    kind = "firestore"
    TTL = 20.0

    def __init__(self, db, app: str | None = None):
        self.db = db
        self.root = db.collection("apps").document(app or config.FIRESTORE_APP)
        self._cache: dict[str, tuple[float, list[dict]]] = {}
        self._lock = threading.Lock()

    def _col(self, coll: str):
        return self.root.collection(coll)

    def _drop(self, coll: str) -> None:
        with self._lock:
            self._cache.pop(coll, None)

    def insert(self, coll: str, doc: dict, doc_id: str | None = None) -> dict:
        doc = dict(doc)
        doc_id = doc_id or doc.pop("id", None) or new_id()
        doc.setdefault("created", now_iso())
        self._col(coll).document(doc_id).set(doc)
        self._drop(coll)
        return {**doc, "id": doc_id}

    def get(self, coll: str, doc_id: str) -> dict | None:
        snap = self._col(coll).document(doc_id).get()
        return {**snap.to_dict(), "id": doc_id} if snap.exists else None

    def update(self, coll: str, doc_id: str, **fields) -> dict | None:
        ref = self._col(coll).document(doc_id)
        if not ref.get().exists:
            return None
        ref.update(fields)
        self._drop(coll)
        return self.get(coll, doc_id)

    def delete(self, coll: str, doc_id: str) -> None:
        self._col(coll).document(doc_id).delete()
        self._drop(coll)

    def all(self, coll: str) -> list[dict]:
        with self._lock:
            hit = self._cache.get(coll)
            if hit and time.monotonic() - hit[0] < self.TTL:
                return copy.deepcopy(hit[1])
        rows = [{**d.to_dict(), "id": d.id} for d in self._col(coll).limit(2000).stream()]
        rows.sort(key=lambda r: r.get("created", ""), reverse=True)
        with self._lock:
            self._cache[coll] = (time.monotonic(), rows)
        return copy.deepcopy(rows)

    def where(self, coll: str, **match) -> list[dict]:
        return [r for r in self.all(coll) if all(r.get(f) == want for f, want in match.items())]


_db_error = ""


def firestore_client():
    """A Firestore client from the service account in the secrets, or None."""
    global _db_error
    creds = config.firebase_credentials()
    if not creds:
        return None
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore

        try:
            app = firebase_admin.get_app("hausla")
        except ValueError:
            app = firebase_admin.initialize_app(credentials.Certificate(creds), name="hausla")
        _db_error = ""
        return firestore.client(app)
    except Exception as exc:  # noqa: BLE001 - bad key or package missing: fall back to memory
        _db_error = f"{type(exc).__name__}: {str(exc)[:160]}"
        return None


def db_error() -> str:
    return _db_error


def open_store():
    client = firestore_client()
    return FirestoreStore(client) if client is not None else MemoryStore()
