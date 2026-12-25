# tinyGit

A small Git-inspired version-control system implemented in Python to understand how Git stores files, builds snapshots, and tracks commit history.

The project focuses on the core data model rather than reproducing the full Git command set. It currently supports repository initialisation, staging a file, committing snapshots, viewing history, and checking out a commit.

## Project status

The learning implementation is complete within its deliberately limited scope. It demonstrates a working object/index/reference model and a small command set; it is not compatible with Git's exact object format or full CLI. The items under further work are possible extensions, not implemented features.

## Why this project exists

Git is easy to use without understanding what it is doing. I built tinyGit to explore the mechanisms underneath familiar commands:

- Why file contents can be stored once and referenced from many commits.
- Why staging and committing are separate operations.
- How directory snapshots can be represented as trees of objects.
- How a commit points to a snapshot and its parent.
- Why HEAD points to a branch reference instead of storing the commit itself.

## Implemented commands

| Command | Purpose | Current scope |
|---|---|---|
| `init` | Initialise a repository | Creates the `.git` metadata structure |
| `add <file>` | Stage a file | Accepts one file path per invocation |
| `commit "<message>"` | Create a snapshot | Records the staged tree and parent commit |
| `log` | Inspect history | Walks parent links from the current reference |
| `checkout <commit-oid>` | Restore a snapshot | Reconstructs tracked files from the selected commit |

Directory-recursive staging, branch creation, merge/conflict resolution, `status`, `diff`, and working remote push/pull are not implemented.

## How it is structured

```text
Working tree
    |
    | add
    v
  Blob objects -----> Object store
    |
    v
  JSON index (path -> blob oid)
    |
    | commit
    v
  Tree objects
    |
    v
  Commit object -----> parent commit
    |
    v
  refs/heads/main
    ^
    |
   HEAD
```

- **Blob:** stores file bytes.
- **Tree:** stores named entries that refer to blobs or other trees. Entries are sorted before serialisation so the same tree content produces the same identifier.
- **Commit:** records a tree identifier, an optional parent identifier, and a message.
- **Object store:** places objects under `.git/objects/<first-two-hex>/<remaining-hex>`.
- **Index:** persists staged path-to-object mappings as JSON.
- **References:** `HEAD` points to a branch reference, which stores the current commit identifier.

### Content addressing

tinyGit uses SHA-256 to identify objects. Its simplified format hashes each object's serialised content, then writes a type tag alongside the content in the object store. This is intentionally different from Git's object format, which includes a type-and-size header in the hashed bytes.

## Run it

The project uses the Python standard library; no third-party packages are required.

Clone the repository:

```bash
git clone https://github.com/G0dV0id/tinyGit.git
cd tinyGit
```

Run the CLI from the directory you want to initialise. Replace the path below with the location where you cloned tinyGit.

**Windows PowerShell**

```powershell
python C:\path\to\tinyGit\cli.py init
python C:\path\to\tinyGit\cli.py add hello.txt
python C:\path\to\tinyGit\cli.py commit "Initial snapshot"
python C:\path\to\tinyGit\cli.py log
python C:\path\to\tinyGit\cli.py checkout <commit-oid>
```

**Linux / macOS**

```bash
python3 /path/to/tinyGit/cli.py init
python3 /path/to/tinyGit/cli.py add hello.txt
python3 /path/to/tinyGit/cli.py commit "Initial snapshot"
python3 /path/to/tinyGit/cli.py log
python3 /path/to/tinyGit/cli.py checkout <commit-oid>
```

The commands operate on the current working directory; run them inside the project directory you want tinyGit to manage. The repository lookup walks up from that directory to find its `.git` folder.

## Example workflow

```bash
# From a directory you want tinyGit to manage
python /path/to/tinyGit/cli.py init

echo "version one" > notes.txt
python /path/to/tinyGit/cli.py add notes.txt
python /path/to/tinyGit/cli.py commit "Add first version"

echo "version two" > notes.txt
python /path/to/tinyGit/cli.py add notes.txt
python /path/to/tinyGit/cli.py commit "Update notes"

python /path/to/tinyGit/cli.py log
python /path/to/tinyGit/cli.py checkout <first-commit-oid>
```

## Design trade-offs

| Area | tinyGit | Why |
|---|---|---|
| Hashing | SHA-256 over serialised object content | Keeps content-addressing explicit; differs from Git's exact object hash format |
| Object storage | Raw bytes with a type prefix | Easier to inspect than compressed objects |
| Index | JSON mapping of paths to blob identifiers | Readable and simple to persist |
| Trees | Recursive tree objects | Demonstrates nested directory snapshots |
| Staging | One file per `add` call | Keeps the initial command implementation small |
| Checkout safety | Rewrites tracked paths from the selected snapshot | Does not yet protect uncommitted working-tree changes |

## Testing

Run the integration script with:

```bash
python tests.py
```

The script exercises initialisation, staging, committing, index persistence across separate CLI processes, history, and checkout. It uses a temporary directory and cleans it up automatically, so it does not touch a pre-existing project folder.

## Next engineering steps

- Make the integration test isolated with a temporary directory.
- Add unit tests for object serialisation, tree construction, and reference handling.
- Add `status` and `diff`.
- Add safer checkout behaviour when the working tree has unstaged changes.
- Implement branch creation and merge handling.
- Decide whether to implement a deliberately small local-remote protocol for push/pull.

The goal is to keep the implementation understandable: each new feature should preserve clear invariants in the object store, index, and reference model.
