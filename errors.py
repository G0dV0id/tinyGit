class TinyGitError(Exception):
    """Base exception for TinyGit."""
    pass


class RepositoryExistsError(TinyGitError):
    """Raised when trying to initialize an existing repository."""
    pass


class RepositoryNotFoundError(TinyGitError):
    """Raised when no repository can be found."""
    pass


class ObjectNotFoundError(TinyGitError):
    """Raised when an object hash cannot be found."""
    pass


class InvalidObjectError(TinyGitError):
    """Raised when an object is malformed."""
    pass

