import customtkinter as ctk

from algorithms import ALGORITHMS
from core.events import EventType
from core.tree import build_tree, parse_numbers
from ui import theme
from ui.code_panel import CodePanel
from ui.player import Player
from ui.structure_panel import StructurePanel
from ui.tree_canvas import NODE_COLORS, TreeCanvas

LEGEND = [
    ("Unvisited", theme.NODE_UNVISITED),
    ("In queue / stack", theme.NODE_FRONTIER),
    ("Current", theme.NODE_CURRENT),
    ("Visited", theme.NODE_VISITED),
    ("Found / path", theme.NODE_FOUND),
]


class App(ctk.CTk):
    def __init__(self):
        ctk.set_appearance_mode("dark")
        super().__init__()
        self.title("Algorithm Visualizer")
        self.geometry("1200x720")
        self.minsize(1200, 720)
        self.configure(fg_color=theme.BG_MAIN)

        self.root_node = None
        self.shown_step = 0
        self.font = (theme.FONT_UI, theme.FONT_SIZE_UI)

        self.build_first_row()
        self.build_second_row()
        self.build_third_row()
        self.build_message()
        self.build_status_bar()
        self.build_body()

        self.player = Player(self, self.on_progress, self.on_commit, self.on_finish)
        self.on_algorithm_change(self.algorithm.get())
        self.draw_tree()

    def build_first_row(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(16, 4))

        self.algorithm = ctk.CTkOptionMenu(
            row,
            values=list(ALGORITHMS.keys()),
            width=100,
            command=self.on_algorithm_change,
            fg_color=theme.ACCENT,
            button_color=theme.ACCENT,
            button_hover_color=theme.ACCENT_HOVER,
            font=self.font,
        )
        self.algorithm.pack(side="left")

        label = ctk.CTkLabel(row, text="Numbers:", text_color=theme.TEXT, font=self.font)
        label.pack(side="left", padx=(16, 0))

        self.entry = ctk.CTkEntry(
            row,
            width=360,
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
            text_color=theme.TEXT,
            font=self.font,
        )
        self.entry.insert(0, "5 3 8 1 4 7 9")
        self.entry.pack(side="left", padx=8)
        self.entry.bind("<Return>", self.on_enter_draw)

        self.draw_button = ctk.CTkButton(
            row,
            text="Draw tree",
            command=self.draw_tree,
            fg_color=theme.ACCENT,
            hover_color=theme.ACCENT_HOVER,
            font=self.font,
        )
        self.draw_button.pack(side="left")

    def build_second_row(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=4)

        label = ctk.CTkLabel(row, text="Search for:", text_color=theme.TEXT, font=self.font)
        label.pack(side="left")

        self.target_entry = ctk.CTkEntry(
            row,
            width=80,
            fg_color=theme.BG_INPUT,
            border_color=theme.BORDER,
            text_color=theme.TEXT,
            font=self.font,
        )
        self.target_entry.insert(0, "4")
        self.target_entry.pack(side="left", padx=8)
        self.target_entry.bind("<Return>", self.on_enter_start)

        self.start_button = ctk.CTkButton(
            row,
            text="Start",
            width=80,
            command=self.start,
            fg_color=theme.ACCENT,
            hover_color=theme.ACCENT_HOVER,
            font=self.font,
        )
        self.start_button.pack(side="left")

        self.pause_button = ctk.CTkButton(
            row,
            text="Pause",
            width=80,
            command=self.pause_resume,
            fg_color=theme.BG_INPUT,
            hover_color=theme.BORDER,
            font=self.font,
        )
        self.pause_button.pack(side="left", padx=(8, 0))

        self.step_button = ctk.CTkButton(
            row,
            text="Step",
            width=80,
            command=self.step,
            fg_color=theme.BG_INPUT,
            hover_color=theme.BORDER,
            font=self.font,
        )
        self.step_button.pack(side="left", padx=(8, 0))

        self.reset_button = ctk.CTkButton(
            row,
            text="Reset",
            width=80,
            command=self.reset,
            fg_color=theme.BG_INPUT,
            hover_color=theme.BORDER,
            font=self.font,
        )
        self.reset_button.pack(side="left", padx=(8, 0))

    def build_third_row(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=4)

        label = ctk.CTkLabel(row, text="Delay per step:", text_color=theme.TEXT, font=self.font)
        label.pack(side="left")

        self.slider = ctk.CTkSlider(
            row,
            from_=0.1,
            to=1.5,
            number_of_steps=14,
            width=240,
            command=self.on_speed_change,
            button_color=theme.ACCENT,
            button_hover_color=theme.ACCENT_HOVER,
            progress_color=theme.ACCENT,
        )
        self.slider.set(0.4)
        self.slider.pack(side="left", padx=8)

        self.speed_label = ctk.CTkLabel(
            row, text="0.4 s", text_color=theme.TEXT_MUTED, font=self.font
        )
        self.speed_label.pack(side="left")

    def build_message(self):
        self.message = ctk.CTkLabel(
            self, text="", anchor="w", text_color=theme.ERROR, font=self.font
        )
        self.message.pack(fill="x", padx=16)

    def build_status_bar(self):
        bar = ctk.CTkFrame(self, fg_color=theme.BG_PANEL, corner_radius=0)
        bar.pack(side="bottom", fill="x", padx=16, pady=(0, 16))

        self.status_label = ctk.CTkLabel(
            bar,
            text="Step 0  |  Ready",
            anchor="w",
            text_color=theme.TEXT,
            font=self.font,
        )
        self.status_label.pack(side="left", padx=12, pady=8)

        legend = ctk.CTkFrame(bar, fg_color="transparent")
        legend.pack(side="right", padx=8)

        small_font = (theme.FONT_UI, theme.FONT_SIZE_SMALL)
        for name, color in LEGEND:
            box = ctk.CTkFrame(legend, width=14, height=14, corner_radius=4, fg_color=color)
            box.pack(side="left", padx=(12, 4))
            label = ctk.CTkLabel(
                legend, text=name, text_color=theme.TEXT_MUTED, font=small_font
            )
            label.pack(side="left")

    def build_body(self):
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=16, pady=(4, 8))

        self.code_panel = CodePanel(body)
        self.code_panel.pack(side="left", fill="y", padx=(0, 8))

        right = ctk.CTkFrame(body, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True)

        self.structure_panel = StructurePanel(right)
        self.structure_panel.pack(side="bottom", fill="x", pady=(8, 0))

        self.canvas = TreeCanvas(right)
        self.canvas.pack(fill="both", expand=True)

    def on_enter_draw(self, event):
        self.draw_tree()

    def on_enter_start(self, event):
        self.start()

    def show(self, text, color=theme.ERROR):
        self.message.configure(text=text, text_color=color)

    def set_running(self, running):
        state = "normal"
        if running:
            state = "disabled"
        self.algorithm.configure(state=state)
        self.entry.configure(state=state)
        self.draw_button.configure(state=state)
        self.target_entry.configure(state=state)
        self.start_button.configure(state=state)

    def on_algorithm_change(self, name):
        self.code_panel.set_code(ALGORITHMS[name]["code"])
        self.structure_panel.set_name(ALGORITHMS[name]["structure_name"])

    def on_speed_change(self, value):
        self.player.step_delay = value
        self.speed_label.configure(text="%.1f s" % value)

    def draw_tree(self):
        try:
            values = parse_numbers(self.entry.get())
        except ValueError as error:
            self.show(str(error))
            return
        self.show("")
        self.root_node = build_tree(values)
        self.canvas.set_tree(self.root_node)
        self.structure_panel.clear()

    def prepare_run(self):
        if self.root_node is None:
            self.show("Draw a tree first.")
            return False
        try:
            target = int(self.target_entry.get().strip())
        except ValueError:
            self.show("The target must be an integer.")
            return False
        self.show("")
        self.canvas.reset()
        self.code_panel.highlight_line(0)
        self.structure_panel.clear()
        self.reset_status()
        algorithm = ALGORITHMS[self.algorithm.get()]
        events = list(algorithm["func"](self.root_node, target))
        self.player.load(events)
        self.pause_button.configure(text="Pause")
        self.set_running(True)
        return True

    def start(self):
        if self.prepare_run():
            self.player.start()

    def pause_resume(self):
        if self.player.running:
            self.player.pause()
            self.pause_button.configure(text="Resume")
        elif self.player.active():
            self.player.resume()
            self.pause_button.configure(text="Pause")

    def step(self):
        if not self.player.active():
            if not self.prepare_run():
                return
        if self.player.running:
            self.player.pause()
        self.pause_button.configure(text="Resume")
        self.player.step()

    def reset(self):
        self.player.load([])
        self.canvas.reset()
        self.code_panel.highlight_line(0)
        self.structure_panel.clear()
        self.reset_status()
        self.show("")
        self.set_running(False)
        self.pause_button.configure(text="Pause")

    def reset_status(self):
        self.shown_step = 0
        self.status_label.configure(text="Step 0  |  Ready")

    def describe(self, event):
        nodes = self.canvas.nodes
        structure = ALGORITHMS[self.algorithm.get()]["structure_name"].lower()
        kind = event.type

        if kind is EventType.PUSH:
            return "Add node %d to the %s" % (nodes[event.node_id].value, structure)
        if kind is EventType.POP:
            return "Take node %d out of the %s" % (nodes[event.node_id].value, structure)
        if kind is EventType.CHECK:
            return "Check node %d: is it the target?" % nodes[event.node_id].value
        if kind is EventType.TRAVERSE:
            return "Go down from node %d to node %d" % (
                nodes[event.parent_id].value,
                nodes[event.node_id].value,
            )
        if kind is EventType.VISITED:
            return "Node %d is done" % nodes[event.node_id].value
        if kind is EventType.FOUND:
            return "Target found at node %d" % nodes[event.node_id].value
        if kind is EventType.PATH:
            return "Mark the path: %d to %d" % (
                nodes[event.parent_id].value,
                nodes[event.node_id].value,
            )
        return "The %s is empty, target not found" % structure

    def set_status(self, event):
        if event.step == self.shown_step:
            return
        self.shown_step = event.step
        text = "Step %d  |  %s" % (event.step, self.describe(event))
        self.status_label.configure(text=text)

    def on_progress(self, event, progress):
        self.canvas.animate(event, progress)
        self.code_panel.highlight_line(event.line)
        self.set_status(event)

    def build_structure_items(self, event):
        items = []
        for node_id in event.structure:
            text = str(self.canvas.nodes[node_id].value)
            color = NODE_COLORS[self.canvas.node_states[node_id]]
            items.append((text, color))
        return items

    def show_result_message(self, event):
        if event.type is EventType.FOUND:
            self.show("Target found.", theme.NODE_FOUND)
        elif event.type is EventType.NOT_FOUND:
            self.show("Target not found.")

    def on_commit(self, event):
        self.canvas.apply_event(event)
        self.code_panel.highlight_line(event.line)
        self.set_status(event)
        items = self.build_structure_items(event)
        self.structure_panel.set_items(items)
        self.show_result_message(event)

    def on_finish(self):
        self.set_running(False)
        self.pause_button.configure(text="Pause")