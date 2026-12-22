"""FirestoreStore against a small in-memory stand-in for the Firestore client API."""

from hausla.store import FirestoreStore


class Snap:
    def __init__(self, doc_id, data):
        self.id, self._data = doc_id, data

    @property
    def exists(self):
        return self._data is not None

    def to_dict(self):
        return dict(self._data or {})


class Doc:
    def __init__(self, tree, path):
        self.tree, self.path = tree, path

    def collection(self, name):
        return Col(self.tree, self.path + (name,))

    def set(self, data):
        self.tree[self.path] = dict(data)

    def get(self):
        return Snap(self.path[-1], self.tree.get(self.path))

    def update(self, fields):
        self.tree[self.path].update(fields)

    def delete(self):
        self.tree.pop(self.path, None)


class Col:
    def __init__(self, tree, path):
        self.tree, self.path = tree, path

    def document(self, doc_id):
        return Doc(self.tree, self.path + (doc_id,))

    def limit(self, n):
        return self

    def stream(self):
        n = len(self.path) + 1
        return [Snap(k[-1], v) for k, v in self.tree.items() if len(k) == n and k[:-1] == self.path]


class Client:
    def __init__(self):
        self.tree = {}

    def collection(self, name):
        return Col(self.tree, (name,))


def test_firestore_store_paths_and_cache():
    client = Client()
    fs = FirestoreStore(client, app="hausla")
    row = fs.insert("stories", {"title": "x", "status": "pending"})
    assert ("apps", "hausla", "stories", row["id"]) in client.tree
    assert fs.where("stories", status="pending")[0]["title"] == "x"
    fs.update("stories", row["id"], status="approved")
    assert fs.where("stories", status="approved")  # cache dropped on write
    assert fs.get("stories", row["id"])["status"] == "approved"
    assert fs.update("stories", "missing", a=1) is None
    fs.insert("users", {"name": "Asha"}, doc_id="u1")
    assert fs.get("users", "u1")["id"] == "u1"
    fs.delete("stories", row["id"])
    assert fs.all("stories") == [] and fs.get("stories", row["id"]) is None
