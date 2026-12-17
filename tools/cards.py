#!/usr/bin/env python3
"""작업카드 목록. 업무 폴더의 00-작업카드.md 에서 상태·기한 칸만 읽는다.
사용: python3 tools/cards.py (완료 아닌 것 · 기한 순) · --all 전부"""
import os, re, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTECT = set()
pf = os.path.join(ROOT, '.claude', 'protect.txt')
if os.path.exists(pf):
    PROTECT = {unicodedata.normalize('NFC', l.strip()).rstrip('/') for l in open(pf, encoding='utf-8') if l.strip() and not l.startswith('#')}
nfc = lambda s: unicodedata.normalize('NFC', s)

def cards():
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith('.') and nfc(x) not in PROTECT and x not in ('node_modules', 'tools', 'templates')]
        if '00-작업카드.md' in map(nfc, files):
            yield os.path.join(d, '00-작업카드.md')

def parse(p):
    out = {}
    for line in open(p, encoding='utf-8'):
        m = re.match(r'\s*[-*]\s*([^:：]+?)\s*[:：]\s*(.*)', nfc(line))
        if m and m.group(1) in ('상태', '기한', '읽는 사람'):
            out[m.group(1)] = m.group(2).strip()
    return out

rows = [(os.path.relpath(os.path.dirname(p), ROOT), parse(p)) for p in cards()]
if '--all' not in sys.argv:
    rows = [r for r in rows if r[1].get('상태', '') != '완료']
rows.sort(key=lambda r: r[1].get('기한') or '9999')
print('| 업무 건 | 상태 | 기한 | 읽는 사람 |\n|---|---|---|---|')
for path, f in rows:
    print(f"| {path} | {f.get('상태', '?')} | {f.get('기한', '')} | {f.get('읽는 사람', '')} |")
if not rows:
    print('| (없음) | | | |')
