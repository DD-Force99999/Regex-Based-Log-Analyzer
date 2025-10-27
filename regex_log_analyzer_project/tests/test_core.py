import re
from analyzer.core import LogAnalyzer

def test_basic_regex_parsing(tmp_path):
    log_text = """ERROR Something failed at /api/data
INFO System started
WARN Low disk space at /home\""""
    fpath = tmp_path / "test.log"
    fpath.write_text(log_text)

    pattern = r'(?P<level>ERROR|WARN|INFO).*?(?P<endpoint>/\S+)?'
    analyzer = LogAnalyzer(pattern)
    analyzer.load_file(str(fpath))
    summary = analyzer.summary()

    assert summary["total_entries"] == 3
    assert summary["counts"]["ERROR"] == 1
    assert any("/api/data" in ep for ep, _ in summary["top_endpoints"])
