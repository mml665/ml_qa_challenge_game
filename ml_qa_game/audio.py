from __future__ import annotations
import tkinter as tk

class SoundSystem:
    def __init__(self, root: tk.Tk, enabled: bool = True) -> None:
        self.root = root
        self.enabled = enabled  #默认开启音效

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled

    def click(self) -> None:        #点击音效
        self._bell()

    def correct(self) -> None:      #正确音效
        self._bell()

    def wrong(self) -> None:       #错误音效
        self._bell()

    def victory(self) -> None:      #胜利音效
        self._bell()
        self.root.after(120, self._bell)

    def defeat(self) -> None:
        self._bell()

    def _bell(self) -> None:
        if self.enabled:
            try:
                self.root.bell()
            except tk.TclError:
                pass
