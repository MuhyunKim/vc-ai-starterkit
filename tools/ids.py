#!/usr/bin/env python3
"""다음 번호. 사용: python3 tools/ids.py D   (D 결정 · E 내가 할 일 · Y 답할 것). 번호는 다시 쓰지 않는다."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ledger import numbers
k = (sys.argv[1] if len(sys.argv) > 1 else 'D').upper()
if k not in 'DEY' or len(k) != 1:
    sys.exit('사용: python3 tools/ids.py D|E|Y')
used = [int(n[1:]) for n in numbers() if n[0] == k]
print(f'{k}{max(used, default=0) + 1}')
