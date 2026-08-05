from pathlib import Path

from repository import Repository
from objects import Blob 



def add(file_path):
    """
    Stage a file for the next commit.
    """

    # 1. Locate the repository
    repo = Repository.find()
    

    # 2. Resolve the file path
    path = Path(file_path).resolve()

    # 3. Verify it exists
    if not path.exists():
        raise FileNotFoundError("File not found")
    

    # 4. Read file bytes
    content = path.read_bytes()

    # 5. Create a Blob
    blob = Blob(content)

    # 6. Store the Blob
    repo.object_store.store(blob)

    # 6.2 Store relative path
    relative = path.relative_to(repo.worktree)
    # 7. Stage it in the Index
    repo.index.stage(str(relative),blob.oid)

    # 8. Print success
    print("works")