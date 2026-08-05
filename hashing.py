from hashlib import sha256
def hash_object(data:bytes) -> str:
    return sha256(data).hexdigest() # hexdigest convert hash object to hexa decimals