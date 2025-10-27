import re
import csv
from pathlib import Path
from dataclasses import dataclass
from collections import Counter
from typing import List, Dict, Any, Optional

class LogAnalyzerError(Exception):
    """Base exception for the log analyzer.\""""

@dataclass
class LogEntry:
    raw: str
    groups: Dict[str, Any]

    def get(self, key: str, default=None):
        return self.groups.get(key, default)

class LogAnalyzer:
    """Core log parsing and summarization logic.\
        """

    def __init__(self, pattern: Optional[str] = None):
        self.pattern_text = pattern or ""
        self.pattern = None
        self.entries: List[LogEntry] = []
        if pattern:
            self.compile_pattern(pattern)

    def compile_pattern(self, pattern: str):
        try:
            self.pattern = re.compile(pattern)
            self.pattern_text = pattern
        except re.error as e:
            raise LogAnalyzerError(f"Invalid regex: {e}")

    def load_file(self, filepath: str, encoding: str = "utf-8"):
        p = Path(filepath)
        if not p.exists():
            raise LogAnalyzerError("File does not exist.")
        self.entries = []
        with p.open("r", encoding=encoding, errors="replace") as fh:
            for line in fh:
                self._process_line(line.rstrip("\n"))

    def _process_line(self, line: str):
        if self.pattern:
            m = self.pattern.search(line)
            if m:
                groups = m.groupdict() or {f"g{i}": v for i, v in enumerate(m.groups(), start=1)}
                groups["_match_text"] = m.group(0)
                self.entries.append(LogEntry(raw=line, groups=groups))
                return
        groups = {}
        if re.search(r"\bERROR\b", line, re.IGNORECASE):
            groups["level"] = "ERROR"
        elif re.search(r"\bWARN(?:ING)?\b", line, re.IGNORECASE):
            groups["level"] = "WARN"
        m = re.search(r'\"(GET|POST|PUT|DELETE)\s+([^"\s]+)', line)
        if m:
            groups["method"], groups["endpoint"] = m.groups()
        if groups:
            self.entries.append(LogEntry(raw=line, groups=groups))

    def summary(self, top_n_endpoints=10) -> Dict[str, Any]:
        counts = Counter()
        endpoints = Counter()
        for e in self.entries:
            lvl = e.get("level")
            if lvl:
                counts[lvl.upper()] += 1
            ep = e.get("endpoint")
            if ep:
                endpoints[ep] += 1
        return {
            "total_entries": len(self.entries),
            "counts": counts,
            "top_endpoints": endpoints.most_common(top_n_endpoints)
        }

    def export_csv(self, outpath: str):
        if not self.entries:
            raise LogAnalyzerError("No parsed entries to export.")
        keys = set()
        for e in self.entries:
            keys.update(e.groups.keys())
        with open(outpath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=sorted(keys))
            writer.writeheader()
            for e in self.entries:
                writer.writerow(e.groups)
