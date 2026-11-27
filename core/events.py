from enum import Enum


class EventType(Enum):
    PUSH = 1
    POP = 2
    TRAVERSE = 3
    CHECK = 4
    VISITED = 5
    FOUND = 6
    NOT_FOUND = 7
    PATH = 8


class Event:
    def __init__(self, type, node_id, parent_id, line, structure, step):
        self.type = type
        self.node_id = node_id
        self.parent_id = parent_id
        self.line = line
        self.structure = structure
        self.step = step