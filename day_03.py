from typing import NamedTuple


class Tree(NamedTuple):
    x: int
    y: int

N = 141

trees: list[Tree] = []
with open("input_03.txt", "r") as f:
    for row, line in enumerate(f.readlines()):
        for column, char in enumerate(line.strip()):
            if char == "#":
                trees.append(Tree(row, column))

trees_set = set(trees)
count = 0
ortho_count = 0
for i, tree_a in enumerate(trees):
    for tree_b in trees[i+1:]:
        tree_c = Tree(
            tree_b.y - tree_a.y + tree_a.x, 
            tree_a.x - tree_b.x + tree_a.y
        )
        if tree_c in trees_set:
            tree_d = Tree(
                tree_b.x + tree_b.y - tree_a.y, 
                tree_b.y + tree_a.x - tree_b.x
            )

            if tree_d in trees_set:
                count += 1
                if tree_a.x == tree_b.x or tree_a.y == tree_b.y:
                    ortho_count += 1

print(f"Square count: {ortho_count//2}")
print(f"Square count (with rotated squares): {count//2}")
