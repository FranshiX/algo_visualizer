from core.events import Event, EventType


class EventFactory:
    def __init__(self):
        self.step_counter = 0

    def make(self, event_type, node, line, structure, parent=None):
        self.step_counter = self.step_counter + 1

        if node is not None:
            node_id = node.id
        else:
            node_id = None

        if parent is not None:
            parent_id = parent.id
        else:
            parent_id = None

        structure_ids = []
        for item in structure:
            structure_ids.append(item.id)

        return Event(
            type=event_type,
            node_id=node_id,
            parent_id=parent_id,
            line=line,
            structure=structure_ids,
            step=self.step_counter,
        )

    def path(self, target, line, structure):
        chain = []
        current = target
        while current.parent is not None:
            chain.append(current)
            current = current.parent
        chain.reverse()
        for node in chain:
            yield self.make(EventType.PATH, node, line, structure, node.parent)