import tkinter as tk
from tkinter import filedialog, messagebox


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
        menubar.add_cascade(label="編集", menu=edit_menu)

        self.root.config(menu=menubar)

        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-a>", lambda e: self.select_all())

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

    def select_all(self):
        self.text.tag_add(tk.SEL, "1.0", tk.END)
        self.text.mark_set(tk.INSERT, "1.0")
        self.text.see(tk.INSERT)

    def _confirm_discard(self):
        content = self.text.get("1.0", tk.END).strip()
        if content:
            return messagebox.askyesno("確認", "保存されていない変更があります。破棄しますか？")
        return True


if __name__ == "__main__":
    root = tk.Tk()
    Notepad(root)
    root.mainloop()
