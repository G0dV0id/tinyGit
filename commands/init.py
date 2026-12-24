from repository import Repository

def init(path="."):
    repo = Repository.init(path)
    print(f"Initialized empty tinyGit repository in {repo.git_dir}")