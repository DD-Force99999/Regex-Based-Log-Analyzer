Regex-Based Log Analyzer (Group 11)
===================================

Overview
--------
This project analyzes log files using regular expressions and displays
summaries such as error counts and top endpoints. Built with Tkinter.

Structure
---------
- main.py ................ entry point
- analyzer/core.py ....... core logic (regex parsing)
- analyzer/gui.py ........ Tkinter GUI
- tests/test_core.py ..... unit tests
- sample_logs/example.log  sample log file


Usage
-----
1. Run the application:
   python main.py
2. Click "Choose File" to select a log file.
3. Enter a regex (optional). Example:
   (?P<level>ERROR|WARN|INFO).*"(?P<method>GET|POST)\s(?P<endpoint>/\S*)"
4. Click "Analyze" to parse and display summary results.
5. Use "Export CSV" to save the parsed data.

