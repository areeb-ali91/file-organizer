# ============================================================
# FILE ORGANIZER v1.0
# Automatically sorts files in a folder by type
# Clean dark GUI built with Tkinter
# by Areeb
# ============================================================

import tkinter as tk
from tkinter import filedialog, font as tkfont
import os
import shutil
import threading

# ============================================================
# FILE TYPE CATEGORIES
# ============================================================
CATEGORIES = {
    "Images":     [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".ico", ".tiff"],
    "Documents":  [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv", ".odt"],
    "Videos":     [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm", ".m4v"],
    "Audio":      [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma"],
    "Archives":   [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "Code":       [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".ts", ".json", ".xml"],
    "Others":     []
}

THEME = {
    "bg":      "#0f1923",
    "bg2":     "#1a2634",
    "bg3":     "#243447",
    "accent":  "#2196f3",
    "accent2": "#1565c0",
    "text":    "#e8f0fe",
    "text2":   "#90a4ae",
    "green":   "#00e676",
    "red":     "#ff5252",
    "border":  "#2196f3",
}

# ============================================================
# ORGANIZER LOGIC
# ============================================================
def get_category(ext):
    ext = ext.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"

def organize_folder(folder_path, log_callback, done_callback):
    moved = 0
    skipped = 0
    errors = 0

    try:
        entries = [e for e in os.listdir(folder_path)
                   if os.path.isfile(os.path.join(folder_path, e))]
    except Exception as e:
        log_callback(f"ERROR: Could not read folder — {e}", "red")
        done_callback(0, 0, 1)
        return

    if not entries:
        log_callback("No files found in selected folder.", "text2")
        done_callback(0, 0, 0)
        return

    log_callback(f"Found {len(entries)} file(s). Starting...\n", "accent")

    for filename in entries:
        filepath = os.path.join(folder_path, filename)
        _, ext = os.path.splitext(filename)

        if not ext:
            category = "Others"
        else:
            category = get_category(ext)

        dest_dir = os.path.join(folder_path, category)
        os.makedirs(dest_dir, exist_ok=True)

        dest_path = os.path.join(dest_dir, filename)

        # Handle duplicates
        if os.path.exists(dest_path):
            base, extension = os.path.splitext(filename)
            counter = 1
            while os.path.exists(dest_path):
                dest_path = os.path.join(dest_dir, f"{base}_{counter}{extension}")
                counter += 1

        try:
            shutil.move(filepath, dest_path)
            log_callback(f"  ✓  {filename}  →  {category}/", "green")
            moved += 1
        except Exception as e:
            log_callback(f"  ✕  {filename}  —  {e}", "red")
            errors += 1

    done_callback(moved, skipped, errors)

# ============================================================
# GUI
# ============================================================
class FileOrganizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("File Organizer")
        self.root.geometry("520x620")
        self.root.resizable(False, False)
        self.root.configure(bg=THEME["bg"])

        self.folder_path = tk.StringVar(value="")
        self._build()

    def _build(self):
        T = THEME

        # HEADER
        header = tk.Frame(self.root, bg=T["accent"], pady=14)
        header.pack(fill=tk.X)

        tk.Label(header, text="File Organizer",
                 font=("Segoe UI", 16, "bold"),
                 bg=T["accent"], fg=T["text"]).pack()

        tk.Label(header, text="Sorts your files automatically by type",
                 font=("Segoe UI", 8),
                 bg=T["accent"], fg=T["text2"]).pack()

        # FOLDER PICKER
        pick_frame = tk.Frame(self.root, bg=T["bg"], pady=16)
        pick_frame.pack(fill=tk.X, padx=20)

        tk.Label(pick_frame, text="Select a folder to organize:",
                 font=("Segoe UI", 9, "bold"),
                 bg=T["bg"], fg=T["text"]).pack(anchor="w", pady=(0, 6))

        row = tk.Frame(pick_frame, bg=T["bg"])
        row.pack(fill=tk.X)

        self.path_entry = tk.Entry(
            row, textvariable=self.folder_path,
            font=("Segoe UI", 9),
            bg=T["bg2"], fg=T["text"],
            insertbackground=T["text"],
            relief="flat", bd=6)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(row, text="Browse",
                  font=("Segoe UI", 9),
                  bg=T["bg3"], fg=T["text"],
                  relief="flat", bd=0,
                  padx=12, pady=6,
                  cursor="hand2",
                  activebackground=T["accent"],
                  activeforeground=T["text"],
                  command=self._browse).pack(side=tk.LEFT, padx=(6, 0))

        # CATEGORIES INFO
        info_frame = tk.Frame(self.root, bg=T["bg2"],
                              highlightbackground=T["bg3"],
                              highlightthickness=1)
        info_frame.pack(fill=tk.X, padx=20, pady=(0, 12))

        tk.Label(info_frame, text="Organizes into folders:",
                 font=("Segoe UI", 8, "bold"),
                 bg=T["bg2"], fg=T["text2"],
                 pady=8, padx=12).pack(anchor="w")

        cats_row = tk.Frame(info_frame, bg=T["bg2"])
        cats_row.pack(fill=tk.X, padx=12, pady=(0, 10))

        cat_colors = {
            "Images": "#e91e63",
            "Documents": "#2196f3",
            "Videos": "#9c27b0",
            "Audio": "#ff9800",
            "Archives": "#795548",
            "Code": "#00bcd4",
            "Others": "#607d8b",
        }

        for i, (cat, color) in enumerate(cat_colors.items()):
            pill = tk.Label(cats_row, text=f" {cat} ",
                            font=("Segoe UI", 7, "bold"),
                            bg=color, fg="#ffffff",
                            padx=6, pady=3)
            pill.grid(row=i // 4, column=i % 4, padx=3, pady=2, sticky="w")

        # ORGANIZE BUTTON
        self.org_btn = tk.Button(
            self.root, text="⚡  Organize Now",
            font=("Segoe UI", 11, "bold"),
            bg=T["accent"], fg=T["text"],
            relief="flat", bd=0,
            pady=12,
            cursor="hand2",
            activebackground=T["accent2"],
            activeforeground=T["text"],
            command=self._start_organize)
        self.org_btn.pack(fill=tk.X, padx=20, pady=(4, 12))

        # DIVIDER
        tk.Frame(self.root, bg=T["bg3"], height=1).pack(
            fill=tk.X, padx=20, pady=(0, 8))

        # LOG LABEL
        tk.Label(self.root, text="Activity Log",
                 font=("Segoe UI", 9, "bold"),
                 bg=T["bg"], fg=T["text"]).pack(anchor="w", padx=20)

        # LOG BOX
        log_outer = tk.Frame(self.root, bg=T["border"],
                              highlightthickness=1,
                              highlightbackground=T["border"])
        log_outer.pack(fill=tk.BOTH, expand=True, padx=20, pady=(6, 0))

        self.log_text = tk.Text(
            log_outer,
            font=("Consolas", 9),
            bg=T["bg2"], fg=T["text"],
            relief="flat", bd=8,
            wrap=tk.WORD,
            state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        self.log_text.tag_config("green",   foreground=T["green"])
        self.log_text.tag_config("red",     foreground=T["red"])
        self.log_text.tag_config("accent",  foreground=T["accent"])
        self.log_text.tag_config("text2",   foreground=T["text2"])
        self.log_text.tag_config("bold",    font=("Consolas", 9, "bold"))

        # STATUS BAR
        self.status_var = tk.StringVar(value="Ready — pick a folder to get started.")
        tk.Label(self.root, textvariable=self.status_var,
                 font=("Segoe UI", 8),
                 bg=T["bg"], fg=T["text2"],
                 anchor="w", pady=6).pack(fill=tk.X, padx=20)

    # ── ACTIONS ─────────────────────────────────────────────
    def _browse(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path.set(folder)
            self.status_var.set("Folder selected. Click Organize Now!")

    def _log(self, msg, tag="text"):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, msg + "\n", tag)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _clear_log(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _start_organize(self):
        folder = self.folder_path.get().strip()
        if not folder:
            self.status_var.set("⚠  Please select a folder first.")
            return
        if not os.path.isdir(folder):
            self.status_var.set("⚠  Selected path is not a valid folder.")
            return

        self.org_btn.config(state=tk.DISABLED, text="Organizing...")
        self._clear_log()
        self._log("=" * 50, "text2")
        self._log(f" Organizing: {folder}", "accent")
        self._log("=" * 50 + "\n", "text2")
        self.status_var.set("Organizing...")

        thread = threading.Thread(
            target=organize_folder,
            args=(folder, self._log_thread_safe, self._on_done),
            daemon=True)
        thread.start()

    def _log_thread_safe(self, msg, tag="text"):
        self.root.after(0, self._log, msg, tag)

    def _on_done(self, moved, skipped, errors):
        def finish():
            self._log(f"\n{'=' * 50}", "text2")
            self._log(f"  Done!  {moved} moved  |  {errors} error(s)", "bold")
            self._log(f"{'=' * 50}", "text2")
            self.status_var.set(f"Done! {moved} file(s) organized.")
            self.org_btn.config(state=tk.NORMAL, text="⚡  Organize Now")
        self.root.after(0, finish)

# ── RUN ─────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerApp(root)
    root.mainloop()
