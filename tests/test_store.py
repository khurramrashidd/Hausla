from hausla import store


def test_memory_store_roundtrip(db):
    row = db.insert("stories", {"title": "x", "status": "pending"})
    assert row["id"] and row["created"]
    assert db.get("stories", row["id"])["title"] == "x"
    db.update("stories", row["id"], status="approved")
    assert db.where("stories", status="approved")[0]["id"] == row["id"]
    got = db.get("stories", row["id"])
    got["title"] = "changed"
    assert db.get("stories", row["id"])["title"] == "x"  # copies, not live objects
    db.delete("stories", row["id"])
    assert db.get("stories", row["id"]) is None
    assert db.update("stories", "nope", a=1) is None


def test_open_store_without_credentials():
    assert isinstance(store.open_store(), store.MemoryStore)
