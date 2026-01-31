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
            combined = (left.value_hash + right.value_hash) if right else (left.value_hash + left.value_hash)  # Duplicate left if missing a right child due to odd amount
            self.value_hash = sha256(combined.encode()).hexdigest()
        
        if self.left:
            self.left.parent = self
        if self.right:
            self.right.parent = self

class MerkleTree:
    def __init__(self, leaves):
        self.leaves = [MerkleNode(value_hash=v, leaf_index=v_index) for v_index, v in enumerate(leaves)]  # Maybe merge this with leaf_lookup to reduce number of iterations of leaves
        self.leaf_lookup = {leaf.value_hash: leaf.leaf_index for leaf in self.leaves}  # Makes proof faster as O(1)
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

    def get_proof(self, user_hash):
        user_leaf_index = self.leaf_lookup.get(user_hash)
        if user_leaf_index == None:  # Exit if user's hash is not a leaf
            return None
        
        proof = []
        current = self.leaves[user_leaf_index]
        while current.parent:
            
            parent = current.parent
            if parent.left == current:
                sibling = parent.right
                proof_side = "R"
            elif parent.right == current:
                sibling = parent.left
                proof_side = "L"
            else:
                raise Exception("An error with the parent node's children occurred.")

            proof.append((sibling.value_hash if sibling else current.value_hash, proof_side))  # Duplicate if odd number of children
            current = parent
        return proof
    
def verify_proof(user_hash, proof, merkle_root):
    
    current = user_hash
    for sibling_hash, side in proof:
        if side == "R":
            combined = current + sibling_hash  # Sibling on right side
        elif side == "L":
            combined = sibling_hash + current  # Sibling on left side
        else:
            raise Exception("An error with the sibling side occurred.")
        current = sha256(combined.encode()).hexdigest()
    
    return current == merkle_root


class MerkleLog:
    FILE_PATH = "./results.jsonl"

    @classmethod
    def get_roots(cls):
        with open(cls.FILE_PATH, "r") as file:
            data = tuple(json.loads(line) for line in file)
            return data


if __name__=="__main__":
    test_leaves = [1, 2, 3, 4, 5, 6, 7, 8 , 9, 10]
    hashed_test_leaves = [sha256(str(i).encode()).hexdigest() for i in test_leaves]
    print(hashed_test_leaves)
    test_tree = MerkleTree(hashed_test_leaves)
    proof = test_tree.get_proof("6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b")  # Test for 1
    print("----")
    print(test_tree.get_root())
    print("----")
    print(verify_proof("6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b", proof, test_tree.get_root()))