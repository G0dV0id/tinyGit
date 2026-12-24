from objects import Tree, Commit
from refs import get_head_commit_oid, get_head_ref_path





def commit(repo, message):

    flat_entries = repo.index.entries()
    if not flat_entries:
        raise Exception("Nothing staged to commit.")

    tree = Tree.build_and_store_tree(
        repo.object_store,
        flat_entries,
    )

    parent_oid = get_head_commit_oid(repo)

    commit_obj = Commit(
        tree.oid,
        parent_oid,
        message,
    )

    repo.object_store.store(commit_obj)

    ref_path = get_head_ref_path(repo)
    ref_path.parent.mkdir(parents=True, exist_ok=True)

    ref_path.write_text(commit_obj.oid + "\n")

    repo.index.clear()

    return commit_obj.oid