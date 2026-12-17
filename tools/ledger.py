"""원장 읽기 공용 함수. .work/원장-YYYYMM.md 의 표 줄을 (시각, 종류, 내용, 담당, 상태) 로 돌려준다."""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def rows():
    for f in sorted(glob.glob(os.path.join(ROOT, '.work', '원장-*.md'))):
        for line in open(f, encoding='utf-8'):
            if not re.match(r'\|\s*\d{4}-\d\d-\d\d', line):
                continue
            cells = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line.strip())[1:-1]]
            if len(cells) >= 5:
                yield cells[:5]

def numbers():
    """{'D3': {'open': True, 'text': ..., 'at': ...}} — «신설 D3» 로 열리고 «닫힘 D3» 로 닫힌다."""
    out = {}
    for at, kind, text, who, st in rows():
        m = re.match(r'(신설|닫힘)\s*([DEY])(\d+)', kind)
        if not m:
            continue
        key = m.group(2) + m.group(3)
        if m.group(1) == '신설':
            out[key] = {'open': True, 'text': text, 'at': at, 'who': who}
        elif key in out:
            out[key]['open'] = False
            out[key]['closed_at'] = at
    return out
