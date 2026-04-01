import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog


class Notepad:
    def __init__(self, root):
        self.root = root
        self.root.title("メモ帳")
        self.root.geometry("700x500")
        self.current_file = None

        self._build_menu()
        self._build_editor()

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="新規 (Ctrl+N)", command=self.new_file)
        file_menu.add_command(label="開く (Ctrl+O)", command=self.open_file)
        file_menu.add_command(label="保存 (Ctrl+S)", command=self.save_file)
        file_menu.add_command(label="名前を付けて保存", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="終了", command=self.root.quit)
        menubar.add_cascade(label="ファイル", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="元に戻す (Ctrl+Z)", command=lambda: self.text.edit_undo())
        edit_menu.add_command(label="やり直す (Ctrl+Y)", command=lambda: self.text.edit_redo())
        edit_menu.add_separator()
        edit_menu.add_command(label="すべて選択 (Ctrl+A)", command=self.select_all)
        edit_menu.add_separator()
        edit_menu.add_command(label="検索 (Ctrl+F)", command=self.open_search)
        edit_menu.add_command(label="置換 (Ctrl+H)", command=self.open_replace)
        menubar.add_cascade(label="編集", menu=edit_menu)

        self.root.config(menu=menubar)

        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-a>", lambda e: self.select_all())
        self.root.bind("<Control-f>", lambda e: self.open_search())
        self.root.bind("<Control-h>", lambda e: self.open_replace())

    def _build_editor(self):
        frame = tk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.text = tk.Text(
            frame,
            yscrollcommand=scrollbar.set,
            undo=True,
            font=("Helvetica", 13),
            wrap=tk.WORD,
        )
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.text.yview)

        self.status = tk.Label(self.root, text="新規ファイル", anchor=tk.W)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        self.text.tag_config("highlight", background="yellow", foreground="black")

    def new_file(self):
        if self._confirm_discard():
            self.text.delete("1.0", tk.END)
            self.current_file = None
            self.root.title("メモ帳")
            self.status.config(text="新規ファイル")

    def open_file(self):
        if not self._confirm_discard():
            return
        path = filedialog.askopenfilename(filetypes=[("テキストファイル", "*.txt"), ("すべてのファイル", "*.*")])
        if path:
            with open(path, encoding="utf-8") as f:
                content = f.read()
            self.text.delete("1.0", tk.END)
            self.text.insert(tk.END, content)
            self.current_file = path
            self.root.title(f"メモ帳 — {path}")
            self.status.config(text=path)

    def save_file(self):
        if self.current_file:
            self._write(self.current_file)
        else:
            self.save_as()

    def save_as(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("テキストファイル", "*.txt"), ("すべてのファイル", "*.*")],
        )
        if path:
            self._write(path)
            self.current_file = path
            self.root.title(f"メモ帳 — {path}")
            self.status.config(text=path)

    def _write(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.text.get("1.0", tk.END))
        messagebox.showinfo("保存完了", f"{path} に保存しました")

    def open_search(self):
        SearchDialog(self.root, self.text)

    def open_replace(self):
        ReplaceDialog(self.root, self.text)

    def select_all(self):
        self.text.tag_add(tk.SEL, "1.0", tk.END)
        self.text.mark_set(tk.INSERT, "1.0")
        self.text.see(tk.INSERT)

    def _confirm_discard(self):
        content = self.text.get("1.0", tk.END).strip()
        if content:
            return messagebox.askyesno("確認", "保存されていない変更があります。破棄しますか？")
        return True


class SearchDialog(tk.Toplevel):
    def __init__(self, parent, text_widget):
        super().__init__(parent)
        self.text = text_widget
        self.title("検索")
        self.resizable(False, False)
        self.grab_set()

        tk.Label(self, text="検索ワード:").grid(row=0, column=0, padx=8, pady=8, sticky=tk.W)
        self.entry = tk.Entry(self, width=30)
        self.entry.grid(row=0, column=1, padx=8, pady=8)
        self.entry.focus_set()

        self.ignore_case = tk.BooleanVar(value=True)
        tk.Checkbutton(self, text="大文字小文字を無視", variable=self.ignore_case).grid(
            row=1, column=0, columnspan=2, padx=8, sticky=tk.W
        )

        btn_frame = tk.Frame(self)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=8)
        tk.Button(btn_frame, text="次を検索", command=self.find_next, width=10).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="すべて強調", command=self.highlight_all, width=10).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="クリア", command=self.clear_highlights, width=10).pack(side=tk.LEFT, padx=4)

        self.bind("<Return>", lambda e: self.find_next())
        self._last_pos = "1.0"

    def _keyword(self):
        return self.entry.get()

    def find_next(self):
        keyword = self._keyword()
        if not keyword:
            return
        flags = [] if not self.ignore_case.get() else ["-nocase"]
        pos = self.text.search(keyword, self._last_pos, stopindex=tk.END, nocase=self.ignore_case.get())
        if not pos:
            # wrap around
            pos = self.text.search(keyword, "1.0", stopindex=tk.END, nocase=self.ignore_case.get())
        if pos:
            end = f"{pos}+{len(keyword)}c"
            self.text.tag_remove(tk.SEL, "1.0", tk.END)
            self.text.tag_add(tk.SEL, pos, end)
            self.text.mark_set(tk.INSERT, pos)
            self.text.see(pos)
            self._last_pos = end
        else:
            messagebox.showinfo("検索", f"「{keyword}」は見つかりませんでした", parent=self)

    def highlight_all(self):
        keyword = self._keyword()
        if not keyword:
            return
        self.clear_highlights()
        start = "1.0"
        count = 0
        while True:
            pos = self.text.search(keyword, start, stopindex=tk.END, nocase=self.ignore_case.get())
            if not pos:
                break
            end = f"{pos}+{len(keyword)}c"
            self.text.tag_add("highlight", pos, end)
            start = end
            count += 1
        if count == 0:
            messagebox.showinfo("検索", f"「{keyword}」は見つかりませんでした", parent=self)

    def clear_highlights(self):
        self.text.tag_remove("highlight", "1.0", tk.END)
        self._last_pos = "1.0"


class ReplaceDialog(tk.Toplevel):
    def __init__(self, parent, text_widget):
        super().__init__(parent)
        self.text = text_widget
        self.title("置換")
        self.resizable(False, False)
        self.grab_set()

        tk.Label(self, text="検索ワード:").grid(row=0, column=0, padx=8, pady=6, sticky=tk.W)
        self.search_entry = tk.Entry(self, width=30)
        self.search_entry.grid(row=0, column=1, padx=8, pady=6)
        self.search_entry.focus_set()

        tk.Label(self, text="置換後:").grid(row=1, column=0, padx=8, pady=6, sticky=tk.W)
        self.replace_entry = tk.Entry(self, width=30)
        self.replace_entry.grid(row=1, column=1, padx=8, pady=6)

        self.ignore_case = tk.BooleanVar(value=True)
        tk.Checkbutton(self, text="大文字小文字を無視", variable=self.ignore_case).grid(
            row=2, column=0, columnspan=2, padx=8, sticky=tk.W
        )

        btn_frame = tk.Frame(self)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=8)
        tk.Button(btn_frame, text="次を置換", command=self.replace_next, width=10).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="すべて置換", command=self.replace_all, width=10).pack(side=tk.LEFT, padx=4)

    def replace_next(self):
        keyword = self.search_entry.get()
        replacement = self.replace_entry.get()
        if not keyword:
            return
        pos = self.text.search(keyword, tk.INSERT, stopindex=tk.END, nocase=self.ignore_case.get())
        if not pos:
            pos = self.text.search(keyword, "1.0", stopindex=tk.END, nocase=self.ignore_case.get())
        if pos:
            end = f"{pos}+{len(keyword)}c"
            self.text.delete(pos, end)
            self.text.insert(pos, replacement)
            self.text.mark_set(tk.INSERT, f"{pos}+{len(replacement)}c")
            self.text.see(pos)
        else:
            messagebox.showinfo("置換", f"「{keyword}」は見つかりませんでした", parent=self)

    def replace_all(self):
        keyword = self.search_entry.get()
        replacement = self.replace_entry.get()
        if not keyword:
            return
        count = 0
        start = "1.0"
        while True:
            pos = self.text.search(keyword, start, stopindex=tk.END, nocase=self.ignore_case.get())
            if not pos:
                break
            end = f"{pos}+{len(keyword)}c"
            self.text.delete(pos, end)
            self.text.insert(pos, replacement)
            start = f"{pos}+{len(replacement)}c"
            count += 1
        messagebox.showinfo("置換完了", f"{count} 件置換しました", parent=self)


if __name__ == "__main__":
    root = tk.Tk()
    Notepad(root)
    root.mainloop()
