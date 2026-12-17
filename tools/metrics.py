#!/usr/bin/env python3
"""자동개선 전후 비교 지표 4개 (docs/auto-improve.md §3).
사용: python3 tools/metrics.py [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--json]   기본 = 오늘까지 7일
1 작업 1건당 토큰  2 작업 1건당 사람 개입 수(신설 D·E·Y)  3 재작업 수(재지시 줄)  4 작업 1건당 걸린 시간(일)
완료 = 원장의 «완료» 줄. 걸린 시간 = 완료 줄 내용에 든 업무 폴더 이름 YYMMDD- 부터 완료일까지."""
import datetime as dt, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ledger import rows, ROOT
a = sys.argv[1:]
to = dt.date.fromisoformat(a[a.index('--to') + 1]) if '--to' in a else dt.date.today()
fr = dt.date.fromisoformat(a[a.index('--from') + 1]) if '--from' in a else to - dt.timedelta(days=6)
inw = lambda at: fr <= dt.date.fromisoformat(at[:10]) <= to
R = [r for r in rows() if inw(r[0])]
done = [r for r in R if r[1].startswith('완료')]
n = len(done)
inter = sum(1 for r in R if re.match(r'신설\s*[DEY]\d', r[1]))
rework = sum(1 for r in R if r[1].startswith('재지시'))
days = []
for r in done:
    m = re.search(r'(?<!\d)(\d{6})-', r[2])
    if m:
        try:
            st = dt.datetime.strptime(m.group(1), '%y%m%d').date()
            days.append((dt.date.fromisoformat(r[0][:10]) - st).days)
        except ValueError:
            pass
# 토큰: Claude Code 세션 기록(~/.claude/projects/<폴더 경로를 - 로 바꾼 이름>/*.jsonl)
tok = None
pdir = os.path.join(os.path.expanduser('~/.claude/projects'), re.sub(r'[^A-Za-z0-9]', '-', ROOT))
if os.path.isdir(pdir):
    tok = 0
    for f in glob.glob(os.path.join(pdir, '*.jsonl')):
        for line in open(f, encoding='utf-8', errors='ignore'):
            try:
                e = json.loads(line)
                ts, u = e.get('timestamp', ''), (e.get('message') or {}).get('usage')
                if u and ts and inw(ts):
                    tok += sum(u.get(k, 0) or 0 for k in ('input_tokens', 'output_tokens', 'cache_creation_input_tokens'))
            except Exception:
                pass
out = {'기간': f'{fr}~{to}', '완료 작업': n,
       '1 작업당 토큰': round(tok / n) if tok is not None and n else ('모름' if tok is None else None),
       '2 작업당 사람 개입': round(inter / n, 2) if n else None,
       '3 재작업 수': rework,
       '4 작업당 걸린 시간(일)': round(sum(days) / len(days), 1) if days else None,
       '판정': '판정 보류(완료 5건 미만)' if n < 5 else '비교 가능'}
if '--json' in a:
    print(json.dumps(out, ensure_ascii=False))
else:
    print('| 지표 | 값 |\n|---|---|')
    for k, v in out.items():
        print(f'| {k} | {"—" if v is None else v} |')
