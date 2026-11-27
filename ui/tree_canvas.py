import math
import tkinter as tk
from enum import Enum

from core.events import EventType
from core.tree import all_nodes, compute_positions, tree_depth
from ui import theme


class NodeState(Enum):
    UNVISITED = 1
    FRONTIER = 2
    CURRENT = 3
    VISITED = 4
    FOUND = 5
    PATH = 6


class EdgeState(Enum):
    DEFAULT = 1
    ACTIVE = 2
    PATH = 3


NODE_COLORS = {
    NodeState.UNVISITED: theme.NODE_UNVISITED,
    NodeState.FRONTIER: theme.NODE_FRONTIER,
    NodeState.CURRENT: theme.NODE_CURRENT,
    NodeState.VISITED: theme.NODE_VISITED,
    NodeState.FOUND: theme.NODE_FOUND,
    NodeState.PATH: theme.NODE_FOUND,
}

EDGE_COLORS = {
    EdgeState.DEFAULT: theme.EDGE_DEFAULT,
    EdgeState.ACTIVE: theme.EDGE_ACTIVE,
    EdgeState.PATH: theme.EDGE_PATH,
}


def hex_to_rgb(color):
    red = int(color[1:3], 16)
    green = int(color[3:5], 16)
    blue = int(color[5:7], 16)
    return red, green, blue


def lerp_color(old_color, new_color, t):
    old_red, old_green, old_blue = hex_to_rgb(old_color)
    new_red, new_green, new_blue = hex_to_rgb(new_color)
    red = int(old_red + (new_red - old_red) * t)
    green = int(old_green + (new_green - old_green) * t)
    blue = int(old_blue + (new_blue - old_blue) * t)
    return "#%02x%02x%02x" % (red, green, blue)


class TreeCanvas(tk.Canvas):
    def __init__(self, master):
        super().__init__(master, bg=theme.BG_PANEL, highlightthickness=0)
        self.root_node = None
        self.nodes = {}
        self.positions = {}
        self.radius = theme.NODE_RADIUS
        self.node_states = {}
        self.edge_states = {}
        self.anim_event = None
        self.anim_progress = 0.0
        self.bind("<Configure>", self.on_resize)

    def set_tree(self, root):
        self.root_node = root
        self.nodes = all_nodes(root)
        self.reset()

    def reset(self):
        self.node_states = {}
        self.edge_states = {}
        self.anim_event = None
        self.anim_progress = 0.0
        for node_id in self.nodes:
            self.node_states[node_id] = NodeState.UNVISITED
        for node in self.nodes.values():
            if node.parent is not None:
                self.edge_states[(node.parent.id, node.id)] = EdgeState.DEFAULT
        self.redraw()

    def changes_for(self, event):
        node_changes = {}
        edge_changes = {}
        kind = event.type

        if kind is EventType.PUSH:
            node_changes[event.node_id] = NodeState.FRONTIER
        elif kind is EventType.POP:
            node_changes[event.node_id] = NodeState.CURRENT
        elif kind is EventType.CHECK:
            node_changes[event.node_id] = NodeState.CURRENT
        elif kind is EventType.TRAVERSE:
            edge_changes[(event.parent_id, event.node_id)] = EdgeState.ACTIVE
        elif kind is EventType.VISITED:
            node_changes[event.node_id] = NodeState.VISITED
        elif kind is EventType.FOUND:
            node_changes[event.node_id] = NodeState.FOUND
        elif kind is EventType.PATH:
            edge_changes[(event.parent_id, event.node_id)] = EdgeState.PATH
            path_ids = [event.parent_id, event.node_id]
            for node_id in path_ids:
                if self.node_states[node_id] is not NodeState.FOUND:
                    node_changes[node_id] = NodeState.PATH

        return node_changes, edge_changes

    def animate(self, event, progress):
        self.anim_event = event
        self.anim_progress = progress
        self.redraw()

    def apply_event(self, event):
        node_changes, edge_changes = self.changes_for(event)
        for node_id in node_changes:
            self.node_states[node_id] = node_changes[node_id]
        for edge in edge_changes:
            self.edge_states[edge] = edge_changes[edge]
        self.anim_event = None
        self.anim_progress = 0.0
        self.redraw()

    def on_resize(self, event):
        self.redraw()

    def compute_layout(self, width, height):
        levels = tree_depth(self.root_node)

        gap = theme.LEVEL_GAP
        if levels > 1:
            available = height - theme.MARGIN_TOP - theme.MARGIN_BOTTOM
            gap = available / (levels - 1)
            if gap > theme.LEVEL_GAP:
                gap = theme.LEVEL_GAP
            if gap < 40:
                gap = 40

        if levels >= 5:
            self.radius = theme.NODE_RADIUS_SMALL
        else:
            self.radius = theme.NODE_RADIUS

        self.positions = compute_positions(
            self.root_node, width, theme.MARGIN_X, theme.MARGIN_TOP, gap
        )

    def redraw(self):
        self.delete("all")
        if self.root_node is None:
            return
        width = self.winfo_width()
        height = self.winfo_height()
        if width < 10 or height < 10:
            return

        self.compute_layout(width, height)

        node_changes = {}
        edge_changes = {}
        if self.anim_event is not None:
            node_changes, edge_changes = self.changes_for(self.anim_event)

        self.draw_edges(edge_changes)
        self.draw_nodes(node_changes)

    def draw_edges(self, edge_changes):
        for edge in self.edge_states:
            state = self.edge_states[edge]
            parent_x, parent_y = self.positions[edge[0]]
            child_x, child_y = self.positions[edge[1]]
            self.create_line(
                parent_x, parent_y, child_x, child_y,
                fill=EDGE_COLORS[state],
                width=theme.EDGE_WIDTH,
                capstyle=tk.ROUND,
            )

        for edge in edge_changes:
            new_state = edge_changes[edge]
            parent_x, parent_y = self.positions[edge[0]]
            child_x, child_y = self.positions[edge[1]]
            end_x = parent_x + (child_x - parent_x) * self.anim_progress
            end_y = parent_y + (child_y - parent_y) * self.anim_progress
            self.create_line(
                parent_x, parent_y, end_x, end_y,
                fill=EDGE_COLORS[new_state],
                width=theme.EDGE_WIDTH,
                capstyle=tk.ROUND,
            )

    def draw_nodes(self, node_changes):
        for node_id in self.nodes:
            self.draw_node(node_id, node_changes)

    def draw_node(self, node_id, node_changes):
        node = self.nodes[node_id]
        x, y = self.positions[node_id]
        color = NODE_COLORS[self.node_states[node_id]]
        radius = self.radius

        if node_id in node_changes:
            new_state = node_changes[node_id]
            color = lerp_color(color, NODE_COLORS[new_state], self.anim_progress)
            if new_state is NodeState.CURRENT:
                radius = radius * (1 + 0.15 * math.sin(self.anim_progress * math.pi))

        self.create_oval(
            x - radius, y - radius, x + radius, y + radius,
            fill=color,
            outline="",
        )

        text = str(node.value)
        size = theme.FONT_SIZE_NODE
        if len(text) > 3:
            size = theme.FONT_SIZE_NODE - 3
        self.create_text(
            x, y,
            text=text,
            fill=theme.TEXT,
            font=(theme.FONT_UI, size, "bold"),
        )