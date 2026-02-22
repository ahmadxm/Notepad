"""Desktop Notepad clone built with Tkinter."""

from __future__ import annotations

from pathlib import Path

try:
    import tkinter as tk
    from tkinter import colorchooser, filedialog, messagebox, simpledialog
except ModuleNotFoundError as exc:  # pragma: no cover
    raise SystemExit(
        "Tkinter is not available in this Python build. "
        "Install a Python distribution that includes Tk/Tcl support."
    ) from exc


class NotepadApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Untitled - Notepad")
        self.root.geometry("980x680")

        self.file_path: Path | None = None
        self.dirty = False
        self.word_wrap_enabled = False
        self.dark_mode = tk.BooleanVar(value=False)
        self.font_size = 11

        self.themes = self._build_themes()
        self.current_theme = tk.StringVar(value="Classic Light")

        self.subreddit = "r/Python"
        self.reddit_mode = tk.BooleanVar(value=False)
        self.vote_scores: dict[int, int] = {}

        self._app_icon: tk.PhotoImage | None = None

        self._set_app_icon()
        self._build_ui()
        self._bind_shortcuts()
        self.apply_theme(self.current_theme.get())
        self._update_status()

    def _set_app_icon(self) -> None:
        icon = tk.PhotoImage(width=16, height=16)
        icon.put("#0b57d0", to=(0, 0, 16, 16))
        icon.put("#ffffff", to=(3, 2, 13, 14))
        icon.put("#0b57d0", to=(4, 4, 12, 5))
        icon.put("#0b57d0", to=(4, 7, 12, 8))
        icon.put("#0b57d0", to=(4, 10, 9, 11))
        self._app_icon = icon
        self.root.iconphoto(True, self._app_icon)

    def _build_ui(self) -> None:
        self.text = tk.Text(self.root, undo=True, wrap="none", font=("Consolas", self.font_size))
        self.text.pack(fill="both", expand=True)

        self.status = tk.Label(self.root, anchor="w", relief="sunken", bd=1)
        self.status.pack(fill="x", side="bottom")

        menu_bar = tk.Menu(self.root)
        self.root.config(menu=menu_bar)

        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label="New", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Open...", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label="Save As...", command=self.save_file_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit_app)
        menu_bar.add_cascade(label="File", menu=file_menu)

        format_menu = tk.Menu(menu_bar, tearoff=False)
        format_menu.add_command(label="Toggle Word Wrap", accelerator="Ctrl+W", command=self.toggle_word_wrap)
        menu_bar.add_cascade(label="Format", menu=format_menu)

        reddit_menu = tk.Menu(menu_bar, tearoff=False)
        reddit_menu.add_checkbutton(label="Reddit Mode", variable=self.reddit_mode, command=self._update_status)
        reddit_menu.add_command(label="Set Subreddit", command=self.set_subreddit)
        reddit_menu.add_command(label="Upvote Current Line", accelerator="Ctrl+U", command=lambda: self.vote_line(1))
        reddit_menu.add_command(label="Downvote Current Line", accelerator="Ctrl+D", command=lambda: self.vote_line(-1))
        menu_bar.add_cascade(label="Reddit", menu=reddit_menu)

        advanced_menu = tk.Menu(menu_bar, tearoff=False)
        advanced_menu.add_command(label="Find", accelerator="Ctrl+F", command=self.find_text)
        advanced_menu.add_command(label="Replace", accelerator="Ctrl+H", command=self.replace_text)
        advanced_menu.add_separator()
        advanced_menu.add_command(label="Increase Font Size", accelerator="Ctrl+Plus", command=lambda: self.change_font_size(1))
        advanced_menu.add_command(label="Decrease Font Size", accelerator="Ctrl+Minus", command=lambda: self.change_font_size(-1))

        themes_menu = tk.Menu(advanced_menu, tearoff=False)
        for theme_name in self.themes:
            themes_menu.add_radiobutton(
                label=theme_name,
                value=theme_name,
                variable=self.current_theme,
                command=lambda n=theme_name: self.apply_theme(n),
            )
        themes_menu.add_separator()
        themes_menu.add_command(label="Create Custom Theme...", command=self.create_custom_theme)
        advanced_menu.add_cascade(label="Themes", menu=themes_menu)

        advanced_menu.add_checkbutton(
            label="Dark Mode (Quick Toggle)",
            variable=self.dark_mode,
            command=self.toggle_dark_mode,
        )
        menu_bar.add_cascade(label="Advanced", menu=advanced_menu)

        help_menu = tk.Menu(menu_bar, tearoff=False)
        help_menu.add_command(label="About", command=self.show_about)
        menu_bar.add_cascade(label="Help", menu=help_menu)

        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<KeyRelease>", lambda _e: self._update_status())
        self.text.bind("<ButtonRelease>", lambda _e: self._update_status())

    def _build_themes(self) -> dict[str, dict[str, str]]:
        return {
            "Classic Light": {"text_bg": "#ffffff", "text_fg": "#000000", "caret": "#000000", "status_bg": "#f0f0f0", "status_fg": "#000000"},
            "Midnight": {"text_bg": "#0f172a", "text_fg": "#e2e8f0", "caret": "#f8fafc", "status_bg": "#1e293b", "status_fg": "#e2e8f0"},
            "Solarized Dark": {"text_bg": "#002b36", "text_fg": "#93a1a1", "caret": "#fdf6e3", "status_bg": "#073642", "status_fg": "#93a1a1"},
            "Solarized Light": {"text_bg": "#fdf6e3", "text_fg": "#586e75", "caret": "#073642", "status_bg": "#eee8d5", "status_fg": "#586e75"},
            "Monokai": {"text_bg": "#272822", "text_fg": "#f8f8f2", "caret": "#a6e22e", "status_bg": "#3e3d32", "status_fg": "#f8f8f2"},
            "Dracula": {"text_bg": "#282a36", "text_fg": "#f8f8f2", "caret": "#ff79c6", "status_bg": "#44475a", "status_fg": "#f8f8f2"},
            "Nord": {"text_bg": "#2e3440", "text_fg": "#d8dee9", "caret": "#88c0d0", "status_bg": "#3b4252", "status_fg": "#d8dee9"},
            "Gruvbox": {"text_bg": "#282828", "text_fg": "#ebdbb2", "caret": "#fabd2f", "status_bg": "#3c3836", "status_fg": "#ebdbb2"},
            "Forest": {"text_bg": "#1b4332", "text_fg": "#d8f3dc", "caret": "#95d5b2", "status_bg": "#2d6a4f", "status_fg": "#d8f3dc"},
            "Rose Pine": {"text_bg": "#191724", "text_fg": "#e0def4", "caret": "#ebbcba", "status_bg": "#26233a", "status_fg": "#e0def4"},
            "Oceanic": {"text_bg": "#011627", "text_fg": "#d6deeb", "caret": "#82aaff", "status_bg": "#1d3b53", "status_fg": "#d6deeb"},
            "Sunset": {"text_bg": "#2b1b17", "text_fg": "#ffd6ba", "caret": "#ffb4a2", "status_bg": "#5c3d2e", "status_fg": "#ffe8d6"},
            "Lavender": {"text_bg": "#f8f4ff", "text_fg": "#3c2a4d", "caret": "#6d4aa2", "status_bg": "#ece2ff", "status_fg": "#3c2a4d"},
            "Iceberg": {"text_bg": "#161821", "text_fg": "#c6c8d1", "caret": "#84a0c6", "status_bg": "#1f2233", "status_fg": "#c6c8d1"},
            "Paper Gray": {"text_bg": "#f4f4f4", "text_fg": "#222222", "caret": "#444444", "status_bg": "#e0e0e0", "status_fg": "#222222"},
        }

    def apply_theme(self, theme_name: str) -> None:
        theme = self.themes.get(theme_name)
        if not theme:
            return
        self.current_theme.set(theme_name)
        self.text.config(bg=theme["text_bg"], fg=theme["text_fg"], insertbackground=theme["caret"])
        self.status.config(bg=theme["status_bg"], fg=theme["status_fg"])
        self.dark_mode.set(theme_name not in {"Classic Light", "Solarized Light", "Lavender", "Paper Gray"})
        self._update_status()

    def create_custom_theme(self) -> None:
        name = simpledialog.askstring("Custom Theme", "Theme name:", parent=self.root)
        if not name:
            return
        name = name.strip()
        if not name:
            return

        base = self.themes.get(self.current_theme.get(), self.themes["Classic Light"]).copy()
        for key, prompt in (
            ("text_bg", "Text background"),
            ("text_fg", "Text color"),
            ("caret", "Caret color"),
            ("status_bg", "Status background"),
            ("status_fg", "Status color"),
        ):
            color = colorchooser.askcolor(title=f"{prompt} for {name}", initialcolor=base[key], parent=self.root)[1]
            if color:
                base[key] = color

        self.themes[name] = base
        self.current_theme.set(name)
        self.apply_theme(name)
        messagebox.showinfo("Theme Added", f"Theme '{name}' is now available in Advanced -> Themes.")

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-n>", lambda _e: self.new_file())
        self.root.bind("<Control-o>", lambda _e: self.open_file())
        self.root.bind("<Control-s>", lambda _e: self.save_file())
        self.root.bind("<Control-w>", lambda _e: self.toggle_word_wrap())
        self.root.bind("<Control-u>", lambda _e: self.vote_line(1))
        self.root.bind("<Control-d>", lambda _e: self.vote_line(-1))
        self.root.bind("<Control-f>", lambda _e: self.find_text())
        self.root.bind("<Control-h>", lambda _e: self.replace_text())
        self.root.bind("<Control-minus>", lambda _e: self.change_font_size(-1))
        self.root.bind("<Control-plus>", lambda _e: self.change_font_size(1))
        self.root.bind("<Control-equal>", lambda _e: self.change_font_size(1))

    def _on_modified(self, _event: tk.Event) -> None:
        if self.text.edit_modified():
            self.dirty = True
            self._update_title()
            self._update_status()
            self.text.edit_modified(False)

    def _current_line_index(self) -> int:
        line_s, _ = self.text.index("insert").split(".")
        return int(line_s) - 1

    def _update_title(self) -> None:
        name = self.file_path.name if self.file_path else "Untitled"
        marker = " *" if self.dirty else ""
        self.root.title(f"{name}{marker} - Notepad")

    def _document_metrics(self) -> tuple[int, int]:
        content = self.text.get("1.0", "end-1c")
        chars = len(content)
        words = len(content.split())
        return words, chars

    def _update_status(self) -> None:
        line_s, col_s = self.text.index("insert").split(".")
        line_no = int(line_s)
        col_no = int(col_s) + 1
        words, chars = self._document_metrics()

        segments = [
            f"Theme: {self.current_theme.get()}",
            f"Wrap: {'On' if self.word_wrap_enabled else 'Off'}",
            f"Words: {words}",
            f"Chars: {chars}",
            f"Ln {line_no}, Col {col_no}",
        ]

        if self.reddit_mode.get():
            score = self.vote_scores.get(self._current_line_index(), 0)
            segments.insert(0, f"{self.subreddit}")
            segments.insert(1, f"Karma {score:+d}")

        self.status.config(text="  |  ".join(segments))

    def ask_discard(self) -> bool:
        if not self.dirty:
            return True
        answer = messagebox.askyesnocancel("Notepad", "Save changes before continuing?")
        if answer is None:
            return False
        if answer:
            return self.save_file()
        return True

    def new_file(self) -> None:
        if not self.ask_discard():
            return
        self.text.delete("1.0", "end")
        self.file_path = None
        self.vote_scores.clear()
        self.dirty = False
        self._update_title()
        self._update_status()

    def open_file(self) -> None:
        if not self.ask_discard():
            return
        chosen = filedialog.askopenfilename(filetypes=[("Text", "*.txt"), ("All", "*.*")])
        if not chosen:
            return
        path = Path(chosen)
        content = path.read_text(encoding="utf-8", errors="replace")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content)
        self.file_path = path
        self.vote_scores.clear()
        self.dirty = False
        self._update_title()
        self._update_status()

    def save_file(self) -> bool:
        if self.file_path is None:
            return self.save_file_as()
        self.file_path.write_text(self.text.get("1.0", "end-1c"), encoding="utf-8")
        self.dirty = False
        self._update_title()
        self._update_status()
        return True

    def save_file_as(self) -> bool:
        chosen = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text", "*.txt"), ("All", "*.*")])
        if not chosen:
            return False
        self.file_path = Path(chosen)
        return self.save_file()

    def toggle_word_wrap(self) -> None:
        self.word_wrap_enabled = not self.word_wrap_enabled
        self.text.config(wrap="word" if self.word_wrap_enabled else "none")
        self._update_status()

    def find_text(self) -> None:
        query = simpledialog.askstring("Find", "Find text:", parent=self.root)
        if not query:
            return

        self.text.tag_remove("search", "1.0", "end")
        start = "1.0"
        count = tk.IntVar()
        matches = 0
        while True:
            pos = self.text.search(query, start, stopindex="end", count=count, nocase=True)
            if not pos:
                break
            end = f"{pos}+{count.get()}c"
            self.text.tag_add("search", pos, end)
            start = end
            matches += 1

        self.text.tag_config("search", background="#ffe58a", foreground="#111")
        self.status.config(text=f"Find: {matches} match(es)")

    def replace_text(self) -> None:
        find_value = simpledialog.askstring("Replace", "Find:", parent=self.root)
        if not find_value:
            return
        replace_value = simpledialog.askstring("Replace", "Replace with:", parent=self.root)
        if replace_value is None:
            return

        content = self.text.get("1.0", "end-1c")
        count = content.count(find_value)
        if count == 0:
            self.status.config(text="Replace: no matches")
            return

        self.text.delete("1.0", "end")
        self.text.insert("1.0", content.replace(find_value, replace_value))
        self.dirty = True
        self._update_title()
        self.status.config(text=f"Replace: {count} replacement(s)")

    def change_font_size(self, delta: int) -> None:
        self.font_size = max(8, min(40, self.font_size + delta))
        self.text.config(font=("Consolas", self.font_size))
        self._update_status()

    def toggle_dark_mode(self) -> None:
        self.apply_theme("Midnight" if self.dark_mode.get() else "Classic Light")

    def set_subreddit(self) -> None:
        top = tk.Toplevel(self.root)
        top.title("Set Subreddit")
        top.transient(self.root)
        top.grab_set()

        tk.Label(top, text="Subreddit (e.g., r/python):").pack(padx=10, pady=(10, 4))
        entry = tk.Entry(top)
        entry.insert(0, self.subreddit)
        entry.pack(padx=10, pady=4)
        entry.focus_set()

        def apply() -> None:
            value = entry.get().strip()
            if value:
                self.subreddit = value if value.startswith("r/") else f"r/{value}"
                self._update_status()
            top.destroy()

        tk.Button(top, text="Apply", command=apply).pack(pady=(4, 10))

    def vote_line(self, delta: int) -> None:
        line_idx = self._current_line_index()
        self.vote_scores[line_idx] = self.vote_scores.get(line_idx, 0) + delta
        self._update_status()

    def show_about(self) -> None:
        messagebox.showinfo(
            "About Notepad",
            "Notepad\nPython Tkinter edition\nIncludes Reddit mode, advanced tools, and many themes.",
        )

    def quit_app(self) -> None:
        if self.ask_discard():
            self.root.destroy()


def main() -> None:
    root = tk.Tk()
    app = NotepadApp(root)
    root.protocol("WM_DELETE_WINDOW", app.quit_app)
    root.mainloop()


if __name__ == "__main__":
    main()
