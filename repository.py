from pathlib import Path
from errors import TinyGitError,RepositoryExistsError,RepositoryNotFoundError
from objects import ObjectStore
from index import Index
from typing import Union

class Repository:
    def __init__(self,git_dir,worktree):
        self.git_dir = git_dir
        self.worktree = worktree
        self.object_store =ObjectStore(self)
        self.index = Index(self)
    @property
    def objects_dir(self):
        return self.git_dir / "objects"
    @property
    def refs_heads_dir(self):
        return self.git_dir / "refs" / "heads"
    @property
    def head_file(self):
        return self.git_dir / "HEAD"
    @property 
    def index_file(self):
        return self.git_dir / "index"
    @staticmethod
    def init(start_path : Union[str, Path]="."):
        worktree = Path(start_path).resolve()
        git_dir = worktree/".git"

        if git_dir.exists():
            raise RepositoryExistsError("repository already exists ! ")
        (git_dir/"objects").mkdir(parents=True)
        (git_dir/"refs").mkdir(parents=True)
        (git_dir / "HEAD").write_text("ref: refs/heads/main\n")
        (git_dir / "index").touch()
        return Repository(git_dir,worktree)
    @staticmethod
    def find(start_path : Union[str,Path] ='.'):
        current =Path(start_path).resolve() #get absolute path
        
        while True:
            candidate = current / ".git" # to find .git
            if candidate.is_dir():
                return Repository(candidate,current)
            if current.parent== current:
                raise RepositoryNotFoundError("not tinyGit repo(or any parent upto root)")
            current =current.parent

