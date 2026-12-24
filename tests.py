from pathlib import Path
import subprocess
import shutil
import os

TEST_REPO = Path("test_repo")

# ----------------------------
# Clean old repository
# ----------------------------

if TEST_REPO.exists():
    shutil.rmtree(TEST_REPO)

TEST_REPO.mkdir()

print("=" * 60)
print("TinyGit Integration Test")
print("=" * 60)

ROOT = Path(__file__).parent.resolve()
CLI = ROOT / "cli.py"

# ----------------------------
# init
# ----------------------------

print("\n[1] Initializing repository")

subprocess.run(
    ["python", str(CLI), "init"],
    cwd=TEST_REPO,
    check=True,
)

assert (TEST_REPO / ".git").exists()

print("✓ init passed")

# ----------------------------
# create file
# ----------------------------

hello = TEST_REPO / "hello.txt"

hello.write_text("Version 1")

# ----------------------------
# add
# ----------------------------

print("\n[2] Adding file")

subprocess.run(
    ["python", str(CLI), "add", "hello.txt"],
    cwd=TEST_REPO,
    check=True,
)

print("✓ add passed")

# ----------------------------
# first commit
# ----------------------------

print("\n[3] First commit")

first = subprocess.run(
    ["python", str(CLI), "commit", "Initial commit"],
    cwd=TEST_REPO,
    capture_output=True,
    text=True,
    check=True,
)

print(first.stdout)

first_oid = first.stdout.strip().split()[-1]

# ----------------------------
# modify file
# ----------------------------

hello.write_text("Version 2")

# ----------------------------
# add again
# ----------------------------

subprocess.run(
    ["python", str(CLI), "add", "hello.txt"],
    cwd=TEST_REPO,
    check=True,
)

# ----------------------------
# second commit
# ----------------------------

print("\n[4] Second commit")

second = subprocess.run(
    ["python", str(CLI), "commit", "Second commit"],
    cwd=TEST_REPO,
    capture_output=True,
    text=True,
    check=True,
)

print(second.stdout)

second_oid = second.stdout.strip().split()[-1]

assert first_oid != second_oid

print("✓ commit passed")

# ----------------------------
# checkout first
# ----------------------------

print("\n[5] Checkout first commit")

subprocess.run(
    ["python", str(CLI), "checkout", first_oid],
    cwd=TEST_REPO,
    check=True,
)

content = hello.read_text()

assert content == "Version 1"

print("✓ checkout passed")

print("\n" + "=" * 60)
print("ALL TESTS PASSED")
print("=" * 60)