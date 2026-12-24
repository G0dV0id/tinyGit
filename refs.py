def get_head_ref_path(repo):
    """
    Reads HEAD and returns the Path to the actual ref file it points at.
    e.g. HEAD contains "ref: refs/heads/main"
         -> returns repo.git_dir / "refs/heads/main"
    """
    head_content = repo.head_file.read_text().strip()
    # head_content looks like: "ref: refs/heads/main"
    
    prefix = "ref: "
    ref_relative_path = head_content[len(prefix):]  # "refs/heads/main"
    return repo.git_dir / ref_relative_path

def get_head_commit_oid(repo):
    """
    Returns the oid of the commit HEAD currently points to,
    or None if no commit has ever been made on this branch yet.
    """
    ref_path = get_head_ref_path(repo)   # reuse piece 1 - just computes the path
    
    if not ref_path.exists():
        return None                       # brand new repo / brand new branch, no history yet
    
    return ref_path.read_text().strip()   # the actual commit oid, as a string