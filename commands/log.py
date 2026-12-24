from refs import get_head_commit_oid

def log(repo):
    current_oid = get_head_commit_oid(repo)

    if current_oid is None:
        print("No commits yet.")
        return

    while current_oid is not None:
        commit = repo.object_store.read(current_oid)
        print(f"commit {current_oid}")
        print(f"    {commit.message}")
        print()
        current_oid = commit.parent_oid