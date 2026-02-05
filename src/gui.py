import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from deduplicator import find_duplicate_files, remove_duplicate_files
from logging_utils import configure_logging
from organizer import organize_files


class FileToolsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("File Organizer and Deduplicator")
        self.geometry("760x520")
        self.minsize(720, 480)

        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
        log_path = configure_logging(os.path.join(project_root, "logs"))
        self._log_path = log_path

        self._dedupe_results = {}
        self._build_ui()

    def _build_ui(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        organizer_frame = ttk.Frame(notebook)
        dedupe_frame = ttk.Frame(notebook)

        notebook.add(organizer_frame, text="Organizer")
        notebook.add(dedupe_frame, text="Deduplicator")

        self._build_organizer_tab(organizer_frame)
        self._build_deduplicator_tab(dedupe_frame)

    def _build_organizer_tab(self, parent):
        ttk.Label(parent, text="Directory to organize:").pack(anchor="w", pady=(10, 2), padx=10)

        path_frame = ttk.Frame(parent)
        path_frame.pack(fill=tk.X, padx=10)

        self.organize_path_var = tk.StringVar()
        ttk.Entry(path_frame, textvariable=self.organize_path_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(path_frame, text="Browse", command=self._browse_organize_dir).pack(side=tk.LEFT, padx=5)

        ttk.Button(parent, text="Organize Files", command=self._run_organizer).pack(pady=10, padx=10, anchor="w")

        ttk.Label(parent, text="Organizer output:").pack(anchor="w", padx=10)
        self.organizer_output = ScrolledText(parent, height=12, wrap=tk.WORD, state=tk.DISABLED)
        self.organizer_output.pack(fill=tk.BOTH, expand=True, padx=10, pady=(2, 10))

        ttk.Label(parent, text=f"Logs: {self._log_path}").pack(anchor="w", padx=10, pady=(0, 10))

    def _build_deduplicator_tab(self, parent):
        ttk.Label(parent, text="Directory to scan:").pack(anchor="w", pady=(10, 2), padx=10)

        path_frame = ttk.Frame(parent)
        path_frame.pack(fill=tk.X, padx=10)

        self.dedupe_path_var = tk.StringVar()
        ttk.Entry(path_frame, textvariable=self.dedupe_path_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(path_frame, text="Browse", command=self._browse_dedupe_dir).pack(side=tk.LEFT, padx=5)

        options_frame = ttk.Frame(parent)
        options_frame.pack(fill=tk.X, padx=10, pady=(8, 0))

        self.auto_delete_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            options_frame,
            text="Delete duplicates after scan (keeps first copy, asks confirmation)",
            variable=self.auto_delete_var,
        ).pack(side=tk.LEFT)

        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, padx=10, pady=8)

        ttk.Button(button_frame, text="Find Duplicates", command=self._run_deduplicator).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="Delete Duplicates", command=self._delete_duplicates).pack(side=tk.LEFT, padx=8)

        ttk.Label(parent, text="Duplicate scan results:").pack(anchor="w", padx=10)
        self.dedupe_output = ScrolledText(parent, height=12, wrap=tk.WORD, state=tk.DISABLED)
        self.dedupe_output.pack(fill=tk.BOTH, expand=True, padx=10, pady=(2, 10))

        ttk.Label(parent, text=f"Logs: {self._log_path}").pack(anchor="w", padx=10, pady=(0, 10))

    def _browse_organize_dir(self):
        directory = filedialog.askdirectory()
        if directory:
            self.organize_path_var.set(directory)

    def _browse_dedupe_dir(self):
        directory = filedialog.askdirectory()
        if directory:
            self.dedupe_path_var.set(directory)

    def _append_output(self, widget, message):
        widget.configure(state=tk.NORMAL)
        widget.insert(tk.END, message + "\n")
        widget.see(tk.END)
        widget.configure(state=tk.DISABLED)

    def _run_organizer(self):
        directory = self.organize_path_var.get().strip()
        self._append_output(self.organizer_output, f"Organizing: {directory}")
        try:
            organize_files(directory)
            self._append_output(self.organizer_output, "Done.")
        except Exception as exc:
            messagebox.showerror("Organizer Error", str(exc))
            self._append_output(self.organizer_output, f"Error: {exc}")

    def _run_deduplicator(self):
        directory = self.dedupe_path_var.get().strip()
        self._append_output(self.dedupe_output, f"Scanning: {directory}")
        try:
            duplicates = find_duplicate_files(directory)
            self._dedupe_results = duplicates

            duplicate_groups = [paths for paths in duplicates.values() if len(paths) > 1]
            if not duplicate_groups:
                self._append_output(self.dedupe_output, "No duplicates found.")
            else:
                for group in duplicate_groups:
                    self._append_output(self.dedupe_output, "Duplicates:")
                    for path in group:
                        self._append_output(self.dedupe_output, f"  {path}")
                    self._append_output(self.dedupe_output, "")

            if self.auto_delete_var.get() and duplicate_groups:
                self._delete_duplicates(confirm=True)
        except Exception as exc:
            messagebox.showerror("Deduplicator Error", str(exc))
            self._append_output(self.dedupe_output, f"Error: {exc}")

    def _delete_duplicates(self, confirm=True):
        if not self._dedupe_results:
            messagebox.showinfo("Deduplicator", "No scan results available.")
            return

        duplicate_groups = [paths for paths in self._dedupe_results.values() if len(paths) > 1]
        if not duplicate_groups:
            messagebox.showinfo("Deduplicator", "No duplicates to delete.")
            return

        if confirm:
            proceed = self._confirm_deletion(duplicate_groups)
            if not proceed:
                return

        deleted = remove_duplicate_files(self._dedupe_results)
        self._append_output(self.dedupe_output, f"Deleted {len(deleted)} files.")

    def _confirm_deletion(self, duplicate_groups):
        dialog = tk.Toplevel(self)
        dialog.title("Confirm Deletion")
        dialog.geometry("640x420")
        dialog.minsize(520, 320)
        dialog.transient(self)
        dialog.grab_set()

        summary_text = self._build_deletion_summary(duplicate_groups)
        full_text = self._build_deletion_full_list(duplicate_groups)

        header = ttk.Label(
            dialog,
            text="This will delete duplicate files and keep the first copy in each group.",
            wraplength=600,
            justify="left",
        )
        header.pack(anchor="w", padx=12, pady=(12, 8))

        show_full_var = tk.BooleanVar(value=False)

        output = ScrolledText(dialog, height=14, wrap=tk.WORD, state=tk.DISABLED)
        output.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 8))

        def set_output(text):
            output.configure(state=tk.NORMAL)
            output.delete("1.0", tk.END)
            output.insert(tk.END, text)
            output.see("1.0")
            output.configure(state=tk.DISABLED)

        def on_toggle():
            set_output(full_text if show_full_var.get() else summary_text)

        toggle = ttk.Checkbutton(
            dialog,
            text="View full list",
            variable=show_full_var,
            command=on_toggle,
        )
        toggle.pack(anchor="w", padx=12, pady=(0, 8))

        set_output(summary_text)

        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=12, pady=(0, 12))

        decision = {"proceed": False}

        def on_confirm():
            decision["proceed"] = True
            dialog.destroy()

        def on_cancel():
            dialog.destroy()

        ttk.Button(button_frame, text="Cancel", command=on_cancel).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(button_frame, text="Delete Duplicates", command=on_confirm).pack(side=tk.RIGHT)

        dialog.wait_window()
        return decision["proceed"]

    def _build_deletion_summary(self, duplicate_groups):
        groups = len(duplicate_groups)
        total_duplicates = sum(len(group) - 1 for group in duplicate_groups)
        lines = [
            f"Duplicate groups: {groups}",
            f"Files to delete: {total_duplicates}",
            "",
            "Summary (first copy kept in each group):",
        ]
        for idx, group in enumerate(duplicate_groups, start=1):
            keep = group[0]
            delete_count = len(group) - 1
            lines.append(f"{idx}. Keep: {keep}")
            lines.append(f"   Delete: {delete_count} file(s)")
        return "\n".join(lines)

    def _build_deletion_full_list(self, duplicate_groups):
        lines = []
        for idx, group in enumerate(duplicate_groups, start=1):
            lines.append(f"Group {idx}:")
            lines.append(f"  Keep: {group[0]}")
            lines.append("  Delete:")
            for path in group[1:]:
                lines.append(f"    {path}")
            lines.append("")
        if not lines:
            return "No duplicates to delete."
        return "\n".join(lines)


if __name__ == "__main__":
    app = FileToolsApp()
    app.mainloop()
