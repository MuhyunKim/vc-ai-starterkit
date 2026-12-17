#!/usr/bin/env python3
"""도구 실행 전 검사(PreToolUse). 막으면 종료코드 2 + 이유를 stderr 로 낸다.
1 보호 폴더(.claude/protect.txt)는 읽기·쓰기·검색 금지
2 .env 류 파일 읽기 금지
3 이미 있는 docx·pptx·xlsx·pdf 덮어쓰기 금지(새 판 _v2 로 만든다)
4 git push · 원격 추가·변경 · gh 게시 · git add -A/. · commit -a 금지(밖으로 나가는 일은 사람이 한다)
🔴 이 훅은 AI 의 «실수»를 막는 장치다. 글자 대조라 작정한 우회는 막지 못한다 — 비밀 값·보호 자료는 이 폴더 밖에 둔다."""
import json, os, re, sys, unicodedata
ROOT = os.environ.get('CLAUDE_PROJECT_DIR') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
nfc = lambda s: unicodedata.normalize('NFC', s or '')
try:
    ev = json.load(sys.stdin)
except Exception:
    sys.exit(0)
tool, ti = ev.get('tool_name', ''), ev.get('tool_input') or {}
pf = os.path.join(ROOT, '.claude', 'protect.txt')
protect = [nfc(l.strip()).rstrip('/') for l in open(pf, encoding='utf-8') if l.strip() and not l.startswith('#')] if os.path.exists(pf) else []

def stop(msg):
    print(f'[guard] {msg}', file=sys.stderr); sys.exit(2)

text = nfc(' '.join(str(ti.get(k, '')) for k in ('file_path', 'path', 'pattern', 'command', 'notebook_path')))
def parts(v):
    """파일 도구 경로를 실제 경로로 풀어 폴더 이름 목록으로 만든다."""
    if not v:
        return set()
    v = os.path.expanduser(v)
    real = os.path.realpath(v if os.path.isabs(v) else os.path.join(ROOT, v))
    return {nfc(x) for x in real.split(os.sep)}
real_parts = set().union(*(parts(str(ti.get(k, ''))) for k in ('file_path', 'path', 'notebook_path')))
for p in protect:
    if p and (p in real_parts or re.search(r'(^|[/\s"\'])' + re.escape(p) + r'($|[/\s"\'*?])', text)):
        stop(f'보호 폴더 «{p}» 는 열 수 없음 · 필요하면 사람이 직접 파일을 골라 주세요')
ENV = r'(^|[\s/"\'=<(,])\.env(?!\.(example|sample|template)\b)(\.[\w-]+)?\b' 
fp = nfc(ti.get('file_path', ''))
if tool in ('Read', 'Grep', 'Glob', 'NotebookRead') and re.search(ENV, text):
    stop('.env 파일은 읽지 않음(비밀 값)')
if tool in ('Write', 'Edit', 'MultiEdit') and re.search(r'\.(docx|pptx|xlsx|pdf)$', fp, re.I) and os.path.exists(fp):
    stop('이미 있는 문서는 덮어쓰지 않음 · 새 판(_v2 …)으로 만드세요')
if tool == 'Bash':
    c = nfc(ti.get('command', ''))
    if re.search(r'\bgit\s+(push|send-email|remote\s+(add|set-url))\b', c) or re.search(r'\bgh\s+(repo|release|gist|pr)\b', c):
        stop('git push · 원격 추가·변경 · gh 게시는 사람이 직접 함')
    if re.search(r'\bgit\s+add\s+(-A|--all|\.)(\s|$)', c) or re.search(r'\bgit\s+commit\b[^|;&]*\s-a\b', c):
        stop('파일 경로를 적어서 커밋함(git add -A · . · commit -a 금지)')
    if re.search(ENV, c):
        stop('.env 파일은 읽지 않음(비밀 값)')
sys.exit(0)
