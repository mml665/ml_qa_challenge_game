from __future__ import annotations
import tkinter as tk
from tkinter import ttk

FONT_TITLE = ("Microsoft YaHei", 22, "bold")
FONT_SUBTITLE = ("Microsoft YaHei", 14, "bold")
FONT_TEXT = ("Microsoft YaHei", 11)
FONT_SMALL = ("Microsoft YaHei", 9)

class BaseScreen(ttk.Frame):
    def __init__(self, master, app) -> None:
        super().__init__(master)
        self.app = app

    def on_show(self) -> None:
        pass

def clear_children(widget: tk.Widget) -> None:
    for child in widget.winfo_children():
        child.destroy()

def make_button(parent: tk.Widget, text: str, command, width: int = 18) -> ttk.Button:
    return ttk.Button(parent, text=text, command=command, width=width)

def section_title(parent: tk.Widget, text: str) -> ttk.Label:
    label = ttk.Label(parent, text=text, font=FONT_SUBTITLE)
    label.pack(anchor="w", pady=(8, 6))
    return label

def wrap_label(parent: tk.Widget, text: str, width: int = 760, **kwargs) -> ttk.Label:
    label = ttk.Label(parent, text=text, wraplength=width, justify="left", font=kwargs.pop("font", FONT_TEXT), **kwargs)
    label.pack(anchor="w", pady=4)
    return label
