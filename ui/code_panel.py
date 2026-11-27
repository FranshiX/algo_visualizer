import tkinter as tk

from ui import theme


class CodePanel(tk.Text):
    def __init__(self, master):
        super().__init__(
            master,
            width=50,
            bg=theme.BG_PANEL,
            fg=theme.TEXT,
            font=(theme.FONT_CODE, theme.FONT_SIZE_CODE),
            borderwidth=0,
            highlightthickness=0,
            padx=12,
            pady=12,
            wrap="none",
            cursor="arrow",
            state="disabled",
        )
        self.tag_configure("highlight", background=theme.CODE_HIGHLIGHT)
        self.tag_configure("number", foreground=theme.TEXT_MUTED)

    def set_code(self, code):
        self.configure(state="normal")
        self.delete("1.0", "end")
        lines = code.split("\n")
        for index in range(len(lines)):
            number = index + 1
            self.insert("end", "%2d  %s\n" % (number, lines[index]))
            self.tag_add("number", "%d.0" % number, "%d.4" % number)
        self.configure(state="disabled")

    def highlight_line(self, number):
        self.tag_remove("highlight", "1.0", "end")
        if number > 0:
            self.tag_add("highlight", "%d.0" % number, "%d.end+1c" % number)