from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .app import SpikeGitHelperApp


class SpikeGitHelperWindow(tk.Tk):
    def __init__(self, repo_root: Path) -> None:
        super().__init__()
        self.title("Spike Git Helper")
        self.geometry("980x700")

        self.app = SpikeGitHelperApp(repo_root)

        self.repo_var = tk.StringVar(value=str(self.app.repo_root))
        self.export_var = tk.StringVar(value=str(self.app.export_dir()))
        self.branch_var = tk.StringVar(value=self.app.config.branch)
        self.commit_var = tk.StringVar()
        self.program_var = tk.StringVar(value=[])

        self._build_widgets()
        self.refresh_programs()
        self.refresh_status()

    def _build_widgets(self) -> None:
        root = ttk.Frame(self, padding=12)
        root.pack(fill=tk.BOTH, expand=True)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(3, weight=1)
        root.rowconfigure(4, weight=2)

        intro = (
            "Manage Spike `.llsp3` files as tracked Python source. "
            "Use Import to extract code, Export to rebuild `.llsp3`, and Git actions to work as usual. "
            "The log shows the Git command being run so first-time users can learn the workflow."
        )
        ttk.Label(root, text=intro, wraplength=900, justify=tk.LEFT).grid(row=0, column=0, sticky="ew", pady=(0, 12))

        settings = ttk.LabelFrame(root, text="Workspace", padding=10)
        settings.grid(row=1, column=0, sticky="ew")
        settings.columnconfigure(1, weight=1)

        ttk.Label(settings, text="Repo root").grid(row=0, column=0, sticky="w")
        ttk.Entry(settings, textvariable=self.repo_var).grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Button(settings, text="Open", command=self.choose_repo_root).grid(row=0, column=2, sticky="ew")

        ttk.Label(settings, text="Export dir").grid(row=1, column=0, sticky="w")
        ttk.Entry(settings, textvariable=self.export_var).grid(row=1, column=1, sticky="ew", padx=6)
        ttk.Button(settings, text="Browse", command=self.choose_export_dir).grid(row=1, column=2, sticky="ew")

        ttk.Label(settings, text="Branch").grid(row=2, column=0, sticky="w")
        ttk.Entry(settings, textvariable=self.branch_var).grid(row=2, column=1, sticky="ew", padx=6)
        ttk.Button(settings, text="Save", command=self.save_settings).grid(row=2, column=2, sticky="ew")

        actions = ttk.Frame(root, padding=(0, 12, 0, 12))
        actions.grid(row=2, column=0, sticky="ew")
        for index in range(4):
            actions.columnconfigure(index, weight=1)
        ttk.Button(actions, text="Import File", command=self.import_file).grid(row=0, column=0, sticky="ew", padx=4)
        ttk.Button(actions, text="Import Folder", command=self.import_folder).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(actions, text="Export Selected", command=self.export_selected).grid(row=0, column=2, sticky="ew", padx=4)
        ttk.Button(actions, text="Export All", command=self.export_all).grid(row=0, column=3, sticky="ew", padx=4)

        content = ttk.Panedwindow(root, orient=tk.HORIZONTAL)
        content.grid(row=3, column=0, sticky="nsew")

        program_frame = ttk.LabelFrame(content, text="Programs", padding=10)
        content.add(program_frame, weight=1)
        program_frame.columnconfigure(0, weight=1)
        program_frame.rowconfigure(0, weight=1)
        self.program_list = tk.Listbox(program_frame, exportselection=False)
        self.program_list.grid(row=0, column=0, sticky="nsew")
        ttk.Button(program_frame, text="Refresh", command=self.refresh_programs).grid(row=1, column=0, sticky="ew", pady=(8, 0))

        git_frame = ttk.LabelFrame(content, text="Git", padding=10)
        content.add(git_frame, weight=2)
        git_frame.columnconfigure(0, weight=1)

        git_buttons = ttk.Frame(git_frame)
        git_buttons.grid(row=0, column=0, sticky="ew")
        for index in range(4):
            git_buttons.columnconfigure(index, weight=1)
        ttk.Button(git_buttons, text="Status", command=self.refresh_status).grid(row=0, column=0, sticky="ew", padx=4)
        ttk.Button(git_buttons, text="Pull + Repack", command=self.pull_and_export).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(git_buttons, text="Push", command=self.push).grid(row=0, column=2, sticky="ew", padx=4)
        ttk.Button(git_buttons, text="Install Hooks", command=self.install_hooks).grid(row=0, column=3, sticky="ew", padx=4)

        commit_row = ttk.Frame(git_frame)
        commit_row.grid(row=1, column=0, sticky="ew", pady=(10, 10))
        commit_row.columnconfigure(0, weight=1)
        ttk.Entry(commit_row, textvariable=self.commit_var).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Button(commit_row, text="Commit", command=self.commit).grid(row=0, column=1, sticky="ew")

        self.status_box = tk.Text(git_frame, height=12, wrap="word")
        self.status_box.grid(row=2, column=0, sticky="nsew")
        git_frame.rowconfigure(2, weight=1)

        log_frame = ttk.LabelFrame(root, text="Activity Log", padding=10)
        log_frame.grid(row=4, column=0, sticky="nsew", pady=(12, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        self.log_box = tk.Text(log_frame, wrap="word")
        self.log_box.grid(row=0, column=0, sticky="nsew")

    def choose_repo_root(self) -> None:
        selected = filedialog.askdirectory(initialdir=self.repo_var.get() or str(Path.cwd()))
        if not selected:
            return
        self.app = SpikeGitHelperApp(Path(selected))
        self.repo_var.set(str(self.app.repo_root))
        self.export_var.set(str(self.app.export_dir()))
        self.branch_var.set(self.app.config.branch)
        self.log(f"Opened repo root: {selected}")
        self.refresh_programs()
        self.refresh_status()

    def choose_export_dir(self) -> None:
        selected = filedialog.askdirectory(initialdir=self.export_var.get() or self.repo_var.get())
        if not selected:
            return
        self.export_var.set(selected)
        self.save_settings()

    def save_settings(self) -> None:
        self.app.set_export_dir(Path(self.export_var.get()))
        self.app.set_branch(self.branch_var.get().strip() or "main")
        self.log("Saved local settings.")

    def refresh_programs(self) -> None:
        self.program_list.delete(0, tk.END)
        for path in self.app.list_programs():
            self.program_list.insert(tk.END, path.stem)

    def refresh_status(self) -> None:
        result = self.app.git_status()
        self.status_box.delete("1.0", tk.END)
        self.status_box.insert(tk.END, f"$ {result.command}\n")
        if result.stdout:
            self.status_box.insert(tk.END, result.stdout)
        if result.stderr:
            self.status_box.insert(tk.END, result.stderr)

    def import_file(self) -> None:
        filename = filedialog.askopenfilename(
            title="Choose a Spike project",
            filetypes=[("Spike projects", "*.llsp3")],
        )
        if not filename:
            return
        results = self.app.import_source(Path(filename))
        for result in results:
            self.log(f"Imported {result.source_path.name} into {result.code_path}")
        self.refresh_programs()

    def import_folder(self) -> None:
        folder = filedialog.askdirectory(title="Choose a folder with llsp3 files")
        if not folder:
            return
        results = self.app.import_source(Path(folder))
        for result in results:
            self.log(f"Imported {result.source_path.name} into {result.code_path}")
        self.refresh_programs()

    def export_selected(self) -> None:
        selection = self.program_list.curselection()
        if not selection:
            messagebox.showinfo("Select a program", "Choose a program to export first.")
            return
        program_name = self.program_list.get(selection[0])
        result = self.app.export_project(program_name, Path(self.export_var.get()))
        source = "cache" if result.used_cache else "default metadata"
        self.log(f"Exported {result.project_name} to {result.archive_path} using {source}.")

    def export_all(self) -> None:
        results = self.app.export_all(Path(self.export_var.get()))
        for result in results:
            source = "cache" if result.used_cache else "default metadata"
            self.log(f"Exported {result.project_name} to {result.archive_path} using {source}.")

    def pull_and_export(self) -> None:
        pull_result, exports = self.app.git_pull_and_export(Path(self.export_var.get()))
        self.log_command(pull_result)
        if not pull_result.ok:
            self.refresh_status()
            return
        for export in exports or []:
            source = "cache" if export.used_cache else "default metadata"
            self.log(f"Exported {export.project_name} to {export.archive_path} using {source}.")
        self.refresh_status()

    def push(self) -> None:
        result = self.app.git_push()
        self.log_command(result)
        self.refresh_status()

    def install_hooks(self) -> None:
        result = self.app.install_hooks()
        self.log_command(result)

    def commit(self) -> None:
        message = self.commit_var.get().strip()
        if not message:
            messagebox.showinfo("Commit message required", "Enter a commit message first.")
            return
        result = self.app.git_commit(message)
        self.log_command(result)
        self.commit_var.set("")
        self.refresh_status()

    def log_command(self, result) -> None:
        self.log(f"$ {result.command}")
        if result.stdout:
            self.log(result.stdout.rstrip())
        if result.stderr:
            self.log(result.stderr.rstrip())

    def log(self, message: str) -> None:
        self.log_box.insert(tk.END, f"{message}\n")
        self.log_box.see(tk.END)


def launch_gui(repo_root: Path) -> None:
    window = SpikeGitHelperWindow(repo_root)
    window.mainloop()
