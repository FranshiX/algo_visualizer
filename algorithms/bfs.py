from collections import deque

from core.events import EventType
from algorithms.common import EventFactory

CODE = """def bfs(root, target):
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node.value == target:
            return node
        for child in (node.left, node.right):
            if child:
                queue.append(child)
    return None"""


def bfs(root, target):
    events = EventFactory()
    queue = deque([root])
    yield events.make(EventType.PUSH, root, 2, queue)
    while len(queue) > 0:
        node = queue.popleft()
        yield events.make(EventType.POP, node, 4, queue)
        yield events.make(EventType.CHECK, node, 5, queue)
        if node.value == target:
            yield events.make(EventType.FOUND, node, 6, queue)
            for path_event in events.path(node, 6, queue):
                yield path_event
            return
        children = [node.left, node.right]
        for child in children:
            if child is not None:
                yield events.make(EventType.TRAVERSE, child, 7, queue, node)
                queue.append(child)
                yield events.make(EventType.PUSH, child, 9, queue)
        yield events.make(EventType.VISITED, node, 3, queue)
    yield events.make(EventType.NOT_FOUND, None, 10, queue)