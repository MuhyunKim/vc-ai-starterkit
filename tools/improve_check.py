#!/usr/bin/env python3
"""자동개선 1단계: 새 모델 감지 · 사후보고 기한 확인 (docs/auto-improve.md §1 · §5).
LLM 을 부르지 않는다. 하루 1회만 네트워크를 본다. 실패해도 세션을 막지 않는다(언제나 종료코드 0).

사용:
  python3 tools/improve_check.py           결과를 사람이 읽게 출력
  python3 tools/improve_check.py --hook    세션 시작 훅용: 알릴 것이 있을 때만 출력
  python3 tools/improve_check.py --force   오늘 이미 봤어도 다시 본다
  python3 tools/improve_check.py --source-file 파일   (시험용) 네트워크 대신 파일 글에서 모델 id 를 뽑는다
"""
import datetime, json, os, re, shutil, subprocess, sys, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = os.path.join(ROOT, '.improve', 'state.json')
API = 'https://api.anthropic.com/v1/models?limit=1000'
DOC = 'https://docs.claude.com/en/docs/about-claude/models/overview'
UA = {'User-Agent': 'starterkit-improve-check/0.1'}
# 모델 id 모양만 받는다(예: claude-opus-4-1 · claude-sonnet-4-5-20250929 · claude-3-5-haiku-20241022). 문서 속 다른 글(system-card 등)은 버린다.
MODEL_ID = re.compile(r'^claude-(?:(?:opus|sonnet|haiku|fable)(?:-\d+){1,2}(?:-\d{8})?|\d(?:-\d)?-(?:opus|sonnet|haiku)(?:-\d{8})?)$')
args = sys.argv[1:]
HOOK, FORCE = '--hook' in args, '--force' in args
SRC = args[args.index('--source-file') + 1] if '--source-file' in args else None
today = datetime.date.today().isoformat()

def load():
    try:
        return json.load(open(ST, encoding='utf-8'))
    except Exception:
        return {'last_check': None, 'seen_models': [], 'new_models': [], 'open_plan': None, 'applied': []}

def save(s):
    os.makedirs(os.path.dirname(ST), exist_ok=True)
    json.dump(s, open(ST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def ids_from_text(t):
    found = set()
    for m in re.findall(r'\bclaude-[0-9a-z]+(?:[-.][0-9a-z]+)*', t):
        m = m.rstrip('.-')
        if MODEL_ID.match(m):
            found.add(m)
    return found

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None  # 키를 실은 요청은 다른 주소로 따라가지 않는다

def get(url, headers=None):
    """curl 우선(맥 시스템 인증서 사용) · 없으면 urllib. 헤더는 표준입력으로 넘긴다(키가 프로세스 목록에 안 보이게).
    키(x-api-key)를 실은 요청은 https 만 · 리다이렉트를 따라가지 않는다(키가 다른 주소로 새지 않게)."""
    secret = bool(headers and 'x-api-key' in {k.lower() for k in headers})
    headers = {**UA, **(headers or {})}
    for k, v in headers.items():
        if re.search(r'["\\\r\n]', f'{k}{v}'):
            raise ValueError(f'헤더 값에 쓸 수 없는 글자: {k}')
    if secret and not url.startswith('https://'):
        raise ValueError('키를 실은 요청은 https 만')
    if shutil.which('curl'):
        cfg = ''.join(f'header = "{k}: {v}"\n' for k, v in headers.items())
        cmd = ['curl', '-fsS', '--max-time', '8', '--proto', '=https']
        cmd += ['--max-redirs', '0'] if secret else ['-L', '--proto-redir', '=https']
        r = subprocess.run(cmd + ['-K', '-', url], input=cfg, capture_output=True, text=True)
        if r.returncode != 0:
            raise OSError(f'curl {r.returncode} {r.stderr.strip()[:80]}')
        return r.stdout
    opener = urllib.request.build_opener(_NoRedirect) if secret else urllib.request.build_opener()
    return opener.open(urllib.request.Request(url, headers=headers), timeout=8).read().decode('utf-8', 'ignore')

def fetch():
    if SRC:
        return ids_from_text(open(SRC, encoding='utf-8').read()), '시험 파일'
    key = os.environ.get('ANTHROPIC_API_KEY')
    if key:
        ids, url = set(), API
        while url:
            d = json.loads(get(url, {'x-api-key': key, 'anthropic-version': '2023-06-01'}))
            ids |= {m['id'] for m in d.get('data', [])}
            url = f"{API}&after_id={urllib.parse.quote(str(d['last_id']), safe='')}" if d.get('has_more') else None
        return ids, 'models API'
    return ids_from_text(get(DOC)), '모델 문서 페이지'

s = load()
say = []
if FORCE or s.get('last_check') != today:
    try:
        ids, how = fetch()
        if not ids:
            raise ValueError('모델 id 를 하나도 못 뽑음')
        first = not s.get('seen_models')
        new = sorted(ids - set(s.get('seen_models', [])))
        s['seen_models'] = sorted(ids | set(s.get('seen_models', [])))
        if new and not first:
            s['new_models'] = sorted(set(s.get('new_models', [])) | set(new))
        if not HOOK:
            say.append(f'감지 재료 = {how} · 모델 {len(ids)}개' + (' · 처음 실행이라 목록만 저장함' if first else ''))
        s['last_check'] = today
    except Exception as e:
        if not HOOK:
            say.append(f'판정 불가 : {type(e).__name__} {e} · 내일 다시 봄')
    save(s)
if s.get('new_models'):
    say.append('새 모델 감지 : ' + ', '.join(s['new_models']) + ' → `/improve` 로 개선계획을 만들 수 있음(승인 전에는 아무것도 바꾸지 않음)')
due = [a for a in s.get('applied', []) if not a.get('verdict') and a.get('review_due', '9999') <= today]
if due:
    say.append(f'1주 사후보고 기한이 지난 개선 항목 {len(due)}개 → `/improve` 로 전후 비교 보고를 만들 수 있음')
if say:
    print('[자동개선] ' + '\n[자동개선] '.join(say))
elif not HOOK:
    print('[자동개선] 알릴 것 없음')
sys.exit(0)
