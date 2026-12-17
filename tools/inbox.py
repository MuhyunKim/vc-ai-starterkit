#!/usr/bin/env python3
"""열린 번호를 표 하나로. 사용: python3 tools/inbox.py   (--all = 닫힌 것까지)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ledger import numbers
ALL = '--all' in sys.argv
NAME = {'D': '🔴 정할 것(D)', 'E': '🟠 내가 할 일(E)', 'Y': '🟢 답할 것(Y)'}
nums = numbers()
shown = 0
for k in 'DEY':
    items = sorted(((n, v) for n, v in nums.items() if n[0] == k and (ALL or v['open'])), key=lambda x: int(x[0][1:]))
    if not items:
        continue
    print(f'\n### {NAME[k]} {len(items)}건\n\n| 번호 | 내용 | 올린 곳 | 올린 시각 | 상태 |\n|---|---|---|---|---|')
    for n, v in items:
        esc = lambda x: str(x).replace('|', '\\|')
        print(f"| {n} | {esc(v['text'])} | {esc(v['who'])} | {v['at']} | {'열림' if v['open'] else '닫힘'} |")
        shown += 1
if not shown:
    print('열린 번호 없음')
