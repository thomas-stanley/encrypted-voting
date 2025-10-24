from hashlib import sha256


class MerkleTree:
    def __init__(self):
        self.__leaves = []
        self.__intermediate_nodes = []
        self.__root = ""
        self.__odd_leaves = False

    def add_leaf(self, leaf_hash):
        self.__leaves.append(leaf_hash)
        self.__odd_leaves = not self.__odd_leaves
        if self.__odd_leaves:
            self.__leaves.append(self.__leaves[-1])
        elif not self.__odd_leaves:
            self.__leaves.pop(-2)  # Remove the duplicate which is now the penultimate item
        else:
            raise ValueError("Odd leaves variable in an impossible state")
        self.regenerate_nodes(self.__leaves)

    def regenerate_nodes(self, level):  # Length of level should never be less than 2
        next_level = []
        for node_index in range(0, len(level) - 1, 2):  # Fetch each pair of nodes
            hash_of_children = sha256((level[node_index] + level[node_index + 1]).encode()).hexdigest()
            next_level.append(hash_of_children)
        if len(next_level) > 1:
            self.__intermediate_nodes.append(next_level)
            self.regenerate_nodes(next_level)
        elif len(next_level) == 1:
            self.__root = next_level[0]
        else:
            raise ValueError("An invalid length level of the tree was created.")
    
    def get_leaves(self):
        return self.__leaves
    
    def get_nodes(self):
        return self.__intermediate_nodes
    
    def get_root(self):
        return self.__root

def main():
    test = MerkleTree()
    test.add_leaf("a")
    print(test.get_leaves())
    print(test.get_nodes())
    print(test.get_root())
    test.add_leaf("b")
    print(test.get_leaves())
    print(test.get_nodes())
    print(test.get_root())
if __name__ == "__main__":
    main()