import sys

from algorithms import ALGORITHMS
from core.events import EventType
from core.tree import all_nodes, build_tree, parse_numbers


def value_of(nodes, node_id):
    if node_id is None:
        return "-"
    return nodes[node_id].value


def structure_values(nodes, structure):
    values = []
    for node_id in structure:
        values.append(nodes[node_id].value)
    return values


def print_event(event, nodes, structure_name):
    value = value_of(nodes, event.node_id)
    parent = value_of(nodes, event.parent_id)
    structure = structure_values(nodes, event.structure)
    print(f"{event.step:>3} {event.type.name:<9} node={value:<3} parent={parent:<3} line={event.line:<3} {structure_name}={structure}")


def check_order(events, nodes):
    order = []
    for event in events:
        if event.type == EventType.CHECK:
            order.append(nodes[event.node_id].value)
    return order


def run(text, target):
    root = build_tree(parse_numbers(text))
    nodes = all_nodes(root)
    for name in ALGORITHMS:
        info = ALGORITHMS[name]
        structure_name = info["structure_name"]
        print(f"--- {name} (target={target}) ---")
        events = list(info["func"](root, target))
        for event in events:
            print_event(event, nodes, structure_name)
        print("check order:", check_order(events, nodes))
        print()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        text = sys.argv[1]
    else:
        text = "5 3 8 1 4 7 9"
    if len(sys.argv) > 2:
        target = int(sys.argv[2])
    else:
        target = 4
    run(text, target)