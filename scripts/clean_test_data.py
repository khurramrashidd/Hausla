"""Remove the made-up people that older test runs may have saved in the real database.

    python scripts/clean_test_data.py            shows what would be deleted, changes nothing
    python scripts/clean_test_data.py --delete   deletes those rows

Only rows that belong to the invented test addresses below are touched. example.com is reserved for tests, so no real
person can sign in with it."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from hausla import services, store  # noqa: E402

TEST_PEOPLE = ("riya@example.com", "asha@example.com")
COLLECTIONS = (
    "users", "mentors", "mentorships", "messages", "businesses", "stories", "reviews", "reports", "feedback",
)


def find(db) -> list[tuple[str, dict]]:
    """(collection, row) for every row stored under a test person, or naming one as its owner."""
    fake = {services.uid_of(email) for email in TEST_PEOPLE}
    return [(coll, row) for coll in COLLECTIONS for row in db.all(coll)
            if row["id"].split(":")[0] in fake or any(isinstance(v, str) and v in fake for v in row.values())]


def remove(db, rows: list[tuple[str, dict]]) -> None:
    for coll, row in rows:
        db.delete(coll, row["id"])


def main() -> int:
    db = store.open_store()
    if isinstance(db, store.MemoryStore):
        print("No working Firebase keys found, so there is no real database to clean.", store.db_error())
        return 1
    rows = find(db)
    if not rows:
        print("Clean: no test data in the real database.")
        return 0
    for coll, row in rows:
        print(f"{coll:<14} {row['id']:<34} {row.get('title') or row.get('name') or row.get('kind') or ''}")
    if "--delete" not in sys.argv[1:]:
        print(f"{len(rows)} test rows found. Nothing deleted yet. Add --delete to remove them.")
        return 0
    remove(db, rows)
    print(f"{len(rows)} test rows deleted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
