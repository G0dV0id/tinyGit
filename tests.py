"""Safe end-to-end integration test for tinyGit.

Run from the repository root with: python tests.py

The test uses a temporary directory and never deletes a user-created folder.
"""
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).parent.resolve()
CLI = ROOT / "cli.py"


def run_cli(repo_dir: Path, *args: str, capture_output: bool = False):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=repo_dir,
        check=True,
        capture_output=capture_output,
        text=True,
    )


def main() -> None:
    print("=" * 60)
    print("tinyGit Integration Test")
    print("=" * 60)

    with tempfile.TemporaryDirectory(prefix="tinygit-test-") as temp_dir:
        test_repo = Path(temp_dir) / "repo"
        test_repo.mkdir()

        print("\n[1] Initialising repository")
        run_cli(test_repo, "init")
        assert (test_repo / ".git").is_dir()
        print("✓ init passed")

        hello = test_repo / "hello.txt"
        hello.write_text("Version 1", encoding="utf-8")

        print("\n[2] Staging and creating first commit")
        run_cli(test_repo, "add", "hello.txt")
        first = run_cli(
            test_repo,
            "commit",
            "Initial commit",
            capture_output=True,
        )
        first_oid = first.stdout.strip().split()[-1]
        print("First commit:", first_oid)

        print("\n[3] Creating second commit")
        hello.write_text("Version 2", encoding="utf-8")
        run_cli(test_repo, "add", "hello.txt")
        second = run_cli(
            test_repo,
            "commit",
            "Second commit",
            capture_output=True,
        )
        second_oid = second.stdout.strip().split()[-1]
        assert first_oid != second_oid
        print("Second commit:", second_oid)
        print("✓ commit passed")

        print("\n[4] Checking out the first commit")
        run_cli(test_repo, "checkout", first_oid)
        assert hello.read_text(encoding="utf-8") == "Version 1"
        print("✓ checkout passed")

        print("\n[5] Reading commit history")
        history = run_cli(test_repo, "log", capture_output=True)
        assert first_oid in history.stdout
        print("✓ log passed")

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED")
    print("Temporary test repository cleaned up automatically.")
    print("=" * 60)


if __name__ == "__main__":
    main()
