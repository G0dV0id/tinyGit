from pathlib import Path

from objects import Blob, Tree, Commit
from refs import get_head_ref_path


def restore_tree(repo, tree, current_dir):
    """
    Recursively restore a Tree into current_dir.
    """

    current_dir.mkdir(parents=True, exist_ok=True)

    for name, (obj_type, oid) in tree.entries.items():

        path = current_dir / name

        if obj_type == "blob":
            blob = repo.object_store.read(oid)
            path.write_bytes(blob.content)

        elif obj_type == "tree":
            subtree = repo.object_store.read(oid)
            restore_tree(repo, subtree, path)


def checkout(repo, commit_oid):
    """
    Restore the working tree to the given commit.
    """

    # Read commit object
    commit = repo.object_store.read(commit_oid)

    if not isinstance(commit, Commit):
        raise ValueError("OID is not a commit.")

    # Read root tree
    tree = repo.object_store.read(commit.tree_oid)

    if not isinstance(tree, Tree):
        raise ValueError("Commit does not reference a valid tree.")

    # Restore files
    restore_tree(repo, tree, repo.worktree)

    # Move current branch to this commit
    ref_path = get_head_ref_path(repo)
    ref_path.write_text(commit_oid + "\n")

    return commit_oid