from pathlib import Path
import shutil

from repository import Repository
from objects import Blob
from commands.add import add

# -----------------------------
# Setup
# -----------------------------

TEST_REPO = Path("test_repo")

if TEST_REPO.exists():
    shutil.rmtree(TEST_REPO)

TEST_REPO.mkdir()

print("=" * 50)
print("Creating Repository")
print("=" * 50)

Repository.init(TEST_REPO)

repo = Repository.find(TEST_REPO)

assert repo.git_dir.exists()
assert repo.objects_dir.exists()

print("✓ Repository created")

# -----------------------------
# Blob Test
# -----------------------------

print("\nTesting Blob")

blob = Blob(b"Hello TinyGit")

assert blob.content == b"Hello TinyGit"
assert len(blob.oid) == 64

print("✓ Blob created")
print("OID:", blob.oid)

# -----------------------------
# Object Store Test
# -----------------------------

print("\nTesting Object Store")

repo.object_store.store(blob)

object_path = repo.object_store._object_path(blob.oid)

assert object_path.exists()

print("✓ Blob stored")

loaded = repo.object_store.read(blob.oid)

assert loaded.content == blob.content
assert loaded.oid == blob.oid

print("✓ Blob read correctly")

# -----------------------------
# Index Test
# -----------------------------

print("\nTesting Index")

repo.index.stage("hello.txt", blob.oid)

assert repo.index.is_staged("hello.txt")
assert repo.index.entries()["hello.txt"] == blob.oid

print("✓ File staged")

repo2 = Repository.find(TEST_REPO)

assert repo2.index.is_staged("hello.txt")

print("✓ Index persistence works")

# -----------------------------
# Add Command Test
# -----------------------------

print("\nTesting add command")

hello = TEST_REPO / "sample.txt"

hello.write_text("TinyGit Integration Test")

current = Path.cwd()

try:
    # Repository.find() searches upward from cwd,
    # so temporarily move into the test repository.
    import os
    os.chdir(TEST_REPO)

    add("sample.txt")

    repo3 = Repository.find()

    assert repo3.index.is_staged("sample.txt")

    print("✓ add() works")

finally:
    os.chdir(current)

print("\n" + "=" * 50)
print("ALL TESTS PASSED")
print("=" * 50)