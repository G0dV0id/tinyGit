from hashing import hash_object
from pathlib import Path
from errors import ObjectNotFoundError,InvalidObjectError

class Blob:
        type_name = "blob"
        def __init__(self,content: bytes):
            self.content = content
            self.oid = hash_object(self.serialize())
        def serialize(self)->bytes:
            return self.content

class ObjectStore:
        def __init__(self,repository):
            self.repository = repository

        def _object_path(self,oid):

            return self.repository.objects_dir / oid[:2]/oid[2:]

        def exists(self, oid):
            return self._object_path(oid).exists()

        def store(self, obj):
            path = self._object_path(obj.oid)
            path.parent.mkdir(parents=True, exist_ok=True)
            if self.exists(obj.oid):
                return obj.oid
            content = obj.serialize()
            data_to_write = obj.type_name.encode() + b"\0" + content   # tag + separator + content
            path.write_bytes(data_to_write)
            return obj.oid

        def read(self, oid):
            path = self._object_path(oid)
            if not path.exists():
                raise ObjectNotFoundError("file doesn't exist! ")

            raw = path.read_bytes()
            type_str, _, content = raw.partition(b"\0")   # split at the FIRST \0 into 3 pieces
            type_str = type_str.decode()

            if type_str == "blob":
                obj = Blob(content)
            elif type_str == "tree":
                obj = Tree.deserialize(content)
            elif type_str == "commit":
                obj = Commit.deserialize(content)
            else:
                raise InvalidObjectError(f"unknown object type: {type_str}")

            if obj.oid != oid:
                raise InvalidObjectError("Invalid Object - hash mismatch.")
            return obj
           

class Tree:
    type_name = "tree"
    def __init__(self, entries: dict):
        """
        entries: {name: (type, oid)}
        e.g. {"sample.txt": ("blob", "a3f9c2..."), "src": ("tree", "b8e4f7...")}
        """
        self.entries = entries
        self.oid = hash_object(self.serialize())

    def serialize(self) -> bytes:
        lines = []
        for name in sorted(self.entries.keys()):   # sorted -> deterministic hash
            etype, eoid = self.entries[name]
            lines.append(f"{etype} {eoid} {name}")
        return "\n".join(lines).encode()
    @staticmethod
    def group_by_top_level(entries: dict) -> dict:
        grouped = {}
        for path, oid in entries.items():
            if "/" not in path:
                grouped[path] = oid
            else:
                top, rest = path.split("/", 1)
                grouped.setdefault(top, {})[rest] = oid
        return grouped

    @staticmethod
    def build_tree_from_flat_entries(flat_entries: dict) -> "Tree":
        grouped = Tree.group_by_top_level(flat_entries)
    
        tree_entries = {}
        for name, value in grouped.items():
            if isinstance(value, str):
                # value IS an oid already - it's a file
                tree_entries[name] = ("blob", value)
            else:
                # value is a nested dict - recurse to build ITS tree first
                sub_tree = Tree.build_tree_from_flat_entries(value)
                tree_entries[name] = ("tree", sub_tree.oid)
    
        return Tree(tree_entries)
    @staticmethod
    def build_and_store_tree(store, flat_entries):
        grouped = Tree.group_by_top_level(flat_entries)

        tree_entries = {}

        for name, value in grouped.items():

            if isinstance(value, str):
                tree_entries[name] = ("blob", value)

            else:
                subtree = Tree.build_and_store_tree(store, value)
                tree_entries[name] = ("tree", subtree.oid)

        tree = Tree(tree_entries)
        store.store(tree)

        return tree
    @staticmethod
    def deserialize(data: bytes) -> "Tree":
        """Reverse of serialize() - turn stored bytes back into a Tree object."""
        entries = {}
        if data:                                    # empty tree edge case
            for line in data.decode().split("\n"):
                etype, eoid, name = line.split(" ", 2)
                entries[name] = (etype, eoid)
        return Tree(entries)
class Commit:
    type_name = "commit"

    def __init__(self, tree_oid: str, parent_oid:str|None, message: str):
        self.tree_oid = tree_oid
        self.parent_oid = parent_oid       # a string oid, or None if this is the first commit
        self.message = message
        self.oid = hash_object(self.serialize())

    def serialize(self) -> bytes:
        lines = [f"tree {self.tree_oid}"]
        if self.parent_oid:
            lines.append(f"parent {self.parent_oid}")
        lines.append("")                    # blank line, same convention real git uses
        lines.append(self.message)
        return "\n".join(lines).encode()

    @staticmethod
    def deserialize(data: bytes) -> "Commit":
        text = data.decode()
        header, _, message = text.partition("\n\n")   # split at the blank-line separator
        tree_oid = None
        parent_oid = None
        for line in header.split("\n"):
            if line.startswith("tree "):
                tree_oid = line[len("tree "):]
            elif line.startswith("parent "):
                parent_oid = line[len("parent "):]
        if tree_oid == None:
            raise InvalidObjectError("Commit object missing reference.")
        return Commit(tree_oid, parent_oid, message)