from hashlib import sha256

class MerkleNode:
    def __init__(self, left=None, right=None, value_hash=None):
        self.left = left
        self.right = right
        self.parent = None
    
    if value_hash is not None:
        self.value_hash = value_hash  # Should be prehashed
    else:
        combined = (left.value_hash + right.value_hash) if right else (left.value_hash + left.value_hash)
        self.value_hash = sha256(combined.encode()).hexdigest()
    
    if self.left:
        self.left.parent = self
    if self.right:
        self.right.parent = self