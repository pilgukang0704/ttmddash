# 카테고리 AI 인계 (2026-12-15 재부팅 전)

## 지금 상태
- 공개 메인 = R74 (https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/index.html), site_round 와 같음 확인.
- R71 헤드라인 근거→결론·접힘 펼침·16곳 재판단 / R72 중국 시험 칸 3개 물량 상한 / R73 한국 시험 칸 2개 / R74 F/W 맨 위 결론을 헤드라인으로 통일.
- 커밋 안 함(지시 대기): scripts/build_site.py · scale.py · validate_analysis.py · check_feedback.py(새), agent/*.md.
  다른 세션 파일(hub/README.md, hub/plan/, hub/portal/, hub/sql/views/view_guide.html, FNF_DATA_PROJECT_CONTEXT.md)은 건드리지 않음.

## 사용자 지적 재발 방지 (게시 전 반드시)
`python -X utf8 scripts/check_feedback.py --public` — 오류 0 이어야 게시 완료로 본다.
1. 헤드라인 "[근거] 때문에 [결론]" (validate_analysis reason_first 도 검사)
2. 맨 위 결론 = layout.category.head (focus.decision 옛 문장 금지; build_site 12/15 수정)
3. as_of 전 페이지 같은 판매 주간
4. 시험 칸 물량 = plan_top.cells[].trial 상한(직전 같은/비슷한 모델 판매 ÷ 주수 × 리드타임 주수), 팔리면 리오더
5. 화면 전체 물량 = 계산식 합계
6. 수정·검사 통과 → 묻지 않고 다음 라운드 게시, 공개본 md5 확인 후 URL 보고

## 남은 일
- check_feedback 경고 154건: 판매 이력 없는 새 칸 가운데 상한 근거가 없는 칸 목록. 전부가 '시험'은 아님(RAW 기획 새 칸 포함).
  큰 것부터(UBC Sportive × S Fit 중국 20,150 · UBC_28S Outdoor × N Fit 중국 11,786 · TOB_28S Oldmoney × Medium 중국 10,780 등) 시험인지 확인해 trial 상한 여부를 사용자와 정할 것.
- HOB: 화면 물량 51,319pcs vs scale --alloc 52,903pcs (ACC v2 경로 차이일 수 있음) 확인.
- CRB 한국 Outdoor 144pcs 최소 발주 수량 문제(사용자 답 대기).
- SBC 결정 2(중국 B Fit 1개 vs 2개 나눠 시험) 사용자 판단 대기.
- GTM 체크보드 URL 대기 → hub/plan/index.html 링크.
