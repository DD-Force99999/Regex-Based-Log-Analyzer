import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional, Dict, Any
from .core import LogAnalyzer, LogAnalyzerError

class LogAnalyzerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Regex-Based Log Analyzer")
        self.geometry("950x600")

        self.analyzer = LogAnalyzer()
        self.current_filepath: Optional[str] = None

        self._create_widgets()
        self._layout_widgets()

    def _create_widgets(self):
        self.top_frame = ttk.Frame(self)
        self.file_label = ttk.Label(self.top_frame, text="No file selected")
        self.select_button = ttk.Button(self.top_frame, text="Choose File", command=self.choose_file)
        self.regex_entry = ttk.Entry(self.top_frame, width=80)
        self.regex_entry.insert(0, r'(?P<level>ERROR|WARN|INFO).*')
        self.analyze_button = ttk.Button(self.top_frame, text="Analyze", command=self.run_analysis)

        self.summary_box = tk.Text(self, width=40, height=10, state="disabled", font=("Consolas", 11))
        self.tree = ttk.Treeview(self, columns=("raw", "groups"), show="headings")
        self.tree.heading("raw", text="Raw line")
        self.tree.heading("groups", text="Extracted groups")
        self.tree.column("raw", width=500)
        self.tree.column("groups", width=400)
        self.scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scroll.set)

        self.export_button = ttk.Button(self, text="Export CSV", command=self.export_csv)

    def _layout_widgets(self):
        self.top_frame.pack(fill="x", padx=10, pady=5)
        self.select_button.grid(row=0, column=0, padx=5)
        self.file_label.grid(row=0, column=1, sticky="w")
        self.regex_entry.grid(row=1, column=0, columnspan=2, pady=5)
        self.analyze_button.grid(row=0, column=2, rowspan=2, padx=5)

        self.summary_box.pack(fill="x", padx=10, pady=5)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=5)
        self.scroll.pack(side="left", fill="y")
        self.export_button.pack(pady=5)

    def choose_file(self):
        fp = filedialog.askopenfilename(filetypes=[("Log files", "*.log *.txt"), ("All files", "*.*")])
        if fp:
            self.current_filepath = fp
            self.file_label.configure(text=fp)

    def run_analysis(self):
        if not self.current_filepath:
            messagebox.showwarning("No file", "Please select a log file.")
            return
        regex = self.regex_entry.get().strip()
        try:
            self.analyzer = LogAnalyzer(regex if regex else None)
            self.analyzer.load_file(self.current_filepath)
        except LogAnalyzerError as e:
            messagebox.showerror("Error", str(e))
            return

        summary = self.analyzer.summary()
        self.display_summary(summary)
        self.display_results()

    def display_summary(self, summary: Dict[str, Any]):
        self.summary_box.configure(state="normal")
        self.summary_box.delete("1.0", "end")
        text = [f"Total entries: {summary['total_entries']}"]
        text.append("Counts:")
        for k, v in summary["counts"].items():
            text.append(f"  {k}: {v}")
        text.append("Top endpoints:")
        for ep, c in summary["top_endpoints"]:
            text.append(f"  {ep}: {c}")
        self.summary_box.insert("1.0", "\n".join(text))
        self.summary_box.configure(state="disabled")

    def display_results(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for e in self.analyzer.entries[:200]:
            raw_short = e.raw[:100] + ("..." if len(e.raw) > 100 else "")
            groups_str = ", ".join(f"{k}={v}" for k, v in e.groups.items())
            self.tree.insert("", "end", values=(raw_short, groups_str))

    def export_csv(self):
        if not self.analyzer.entries:
            messagebox.showwarning("Empty", "No data to export.")
            return
        dest = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if dest:
            try:
                self.analyzer.export_csv(dest)
                messagebox.showinfo("Done", f"Exported to {dest}")
            except Exception as e:
                messagebox.showerror("Export error", str(e))
