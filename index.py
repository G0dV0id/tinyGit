from pathlib import Path
import json

class Index:
    

    def __init__(self, repository):
        self.repository = repository
        self._entries = {}
        self.load()

    def load(self):
        if not self.repository.index_file.exists():
            self._entries = {}
            return

        if self.repository.index_file.stat().st_size == 0:
            self._entries = {}
            return

        with open(self.repository.index_file, "r") as f:
            self._entries = json.load(f)

    def save(self):
        with open(self.repository.index_file, "w") as f:
            json.dump(self._entries, f, indent=4)

    def stage(self, file_path, oid):
        """
        Stage a file by recording the file path
        and the object ID that represents its contents.
        """
        self._entries[file_path]=oid
        self.save()
        print(file_path, " added to stage.")
        return        

    def unstage(self, file_path):
        """
        Remove a file from the staging area.
        """
        self._entries.pop(file_path,None) # stricter check: custom->FileNotStaged error
        self.save()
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
        self.save()