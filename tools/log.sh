#!/bin/bash
# 작업 원장에 한 줄 덧붙인다. 줄을 고치거나 지우는 기능은 없다.
# 사용: tools/log.sh "종류" "내용" "담당" "상태"
#   종류: 요청 · 착수 · 보고 · 완료 · 재지시 · 메모 · 신설 D3 · 신설 E2 · 신설 Y1 · 닫힘 D3
#   담당: 나 · [세션이름] …   상태: 기록 · 진행 · 대기 · 완료
# 개인정보 원문(주민번호·연락처·급여액)과 비밀 값은 적지 않는다. 숫자는 파일 경로로.
set -euo pipefail
if [ $# -lt 4 ]; then echo '사용: tools/log.sh "종류" "내용" "담당" "상태"' >&2; exit 2; fi
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FILE="$ROOT/.work/원장-$(date '+%Y%m').md"
if [ ! -f "$FILE" ]; then
  mkdir -p "$ROOT/.work"
  printf '# 작업 원장 %s\n\n| 시각 | 종류 | 내용 | 담당 | 상태 |\n|---|---|---|---|---|\n' "$(date '+%Y-%m')" > "$FILE"
fi
clean() { local s="${1//$'\n'/ }"; printf '%s' "${s//|/\\|}"; }
printf '| %s | %s | %s | %s | %s |\n' "$(date '+%Y-%m-%d %H:%M')" "$(clean "$1")" "$(clean "$2")" "$(clean "$3")" "$(clean "$4")" >> "$FILE"
tail -1 "$FILE"
