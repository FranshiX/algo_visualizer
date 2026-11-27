import re

MAX_NODES = 31


class Node:
    def __init__(self, id, value, left=None, right=None, parent=None):
        self.id = id
        self.value = value
        self.left = left
        self.right = right
        self.parent = parent


def parse_numbers(text):
    pieces = re.split(r"[,\s]+", text.strip())
    tokens = []
    for piece in pieces:
        if piece != "":
            tokens.append(piece)

    if len(tokens) == 0:
        raise ValueError("Enter some numbers first.")

    values = []
    for token in tokens:
        is_valid = True
        try:
            number = int(token)
        except ValueError:
            is_valid = False
        if not is_valid:
            raise ValueError(f"'{token}' is not an integer.")
        values.append(number)

    if len(values) > MAX_NODES:
        raise ValueError(f"Maximum is {MAX_NODES} nodes, you entered {len(values)}.")
    return values


def build_tree(values):
    if len(values) == 0:
        return None

    nodes = []
    for index in range(len(values)):
        node = Node(id=index, value=values[index])
        nodes.append(node)

    for index in range(len(nodes)):
        node = nodes[index]
        left_index = 2 * index + 1
        right_index = 2 * index + 2
        if left_index < len(nodes):
            node.left = nodes[left_index]
            nodes[left_index].parent = node
        if right_index < len(nodes):
            node.right = nodes[right_index]
            nodes[right_index].parent = node

    return nodes[0]


def all_nodes(root):
    result = {}
    stack = []
    if root is not None:
        stack.append(root)

    while len(stack) > 0:
        node = stack.pop()
        result[node.id] = node
        if node.right is not None:
            stack.append(node.right)
        if node.left is not None:
            stack.append(node.left)
    return result


def tree_depth(root):
    if root is None:
        return 0

    depth = 0
    level = [root]
    while len(level) > 0:
        depth += 1
        next_level = []
        for node in level:
            if node.left is not None:
                next_level.append(node.left)
            if node.right is not None:
                next_level.append(node.right)
        level = next_level
    return depth


def collect_inorder(node, depth, order):
    if node is None:
        return
    collect_inorder(node.left, depth + 1, order)
    order.append((node, depth))
    collect_inorder(node.right, depth + 1, order)


def compute_positions(root, width, margin_x=40, margin_top=40, level_gap=80):
    if root is None:
        return {}

    order = []
    collect_inorder(root, 0, order)

    total = len(order)
    usable = width - 2 * margin_x
    positions = {}
    for index in range(total):
        item = order[index]
        node = item[0]
        depth = item[1]
        x = margin_x + (index + 0.5) * usable / total
        y = margin_top + depth * level_gap
        positions[node.id] = (x, y)
    return positions


if __name__ == "__main__":
    root = build_tree(parse_numbers("5 3 8 1 4 7 9"))
    print("levels:", tree_depth(root))
    positions = compute_positions(root, width=700)
    for node_id, node in sorted(all_nodes(root).items()):
        x, y = positions[node_id]
        if node.left is not None:
            left = node.left.value
        else:
            left = "-"
        if node.right is not None:
            right = node.right.value
        else:
            right = "-"
        if node.parent is not None:
            parent = node.parent.value
        else:
            parent = "-"
        print(f"id={node_id} value={node.value} left={left} right={right} parent={parent} pos=({x:.0f}, {y:.0f})")

    bad_inputs = ["", "1 2 x", "1 " * 32]
    for bad in bad_inputs:
        try:
            parse_numbers(bad)
        except ValueError as error:
            print("expected error:", error)