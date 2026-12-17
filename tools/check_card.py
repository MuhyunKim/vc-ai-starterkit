#!/usr/bin/env python3
"""작업카드 점검(결정형): 요건(정본) 번호가 모두 단계에 들어갔는지 본다.
사용: python3 tools/check_card.py <업무 폴더 또는 00-작업카드.md>
종료코드 0 = 통과 · 1 = 빠진 요건 있음 · 2 = 카드·요건 절 없음"""
import os, re, sys

def table(text, head):
    """'## head' 절의 표에서 행(칸 목록)만 꺼낸다."""
    m = re.search(r'^## ' + re.escape(head) + r'.*?$(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not m: return None
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in m.group(1).splitlines() if l.strip().startswith('|')]
    return [r for r in rows[2:] if any(r)]  # 머리줄 · 구분줄 제외

p = sys.argv[1] if len(sys.argv) > 1 else '.'
if os.path.isdir(p): p = os.path.join(p, '00-작업카드.md')
if not os.path.exists(p): print('작업카드 없음:', p); sys.exit(2)
t = open(p, encoding='utf-8').read()
req = table(t, '요건')
if req is None: print('«## 요건(정본)» 절 없음 →', p); sys.exit(2)
reqs = [r[0] for r in req if r and r[0] and r[1]]
no_crit = [r[0] for r in req if r and r[0] and r[1] and (len(r) < 3 or not r[2])]
used = set()
for r in table(t, '단계') or []:
    if len(r) > 2: used |= set(re.findall(r'\d+', r[2]))
miss = [n for n in reqs if n not in used]
print(f'요건 {len(reqs)}개 · 단계에 들어간 요건 {len(reqs) - len(miss)}개')
if no_crit: print('기준 빈 요건:', ', '.join(no_crit))
if miss: print('단계에 없는 요건:', ', '.join(miss)); sys.exit(1)
print('통과')
