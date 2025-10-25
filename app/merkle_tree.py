import json
from hashlib import sha256

class MerkleNode:  # Potentially split this into leaves and other nodes
    def __init__(self, left=None, right=None, value_hash=None, leaf_index=None):
        self.left = left
        self.right = right
        self.leaf_index = leaf_index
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

class MerkleTree:
    def __init__(self, leaves):
        self.leaves = [MerkleNode(value_hash=v, leaf_index=v_index) for v_index, v in enumerate(leaves)]
        self.root = self._build_tree(self.leaves)
    
    def _build_tree(self, nodes):
        if len(nodes) == 1:  # Base case when at the root
            return nodes[0]
        next_level = []
        for node_index in range(0, len(nodes), 2):
            left = nodes[node_index]
            right = nodes[node_index + 1] if node_index + 1 < len(nodes) else None  # No value for right if it's odd end of level
            parent = MerkleNode(left, right)
            next_level.append(parent)
        return self._build_tree(next_level)
    
    def get_root(self):
        return self.root.value_hash
    
    def get_proof(self, index):
        proof = []
        node = self.leaves[index]
        while node.parent:
            parent = node.parent
            sibling = parent.right if parent.left == node else parent.left
            side = "L" if parent.right == node else "R"
            if sibling:
                proof.append((side, sibling.value_hash))
            node = parent
        return proof

    @staticmethod
    def verify_proof(leaf_hash, proof, root_hash):
        current = leaf_hash
        for side, sibling_hash in proof:
            combined = (sibling_hash + current) if side == "L" else (current + sibling_hash)
            current = sha256(combined.encode()).hexdigest()
        return current == root_hash


class MerkleLog:
    FILE_PATH = "./results.jsonl"

    @classmethod
    def add_root(cls, root_hash):
        to_write = json.dumps(root_hash)
        with open(cls.FILE_PATH, "a") as file:
            file.write(f"\n{to_write}")
    
    @classmethod
    def get_roots(cls):
        with open(cls.FILE_PATH, "r") as file:
            data = tuple(json.loads(line) for line in file)
            return data