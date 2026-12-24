# tinyGit

A from-scratch reimplementation of Git's core concepts in Python, built as a focused 5-day systems-learning project.

`tinyGit` supports `init`, `add`, `commit`, `checkout`, and `log`, all backed by a real content-addressable object store, a staging index, and ref/HEAD indirection — the same core architectural model real Git uses, deliberately simplified where the full implementation would have blown the timeline.

---

## Why I built this

I wanted to stop treating Git as a black box of memorized commands and actually understand the model underneath: what a commit *is*, why `git add` and `git commit` are separate steps, why branching is cheap, and why the same file content never gets stored twice. The best way to actually know that is to build it — not read about it.

Every module below was built in the same order: theory worked through and traced by hand first, then implemented, then tested.

---

## Architecture at a glance

```
                Working Directory
                       │
                     add
                       │
                       ▼
                ┌─────────────┐
                │    Blob     │
                └──────┬──────┘
                       │  store
                       ▼
                ┌─────────────┐        ┌─────────────┐
                │ ObjectStore │◄───────│    Index    │
                └─────────────┘  read  │ path → oid  │
                       ▲               └──────┬──────┘
                       │  store                │  commit
                       │                       ▼
                ┌─────────────┐        (build tree from
                │    Tree     │◄────────  staged entries)
                └──────┬──────┘
                       │  store
                       ▼
                ┌─────────────┐
                │   Commit    │
                └──────┬──────┘
                       │  update ref
                       ▼
                refs/heads/main
                       ▲
                       │  ref: refs/heads/main
                     HEAD

checkout reverses the direction: HEAD → ref → commit → tree → blob → working directory.
```

---

## Demo

```powershell
tinygit init

echo "Version 1" > hello.txt
tinygit add hello.txt
tinygit commit "Initial version"

echo "Version 2" > hello.txt
tinygit add hello.txt
tinygit commit "Update file"

tinygit log
tinygit checkout <first-commit-oid>

Get-Content hello.txt
# Version 1
```

That last `checkout` reconstructs the working directory purely by following pointers: `commit → tree → blob → file` — no separate "undo" mechanism, just reading the object graph back out.

---

## Commands

```bash
tinygit init                      # create a new repository
tinygit add <file>                # stage a single file
tinygit commit "<message>"        # snapshot the staged files
tinygit log                       # walk commit history from HEAD backward
tinygit checkout <commit_oid>     # restore the working directory to a past commit
```

### Setup (Windows / PowerShell)

```powershell
cd C:\Users\bsass\tinyGit
$env:PATH += ";C:\Users\bsass\tinyGit"    # makes `tinygit` runnable from any folder, this session
```

A `tinygit.bat` wrapper in the project root forwards any command straight to `cli.py`:

```bat
@echo off
python "%~dp0cli.py" %*
```

---

## Architecture

### The object model — everything is content-addressed

Every piece of history — file contents, directory snapshots, commit metadata — is stored as an **object**, identified not by a name but by the **hash of its own content**. This is the single idea the entire project is built on.

```
oid = sha256( serialize(object) )
```

Each object type defines its own `serialize()` — for a `Blob` that's just its raw bytes; for a `Tree` and `Commit` it's a deterministic text encoding of their fields (see below). The oid is computed purely from that serialized content. Separately, when an object is written to disk, its type name is prefixed onto those same bytes (`type + "\0" + serialized content`) so `read()` knows how to reconstruct the right class later — but that type tag is **not** part of what gets hashed. This is a deliberate simplification from real Git, whose object header (type *and* size) is included inside the hashed bytes themselves; tinyGit's oid is a function of content alone, and the type prefix on disk exists purely as a storage-format convenience for deserialization.

Three object types, each just a different shape of "content" fed through the same hashing + storage pipeline:

| Object | Represents | Points to |
|---|---|---|
| **Blob** | raw file bytes | nothing |
| **Tree** | a directory listing | blobs (files) and/or other trees (subdirectories) |
| **Commit** | one snapshot in history | one tree (the snapshot) + zero or one parent commit |

A blob has no idea what file it came from — the filename only exists in the tree entry that references it. This is *why* identical content is automatically deduplicated: two files with the same bytes hash to the same blob and are stored exactly once, no matter how many commits or files reference it.

Objects are stored under:
```
.git/objects/<first 2 hex chars>/<remaining hex chars>
```
split this way purely so `objects/` doesn't end up with tens of thousands of files in one flat folder.

### Trees are recursive — this is what makes nested directories work

A `Tree`'s entries can point at either a `blob` (a file at this level) or another `tree` (a subdirectory). Building a tree from a flat, staged file list (e.g. `{"src/utils/helper.py": oid}`) means grouping paths by their top-level segment and recursing — building the deepest subdirectories first, since a parent tree can't reference a child tree's oid until that child has been built and hashed.

Tree entries are always serialized **sorted by name** before hashing. Without this, the same set of files could hash differently depending on dictionary insertion order — breaking the entire content-addressing guarantee that identical state produces an identical hash.

### Commits form a chain, not a separate history structure

A `Commit` stores a `tree_oid` (the snapshot) and a `parent_oid` (the previous commit, or nothing if it's the first commit ever). That's the entire mechanism behind `git log` — there is no separate "history" data structure anywhere. Walking history is just: start at HEAD's commit, follow `parent_oid` backward, stop when it's empty.

### HEAD → ref → commit — one layer of indirection, on purpose

```
HEAD  --"ref: refs/heads/main"-->  refs/heads/main (a small text file)
                                          |
                                    contains a commit oid
```

`HEAD` doesn't store a commit oid directly — it stores a *pointer to a ref file*, which in turn holds the actual oid. This indirection makes changing a branch's target cheap: only the small ref file needs to be rewritten, and the existing history objects are never touched or copied.

A branch also doesn't exist as a file until it has at least one commit — `refs/heads/main` is only written the moment the first `commit` runs. Before that, `HEAD` correctly points at a ref path that doesn't exist yet, which is exactly how real Git represents "on `main`, but no history yet."

### The staging index — why `add` and `commit` are separate operations

The index is a flat map of `path → blob oid`, representing "what would be committed right now" if you ran `commit`. Without it, staging and committing would collapse into one operation — you couldn't stage *some* changes and leave others out. `add` writes a blob and updates this map; `commit` reads the map, builds a tree from it, and freezes that into a permanent object.

---

## Deliberate scope decisions

Every deviation from real Git below was a conscious choice made to fit a 5-day solo build, not an oversight. Each one preserves the *concept* being demonstrated while cutting the part that would have consumed disproportionate time.

| Area | Real Git | tinyGit | Why |
|---|---|---|---|
| Hash algorithm | SHA-1 (moving to SHA-256) | SHA-256 | Same content-addressing concept; avoids replicating a known-weaker legacy choice |
| Object format | type + size header included inside the hashed bytes | type prefix added on disk only, oid hashed from serialized content alone | Keeps object typing for storage/deserialization while keeping the hashing pipeline simple to reason about |
| Object compression | zlib-deflated on disk | raw bytes | Compression is orthogonal to the content-addressing model being demonstrated |
| Index format | binary, with stat-cache metadata | flat JSON | Same "staged path → oid" concept, far simpler to read/debug while learning |
| Object packing | packfiles + delta compression for transfer | not implemented | Genuinely complex; the conceptual core (object diffing) is demonstrable without it |
| `add <path>` | recursive, supports directories and globs | single file path only | Kept scope tight; documented explicitly rather than silently unsupported |
| Working tree safety on checkout | checks for conflicting uncommitted local changes before overwriting | overwrites tracked paths directly, leaves untracked files alone | Keeps checkout's implementation small; avoids building conflict-detection for a single-user learning project |
| Merge / conflict resolution | full three-way merge | not implemented | Out of scope for the timeline; noted as a clear next step |
| push / pull | smart HTTP/SSH protocol, negotiation, packfiles | designed, not fully built in this window | See below |

### On push/pull specifically

Real Git's transfer protocol negotiates what's missing between two repos, packs it efficiently using delta compression, and sends it over a network. That protocol is not a reasonable 5-day solo addition. A right-sized version — worked through in design, not fully wired into the CLI — treats a remote as just another object store. Push would discover the objects reachable from the commits being transferred, identify which oids the destination is missing, copy those specific objects over, and finally update the destination's ref. The network protocol and packfile negotiation real Git uses are deliberately outside this project's scope; the object-store diffing itself is the conceptual core, and is transport-agnostic — it works identically whether the "remote" is a folder on the same disk or a server across a network.

---

## What's not built, and what I'd do with more time

- Directory-recursive `add` (currently single-file only)
- `push` / `pull` fully wired to a CLI command (design complete, implementation deferred)
- Branching beyond `main` (`refs/heads/<name>` creation, `checkout -b`)
- Merge and conflict resolution
- `git status` / `git diff`

This list is intentional, not apologetic — knowing exactly what was cut, and why, was itself part of the exercise.

---

## Testing

```bash
python tests.py
```

The integration suite exercises the full lifecycle end-to-end against a throwaway test repository: `init` → stage and commit a file → verify object-store round-tripping (a blob written, then read back, with content and oid matching) → verify index persistence across separate `Repository` instances (proving staged state survives process boundaries, not just in-memory state) → a second commit → `checkout` back to the first commit → confirm the working directory was correctly restored to the earlier snapshot.

## Engineering approach

The project was deliberately scoped to five days. Before implementing each subsystem, I worked through its data model and invariants first — tracing behavior by hand on paper or in a REPL — before writing any code, then tested each piece in isolation before building the next layer on top of it. When a feature was outside scope for the timeline (directory-recursive `add`, full push/pull, merge), I documented the tradeoff explicitly rather than partially implementing it and leaving the gap undocumented.































SHA-1:
def rotl(n, b):
    """Rotate left for 32-bit integers"""
    return ((n << b) | (n >> (32 - b))) & 0xFFFFFFFF

def sha1(data):
    # 1. Preprocessing
    # Convert to bytearray if needed
    if isinstance(data, str):
        data = bytearray(data, 'utf-8')
    else:
        data = bytearray(data)
    
    original_len = len(data) * 8
    data.append(0x80)
    # Pad until length % 64 == 56
    while (len(data) % 64) != 56:
        data.append(0x00)
    # Append original length (64-bit big-endian)
    data += original_len.to_bytes(8, 'big')
    
    # 2. Initialize Hash Values
    h0, h1, h2, h3, h4 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0
    
    # 3. Process Blocks
    for i in range(0, len(data), 64):
        block = data[i:i+64]
        
        # Break into 16 32-bit words
        w = [int.from_bytes(block[j:j+4], 'big') for j in range(0, 64, 4)]
        
        # Extend to 80 words
        for j in range(16, 80):
            w.append(rotl(w[j-3] ^ w[j-8] ^ w[j-14] ^ w[j-16], 1))
        
        # Initialize working variables
        a, b, c, d, e = h0, h1, h2, h3, h4
        
        # 80 Rounds
        for j in range(80):
            if 0 <= j <= 19:
                f = (b & c) | ((~b) & d)
                k = 0x5A827999
            elif 20 <= j <= 39:
                f = b ^ c ^ d
                k = 0x6ED9EBA1
            elif 40 <= j <= 59:
                f = (b & c) | (b & d) | (c & d)
                k = 0x8F1BBCDC
            else:
                f = b ^ c ^ d
                k = 0xCA62C1D6
            
            temp = (rotl(a, 5) + f + e + k + w[j]) & 0xFFFFFFFF
            e = d
            d = c
            c = rotl(b, 30)
            b = a
            a = temp
        
        # Add to hash
        h0 = (h0 + a) & 0xFFFFFFFF
        h1 = (h1 + b) & 0xFFFFFFFF
        h2 = (h2 + c) & 0xFFFFFFFF
        h3 = (h3 + d) & 0xFFFFFFFF
        h4 = (h4 + e) & 0xFFFFFFFF

    # 4. Final Digest
    return f"{h0:08x}{h1:08x}{h2:08x}{h3:08x}{h4:08x}"

# Test
print(sha1("abc")) 
# Expected: a9993e364706816aba3e25717850c26c9cd0d89d   