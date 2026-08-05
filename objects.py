from hashing import hash_object
from pathlib import Path
from errors import ObjectNotFoundError,InvalidObjectError

class Blob:
        def __init__(self,content: bytes):
            self.content = content
            self.oid = hash_object(content)

class ObjectStore:
        def __init__(self,repository):
            self.repository = repository

        def _object_path(self,oid):

            return self.repository.objects_dir / oid[:2]/oid[2:]

        def exists(self, oid):
            return self._object_path(oid).exists()

        def store(self,blob):
            path =self._object_path(blob.oid)
            
            path.parent.mkdir(parents=True,exist_ok =True)
            if self.exists(blob.oid):
                return blob.oid
            path.write_bytes(blob.content)
            return blob.oid
            

      
        def read(self,oid):
            path = self._object_path(oid)
            if not path.exists():
                raise ObjectNotFoundError("file doesn't exist! ")
            content = path.read_bytes()
            blob = Blob(content)
            if blob.oid != oid:
                 raise InvalidObjectError("Inavlid Object creation.")
            return Blob(content)