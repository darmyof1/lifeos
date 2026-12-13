#!/usr/bin/env python3
"""livefilter.py : stdin to stdout. A REPLY line that does not mention a test- item has every digit run masked (live replies may hold real totals)."""
import re,sys
for l in sys.stdin:
    if l.startswith("REPLY:") and "test-" not in l: l=re.sub(r"\d+","N",l)
    sys.stdout.write(l)
