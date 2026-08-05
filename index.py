from pathlib import Path

class Index:
    

    def __init__(self, repository):
        self.repository = repository
        self._entries = {}

    def stage(self, file_path, oid):
        """
        Stage a file by recording the file path
        and the object ID that represents its contents.
        """
        self._entries[file_path]=oid
        print(file_path, " added to stage.")
        return        

    def unstage(self, file_path):
        """
        Remove a file from the staging area.
        """
        self._entries.pop(file_path,None) # stricter check: custom->FileNotStaged error
        print(file_path," removed from stage.")
        

    def is_staged(self, file_path):
        """
        Return True if this file is currently staged.
        """
        return file_path in self._entries

    def entries(self):
        """
        Return every staged file.
        """
        #entries = self._entries
        return self._entries.copy() #bcuz python

    def clear(self):
        """
        Empty the staging area after a commit.
        """
        self._entries.clear()