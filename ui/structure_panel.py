import tkinter as tk

from ui import theme


class StructurePanel(tk.Canvas):
    def __init__(self, master):
        super().__init__(master, height=110, bg=theme.BG_PANEL, highlightthickness=0)
        self.name = ""
        self.items = []
        self.start_x = 90
        self.gap = 6
        self.bind("<Configure>", self.on_resize)

    def set_name(self, name):
        self.name = name
        self.items = []
        self.redraw()

    def set_items(self, items):
        self.items = items
        self.redraw()

    def clear(self):
        self.items = []
        self.redraw()

    def on_resize(self, event):
        self.redraw()

    def redraw(self):
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        if width < 10 or height < 10:
            return

        center_y = height / 2 - 8
        self.draw_title(center_y)

        if len(self.items) == 0:
            self.draw_empty(center_y)
            return

        size = self.compute_size(width)
        self.draw_items(center_y, size)
        self.draw_labels(center_y, size)

    def draw_title(self, center_y):
        self.create_text(
            12, center_y,
            text=self.name,
            anchor="w",
            fill=theme.TEXT,
            font=(theme.FONT_UI, theme.FONT_SIZE_UI, "bold"),
        )

    def draw_empty(self, center_y):
        self.create_text(
            self.start_x, center_y,
            text="empty",
            anchor="w",
            fill=theme.TEXT_MUTED,
            font=(theme.FONT_UI, theme.FONT_SIZE_UI),
        )

    def compute_size(self, width):
        count = len(self.items)
        size = (width - self.start_x - 12) / count - self.gap
        if size > 44:
            size = 44
        if size < 16:
            size = 16
        return size

    def draw_items(self, center_y, size):
        font_size = theme.FONT_SIZE_NODE
        if size < 30:
            font_size = 8

        for index in range(len(self.items)):
            item = self.items[index]
            text = item[0]
            color = item[1]
            left = self.start_x + index * (size + self.gap)
            top = center_y - size / 2
            self.create_rectangle(
                left, top, left + size, top + size,
                fill=color,
                outline="",
            )
            self.create_text(
                left + size / 2, center_y,
                text=text,
                fill=theme.TEXT,
                font=(theme.FONT_UI, font_size, "bold"),
            )

    def draw_labels(self, center_y, size):
        count = len(self.items)
        label_y = center_y + 36
        first_x = self.start_x + size / 2
        last_x = self.start_x + (count - 1) * (size + self.gap) + size / 2

        if self.name == "Queue":
            if count == 1:
                self.draw_label(first_x, label_y, "front / back")
            else:
                self.draw_label(first_x, label_y, "front")
                self.draw_label(last_x, label_y, "back")
        else:
            self.draw_label(last_x, label_y, "top")

    def draw_label(self, x, y, text):
        self.create_text(
            x, y,
            text=text,
            fill=theme.TEXT_MUTED,
            font=(theme.FONT_UI, 10),
        )