# 양식 검사 (R68)

품목 64페이지가 같은 양식인지 확인하고, 어긋난 곳을 한 틀로 맞추는 스크립트입니다.

| 순서 | 스크립트 | 하는 일 |
|---|---|---|
| 1 | `audit_format.py <site_round> <결과.json>` | 페이지마다 블록 유무·개수를 센다(상단 제안, 사진 짝, Lifestyle 줄, PART 01~05, 시장 패널, 맺음 블록 5개). |
| 2 | `collect_life_text.py <site_round> <결과.json>` | Lifestyle 줄의 굵은 문장과 RAW → 제안 개수를 모은다. |
| 3 | `apply_life_head.py <2의 결과> [--apply]` | 굵은 문장을 `[모델 수 조치] — [무엇을 · 왜]` 틀로 만든다. 첫째 절은 자료의 개수에서 만들고 둘째 절은 `clauses_a.py`·`clauses_b.py`에서 가져온다. 화살표·기호, 끝맺음, 새 숫자, 길이를 검사한다. |
| 4 | `gen_parts_line.py [--apply]` | PART 04 맺음(`parts.line`)이 없는 품목에 `plan_top.lifestyles`의 모델 수·지역별 권고 물량으로 결론·전략을 만든다. |
| 5 | `validate_analysis.py <품목>` → `build_site.py` → 1·2 다시 | 검사기 오류 0, 화면 재측정. |

`analysis/`는 저장소 밖이라 3·4의 결과는 로컬 파일과 게시본에만 남습니다.
