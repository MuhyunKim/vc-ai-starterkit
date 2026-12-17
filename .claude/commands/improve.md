---
description: 자동개선 — 새 모델이 나오면 개선계획 → 승인 → 반영 → 1주 뒤 전후 비교
argument-hint: "[승인 I1 I3 | 보고]"
---
설계 정본 = `docs/auto-improve.md`. 그 문서와 다르게 하지 않는다. 인자: $ARGUMENTS

먼저 `python3 tools/improve_check.py` 를 실행하고 `.improve/state.json` 을 읽는다. 그다음 아래 중 해당하는 것 하나만 한다.

**A. 새 모델이 있고 열린 계획이 없을 때 → 개선계획**
1. 새 모델의 공식 공지·문서를 읽는다(검색어에 개인정보·폴더 내용을 넣지 않는다).
2. `python3 tools/metrics.py --from <28일 전>` 로 지표를 잰다.
3. `CLAUDE.md` · `.claude/commands/` · `.claude/hooks/` 를 읽고 `templates/개선계획.md` 양식으로 `.improve/plans/YYMMDD-<모델id>.md` 를 쓴다. 규칙을 더하기보다 «모델이 이제 스스로 하는 일을 규칙에서 빼는 것»을 먼저 본다.
4. `python3 tools/ids.py D` → `tools/log.sh "신설 D<n>" "자동개선 계획 <경로> · 항목별 ⓐ반영 ⓑ보류 ⓒ버림" "improve" "대기"`. `state.open_plan` 에 경로를 적고 **멈춘다**. 아무 파일도 고치지 않는다.

**B. 인자가 «승인 I…» 일 때 → 반영**
1. 기준점: git 저장소면 `git tag improve/<모델id>/base`, 아니면 바꿀 파일을 `.improve/backup/<모델id>/<항목>/` 에 복사.
2. 승인한 항목만 하나씩 고친다. git 이면 항목마다 커밋 하나(`improve(I2): <요지>` · 파일 경로를 적어 add).
3. `state.applied` 에 항목 · 커밋 · 바꾼 파일 · `applied_at` · `review_due`(+7일)를 적고, `new_models` 와 `open_plan` 을 비운다. 계획의 D 를 `tools/log.sh "닫힘 D<n>" …` 로 닫는다.

**C. 사후보고 기한이 지났거나 인자가 «보고» 일 때 → 1주 뒤 비교**
1. 항목마다 반영 전 7일 ↔ 반영 후 7일을 `tools/metrics.py --from … --to …` 로 잰다.
2. `templates/사후보고.md` 양식으로 `.improve/reports/YYMMDD-<모델id>-1w.md` 를 쓴다. 판정 = 유지 / 추가개선 / 원복 · 완료 5건 미만이면 «판정 보류»(1주 더).
3. 원복 후보는 D 로 올린다. 자동으로 되돌리지 않는다. 판정을 `state.applied[].verdict` 에 적는다.

해당 없음이면 «알릴 것 없음» 한 줄.
