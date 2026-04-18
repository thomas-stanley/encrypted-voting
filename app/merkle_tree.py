from hashlib import sha256

class MerkleNode:
    def __init__(self, left=None, right=None, value_hash=None, leaf_index=None):  # Each node in the tree has attributes of their children and their parent
        self.left = left
        self.right = right
        self.leaf_index = leaf_index
        self.parent = None

        if value_hash is not None:  # Calculates the hash of the node
            self.value_hash = value_hash
        else:
            combined = (left.value_hash + right.value_hash) if right else (left.value_hash + left.value_hash)  # Duplicate left if missing a right child due to odd amount
            self.value_hash = sha256(combined.encode()).hexdigest()
        
        if self.left:  # Checks for children and makes this node their parent if so
            self.left.parent = self
        if self.right:
            self.right.parent = self

class MerkleTree:
    def __init__(self, leaves):
        self.leaves = [MerkleNode(value_hash=v, leaf_index=v_index) for v_index, v in enumerate(leaves)]
        self.leaf_lookup = {leaf.value_hash: leaf.leaf_index for leaf in self.leaves}  # Leaf lookup dictionary for faster Merkle proof generation
        self.root = self._build_tree(self.leaves)  # Recursively builds tree up to the root, starting with the pre-defined leaves


    def _build_tree(self, nodes):  # Recursively scales up the tree, level by level
        if len(nodes) == 1:  # Base case when at the root
            return nodes[0]
        next_level = []
        for node_index in range(0, len(nodes), 2):  # Pairs nodes on the level and creates parents for them
            left = nodes[node_index]
            right = nodes[node_index + 1] if node_index + 1 < len(nodes) else None  # No value for right if it's odd end of level
            parent = MerkleNode(left, right)
            next_level.append(parent)
        return self._build_tree(next_level)
    
    def get_root(self):
        return self.root.value_hash

    def get_proof(self, user_hash):
        user_leaf_index = self.leaf_lookup.get(user_hash)  # Fetches the user's leaf index from the lookup dictionary
        if user_leaf_index is None:  # Exit if user's hash is not a leaf
            return None
        
        proof = []
        current = self.leaves[user_leaf_index]
        while current.parent:  # While the root has not yet been reached, add to the proof the hash of the OTHER child of the parent to the current node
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
    for sibling_hash, side in proof:  # Concatenates the hashes together based on which side the other child was on in the tree
        if side == "R":
            combined = current + sibling_hash  # Sibling on right side
        elif side == "L":
            combined = sibling_hash + current  # Sibling on left side
        else:
            raise Exception("An error with the sibling side occurred.")
        current = sha256(combined.encode()).hexdigest()
    
    return current == merkle_root  # Verifies that the result of the Merkle proof is the same as that of the Merkle root