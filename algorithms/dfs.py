from core.events import EventType
from algorithms.common import EventFactory

CODE = """def dfs(root, target):
    stack = [root]
    while stack:
        node = stack.pop()
        if node.value == target:
            return node
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return None"""


def dfs(root, target):
    events = EventFactory()
    stack = [root]
    yield events.make(EventType.PUSH, root, 2, stack)
    while len(stack) > 0:
        node = stack.pop()
        yield events.make(EventType.POP, node, 4, stack)
        yield events.make(EventType.CHECK, node, 5, stack)
        if node.value == target:
            yield events.make(EventType.FOUND, node, 6, stack)
            for path_event in events.path(node, 6, stack):
                yield path_event
            return
        if node.right is not None:
            yield events.make(EventType.TRAVERSE, node.right, 7, stack, node)
            stack.append(node.right)
            yield events.make(EventType.PUSH, node.right, 8, stack)
        if node.left is not None:
            yield events.make(EventType.TRAVERSE, node.left, 9, stack, node)
            stack.append(node.left)
            yield events.make(EventType.PUSH, node.left, 10, stack)
        yield events.make(EventType.VISITED, node, 3, stack)
    yield events.make(EventType.NOT_FOUND, None, 11, stack)