"""12/22 용품(ACC) 새 판 — ne_r84_fix.py 마지막 단계에서 의류 공통 틀 문장을 용품 기준 문장으로 바꾼다(_SN.acc 일 때만 부름, 의류 그대로).
의류 틀은 '시장 추가 n묶음·DNA 사양 변경 n개·물량 = 기준 구성 발주와 같음·리드타임 확인 필요·26S 이니셜 오더 → 28S 제안'으로 쓰는데,
용품은 시장 추가가 두 출처 기준을 넘지 않으면 신호만 두고, DNA 사양 점검을 하지 않으며, 물량은 시즌 전체 칸 계산식(리드타임 = 목표 재고 주수, 확정값)이다.
HTML 원문(자료 JSON 포함)은 그 자리에서 바꾸고, 화면 JS가 그리는 글자는 같은 규칙을 글자 노드에 다시 적용하는 스크립트로 바꾼다.
숫자는 review/new/<STEM>_calc.json(plan.acc)·research/ne/gap_<STEM>.json·analysis/new/<STEM>.json 에서만 읽는다.
"""
import json
import re
from pathlib import Path

from ne_season import SN as _SN

ROOT = Path(__file__).resolve().parents[1]
RN = {"KOR": "한국", "CHN": "중국"}
KO_NAME = {"UBC": "언스트럭처 볼캡", "SBC": "스트럭처 볼캡", "HAT": "햇·썬캡·매쉬캡·비니", "BNE": "비니·동절 모자", "SNK": "스니커즈", "CHK": "청키", "RUN": "러너·아웃도어", "LNR": "라이너", "SMS": "썸머 슈즈"}   # 12/22 신발 키 추가   # 화면 품목 이름 = PREP CATEGORY 한국어 이름(영문 표기 대신)
n0 = lambda v: f"{int(round(v or 0)):,}"


def rules(stem):
    C = json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8"))
    G = json.loads((ROOT / "research/ne" / f"gap_{stem}.json").read_text(encoding="utf-8"))
    N = json.loads((ROOT / "analysis/new" / f"{stem}.json").read_text(encoding="utf-8"))
    AL = C["plan"]["acc"]["alloc"]
    lead = C["plan"]["acc"]["lead_weeks"]
    S26, PLAN, B = _SN.sales, _SN.plan, (f"{_SN.base} RAW" if _SN.fw else f"{_SN.base} 발주")
    BO = _SN.base_ord
    T = AL["total"]
    _GK = {"HEADWEAR": "모자", "BAG": "가방", "SHOES": "신발"}.get(_SN.acc_group, "미정이라 가정한")   # 12/22 가방 담당: 그룹별 이름(HEADWEAR=모자 그대로)
    sig = {(s["axis"], s["value"]): s for s in G.get("acc_signal") or []}
    ny = sig.get(("mat", "nylon_shell"))
    h0 = N["headline"]["text"].split("\n")[0]
    reason = h0.split("때문에,")[0].strip() + " 때문에," if "때문에," in h0 else ""
    concl = h0.split("때문에,")[1].strip() if "때문에," in h0 else h0
    wl = (G.get("dna_sum") or {}).get("fail_by_item", {}).get("Wellness · pink·beige·brown 컬러 있음", 0)
    # 라이프스타일·지역별 칸 물량·판매 시즌 입고
    vol, sto = {}, {}
    for x in AL["rows"]:
        for k in ((x["lifestyle"], x["region"]), (x["lifestyle"], "KC") if x["region"] in ("KOR", "CHN") else None):
            if k:
                vol[k] = vol.get(k, 0) + (x.get("vol") or 0)
                sto[k] = sto.get(k, 0) + (x.get("stor_cy") or 0)
    pct = lambda a, b: (f"{(a - b) * 100 / b:+.1f}%" if b else f"{S26} 입고 없음")
    sigtxt = ("경쟁사 한 출처 신호는 Five-panel Cap(참고할 MLB 모델 없음)과 나일론 소재입니다." if ny else "경쟁사 한 출처 신호는 PART 05 결정에 있습니다.")
    nytxt = (f"나일론을 넣으면 시험 상한은 한국 {n0(ny['trial'].get('KOR', {}).get('total'))}pcs, 중국 {n0(ny['trial'].get('CHN', {}).get('total'))}pcs이고, 시험 모델이 팔리면 리오더합니다."
             if ny and ny.get("trial") else "시장 추가 시험 물량은 두지 않습니다.")
    S = [   # (옛 글자, 새 글자) — 그대로 바꿈
        ("26S·25S 판매율 판정으로 늘릴 모델을 고르고 시장에 많은데 MLB에 없던 구성을 채우기 때문에,".replace("26S", S26).replace("25S", _SN.ly), reason),
        (f"제외 모델이 없어 옮겨 올 물량이 없으므로, 이 모델들의 {PLAN} 물량은 {BO}와 같습니다.", f"이 모델들의 {PLAN} 물량은 칸 계산식으로 정했고, 호조 칸은 모델 수가 줄어도 물량을 줄이지 않습니다."),
        ("시장 비교에서 더할 모델은 없습니다.", "시장 비교에서 두 출처 이상 확인된 추가 구성은 없고, " + sigtxt),
        ("DNA 기준에 맞춰 사양을 바꿀 모델은 0개입니다.", "용품은 회의 원문(용품 구간)과 판매를 대조했고, 모델 사양 변경 대상은 없습니다."),
        (f"MLB는 {B} 모델 {len(C['models27'])}개를 모두 {PLAN}에 유지하고, 시장 추가 모델 0개를 더합니다.", f"MLB는 {B} 모델 {len(C['models27'])}개를 모두 {PLAN}에 유지합니다. 두 출처 기준을 넘은 시장 추가 구성은 없습니다."),
        (f"{BO} 모델 {len(C['models27'])}개를 모두 {PLAN}에 유지하고, 시장 추가 모델 0개를 더합니다.", f"{B} 모델 {len(C['models27'])}개를 모두 {PLAN}에 유지합니다."),
        ("시장 추가 모델은 0묶음이고, 시험 물량은 한국 0pcs, 중국 0pcs입니다.", "두 출처 이상 확인된 시장 추가 구성은 없습니다. " + sigtxt),
        (f"DNA 기준과 다른 사양이라 {PLAN}에 사양을 바꾸는 모델은 0개입니다.", "용품은 DNA 사양 변경을 점검하지 않았습니다."),
        ("DNA 기준과 다른 사양의 모델이 없어 사양을 바꾸는 모델은 없습니다.", "용품은 DNA 사양 변경을 점검하지 않았습니다."),
        ("DNA 기준과 다른 사양의 모델이 없어 사양을 바꿀 모델은 없습니다.", "용품은 회의 원문(용품 구간)과 판매를 대조했고, 모델 사양 변경 대상은 없습니다."),
        (f"{S26}·{_SN.ly} 두 해 모두 판매율이 높았던 사양이 있기 때문에, MLB는 그 사양의 모델을 {PLAN}에 유지합니다. 제외 모델이 없어 옮겨 올 물량이 없으므로 {PLAN} 물량은 {BO}와 같습니다.",
         f"{S26} 칸 등급에서 모든 지역이 부진인 모델이 없기 때문에, MLB는 {B} 모델을 모두 {PLAN}에 유지하고 호조 칸 모델을 확대 후보로 둡니다."),
        (f"{S26}·{_SN.ly} 두 해 모두 판매율이 높거나 낮은 사양이 없기 때문에, {B} 모델을 모두 {PLAN}에 유지합니다.",
         f"{S26} 칸 등급에서 모든 지역이 부진인 모델이 없기 때문에, MLB는 {B} 모델을 모두 {PLAN}에 유지하고 호조 칸 모델을 확대 후보로 둡니다."),
        (f"경쟁사·인스타·RED에 많은 구성이 MLB {PLAN} 기본 구성에는 적기 때문에, MLB는 그 구성의 모델을 {PLAN}에 더합니다.",
         f"경쟁사·인스타·RED 두 출처 이상에서 MLB보다 많은 구성이 없기 때문에, {PLAN} 시장 추가 모델은 두지 않고 경쟁사 한 출처 신호만 결정으로 올립니다."),
        ("MLB는 0묶음(), 모두 0개를 더합니다.", sigtxt),
        ("시장 추가 시험 물량은 한국 0pcs, 중국 0pcs이고, 시험 모델이 팔리면 리오더합니다.", nytxt),
        (f"시험 물량은 리드타임 {lead}주로 계산했고, 이 리드타임은 확인이 필요합니다.", f"시험 물량은 {_GK} 리드타임 {lead}주로 계산했습니다."),
        (f"{PLAN} 모델 중 0개가 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양이기 때문에, MLB는 이 모델들의 사양을 바꿉니다.",
         f"용품 DNA는 회의 원문(용품 구간)으로 대조하기 때문에, {PLAN} 모델 사양은 바꾸지 않고 라이프스타일 컬러만 점검했습니다."),
        (f"MLB는 유지하는 {_SN.base} 모델 중 0개의 사양을 DNA 기준에 맞춰 바꿉니다.",
         (f"Wellness 모델 중 pink·beige·brown 컬러가 없는 모델은 {wl}개이고, 본발주 때 컬러를 더할지 확인합니다." if wl else "라이프스타일 컬러 기준에 어긋난 모델은 없습니다.")),
        ("MLB는 시장 추가 모델 중 Sportive를 뺀 -1묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", ""),
        ("MLB는 시장 추가 모델 중 Sportive를 뺀 0묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다.", ""),
        (f"막대는 모델 비중, 물량은 {S26} 이니셜 오더 대비 변화입니다({S26} 입고는 참고).", f"막대는 모델 비중, 물량은 칸 계산식 {PLAN} 물량이고 비교 기준은 {S26} 시즌 전체 입고입니다."),
        ("옮겨 올 물량이 없어 " + f"{PLAN} 물량은 {BO}와 같습니다.", f"{PLAN} 물량은 칸 계산식으로 정합니다."),
        ("판매율이 두 해 모두 높은 사양의", "칸 등급이 호조인"),
        ("판매율이 두 해 모두 높았던 사양의 모델", "호조 칸 모델"),
        ("우리 판매·수주를 보고 고른 늘릴 후보 모델은", "칸 등급(호조)으로 고른 늘릴 후보 모델은"),
        (f"{PLAN} 모델 중 0개가 라이프스타일 DNA 기준(그래픽·핏·소재·컬러)과 다른 사양이기 때문에,", f"{PLAN} 모델 중 라이프스타일 컬러 기준에서 벗어나 사양을 바꿀 모델이 없기 때문에,"),
        ("이 모델들의 사양을 바꿉니다", "사양은 바꾸지 않고 컬러만 본발주 때 확인합니다"),
        ("사양을 바꾸는 모델 0개", "사양을 바꾸는 모델 없음"),
        ("DNA 기준과 다른 모델 0개는 사양을 바꿉니다.", "라이프스타일 컬러 기준에서 사양을 바꿀 모델은 없습니다."),
        ("판매율이 두 해 모두 높은 조합의 물량을 늘리고 시장 빈칸을 채우기 때문에,", f"호조 칸 물량을 칸 계산식으로 늘리고 {B} 모델을 모두 유지하기 때문에,"),
        (f"{PLAN} 구성은 세 단계로 짰습니다. 우리 판매·수주에서 유지하고 늘릴 모델을 고르고, 시장에 많은데 MLB에 없던 구성을 더한 뒤, DNA 기준에 맞춰 사양을 바꿉니다.",
         f"{PLAN} 구성은 세 단계로 짰습니다. {S26} 칸 등급으로 유지하고 늘릴 모델을 고르고, 시장 신호를 확인한 뒤, 라이프스타일 컬러 기준을 점검합니다."),
        ("늘림(판매율이 두 해 모두 높은 조합)", "늘림(호조 칸)"),
        ("우리 판매·수주에서 호조 칸 모델", "칸 등급이 호조인 모델"),
        ("이 PART는 1단계와 2단계의 모델을 DNA 기준으로 점검하고, 사양을 바꿀 모델을 보여 줍니다.", "이 PART는 1단계와 2단계의 모델을 라이프스타일 컬러 기준으로 점검합니다."),
    ]
    S += [("시장 추가 0개는 모두 칸에 들어갑니다", f"{B} 모델 {len(C['models27'])}개를 칸마다 보여 줍니다"),
          ("시장 추가 모델 0개는 입니다.", "두 출처 기준을 넘은 시장 추가 모델은 없습니다.")]
    S += [(f"{B} 모델 {len(C['models27'])}개를 모두 {PLAN}에 유지하고, 시장 추가 모델 0개를 더합니다.", f"{B} 모델 {len(C['models27'])}개를 모두 {PLAN}에 유지합니다. 두 출처 기준을 넘은 시장 추가 구성은 없습니다."),
          (f"{S26}·{_SN.ly} 두 해 모두 판매율이 높았던 라벨값이 있기 때문에, 그 라벨값의 모델을 {PLAN}에도 유지하고 물량을 늘립니다.",
           f"{S26} 칸 등급에서 모든 지역이 부진인 모델이 없기 때문에, MLB는 {B} 모델을 모두 {PLAN}에 유지하고 호조 칸 모델을 본발주 우선 후보로 둡니다."),
          (f"({S26} 입고는 참고)", "")]
    S = [(x, y) for x, y in S if x]
    if G.get("adds"):   # 12/22 양말 등 시장 추가가 있는 용품: 2단계 문장을 '시장 추가 없음'으로 바꾸지 않고, 의류 틀(두 해 높은 라벨값·Sportive를 뺀 n묶음)만 용품 문장으로(시장 추가 없는 UBC 그대로)
        S = [(x, y) for x, y in S if not x.startswith("경쟁사·인스타·RED에 많은 구성이")]
        S += [(f"{S26}·{_SN.ly} 두 해 모두 판매율이 높았던 라벨값이 있기 때문에, MLB는 그 라벨값의 모델을 {PLAN}에도 유지하고 물량을 늘립니다.",
               f"{S26} 칸 등급에서 모든 지역이 부진인 모델이 없기 때문에, MLB는 {B} 모델을 모두 {PLAN}에 유지하고 호조 칸 모델을 확대 후보로 둡니다.")]
    X_extra = [
        (r"(?:MLB는 )?시장 추가 모델 중 Sportive를 뺀 [1-9]\d*묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다\. Sportive 묶음은 DNA 정의가 얇아 시장 근거로만 정했습니다\.",
         "시장 추가 모델의 사양은 시장 근거(디자인·컬러)로만 정했습니다."),   # 12/22 양말: 시장 추가가 있는 용품의 의류 DNA 틀
        (r"Knee Knee-high Socks", "Knee-high Socks"),
        (r"양말는 ", "양말은 "),   # 12/22 양말: 영문 품목 기준 조사 '는'이 한글 이름 뒤에 남음
        (rf"{PLAN} 모델은 (\d+)개에서 \1개가 됩니다", f"{PLAN} 모델은 {B}와 같은 \\1개입니다"),
        (rf"DNA 기준과 다른 사양의 {PLAN} \S+ 모델은 0개입니다\.", f"라이프스타일 컬러 기준에서 사양을 바꿀 {PLAN} 모델은 없습니다."),
        (r"시장 추가 0개는 모두\s+칸에 들어갑니다", f"{B} 모델 {len(C['models27'])}개를 칸마다 보여 줍니다"),
    ]
    if concl and "시장 추가 모델 0개를 더해" in (h0 + "시장 추가 모델 0개를 더해"):
        S.append((f"모델 {len(C['models27'])}개를 모두 유지하고 시장 추가 모델 0개를 더해 {len(C['models27'])}개로 구성합니다.", f"모델 {len(C['models27'])}개를 모두 유지하고 호조 칸 물량을 늘립니다."))
    X = [   # (정규식, 새 글자) — 숫자가 들어간 틀 문장
        (rf"{PLAN} 물량은 한국 ([\d,]+)pcs, 중국 ([\d,]+)pcs이고, 그중 시장 추가 시험 물량은 한국 0pcs, 중국 0pcs입니다\(리드타임 \d+주 기준, 확인 필요\)\.",
         f"{PLAN} 물량은 칸 계산식으로 한국 \\1pcs, 중국 \\2pcs, 동남아 등 {n0(T['SEA'])}pcs이고, 목표 재고 주수는 {_GK} 리드타임 {lead}주입니다."),
        (rf"{PLAN} 물량은 {re.escape(BO)} {n0(AL['stor_cy']['total'])}pcs보다", f"{PLAN} 물량은 {S26} 시즌 전체 입고 {n0(AL['stor_cy']['total'])}pcs보다"),
        (r"\s*· 참고 " + S26 + r" 입고 [\d,]+pcs", ""),
        (r"리드타임 (\d+)주 기준, 확인 필요", r"리드타임 \1주 기준"),
        (r"리드타임 주수는 확인(?:이)? 필요합니다\.", ""),
    ]
    X_extra.append((rf"{_SN.base} ([A-Za-z]+) 모델을 빼거나 더할 판매·시장 근거가 없기 때문에(\([^)]*\)), \1 모델은 {B}에 없어 {PLAN}에도 두지 않습니다\.",
                    f"{B}에 \\1 모델이 없기 때문에\\2, \\1 모델은 {PLAN}에도 두지 않습니다."))
    X_extra.append((rf"{PLAN} 물량은 한국 ([\d,]+)pcs, 중국 ([\d,]+)pcs이고, 이와 별도로 시장 추가 시험 물량 상한은 한국 0pcs, 중국 0pcs입니다\(리드타임 \d+주 기준\)\.",
                    f"{PLAN} 물량은 칸 계산식으로 한국 \\1pcs, 중국 \\2pcs, 동남아 등 {n0(T['SEA'])}pcs이고, 목표 재고 주수는 {_GK} 리드타임 {lead}주입니다."))
    X_extra.append((rf"{_SN.base} ([A-Za-z]+) 모델을 빼거나 더할 판매·시장 근거가 없기 때문에(\([^)]*\)), \1 모델 수를 {B} 모델 없이 유지합니다\.",
                    f"{B}에 \\1 모델이 없기 때문에\\2, {PLAN} \\1 물량은 두지 않고 다시 넣을지는 PART 05 결정에서 정합니다."))
    X_extra += [   # 문장 명확성 기준(clarity_check BAN)에 걸리는 옛 원고·공통 틀 낱말 — 용품 페이지만
        (r"(과|와) 같은 방향입니다", r"\1 일치합니다"), (r"기사도 같은 방향입니다", "기사도 이와 일치합니다"), (r"같은 방향(?!':)", "같은 쪽"),
        (r"키웁니다", "늘립니다"), (r"키우고", "늘리고"), (r"키우며", "늘리며"), (r"키워(?!드)", "늘려"),
        (r"컬러로 넓힙니다", "컬러 수를 늘립니다"), (r"넓힙니다", "늘립니다"), (r"넓히고", "늘리고"), (r"넓히", "늘리"),
        (r"모두 강했습니다", "모두 판매율이 높았습니다"), (r"(\d%)가 강했습니다", r"\1로 높았습니다"),   # 12/22 양말 옛 원고
        (r"가 강했고", "의 판매율이 높았고"), (r"모두 강했고", "모두 판매율이 높았고"), (r"모두 약했습니다", "모두 판매율이 낮았습니다"),
        (r"에서만 강했던", "에서만 판매율이 높았던"), (r"에서만 강한", "에서만 판매율이 높은"), (r"모두 약한", "모두 판매율이 낮은"),
        (r"강한 존재감", "뚜렷한 존재감"), (r"가장 강", "판매율이 가장 높"), (r"가장 약", "판매율이 가장 낮"),
        (r"(?<=[가-힣]) 칸에는", " 라벨 조합에는"), (r"잘 팔린 칸", "판매율이 높은 라벨 조합"), (r"새 칸", "새 라벨 조합"),
        (r"이 강했고", "의 판매율이 높았고"), (r"그래픽이 약했습니다", "그래픽 모델의 판매율이 낮았습니다"), (r"수요가 약한 모델", "수요가 적은 모델"),   # 12/22 모자 옛 원고
        (r"개성 강한", "개성이 뚜렷한"), (r"(?<![A-Za-z])Structured BallCap (전체|스타일)", r"스트럭처 볼캡 \1"),
    ]
    if _SN.item in ("SOX", "ETC"):   # 12/22 양말·기타 ACC 옛 원고의 clarity 낱말(강했·약했·옮겨 가)만 고친다(다른 품목 그대로)
        X_extra += [
            (r"%로 강했고", "%로 판매율이 높았고"), (r"에서 약했습니다", "에서 판매율이 낮았습니다"), (r"에서만 강했습니다", "에서만 판매율이 높았습니다"),
            (r"모두 강한 라벨값", "모두 판매율이 높은 라벨값"), (r"\)도 약했습니다", ")도 판매율이 낮았습니다"), (r"강했던 종류", "판매율이 높았던 종류"),
            (r"약했던 종류", "판매율이 낮았던 종류"), (r"으로 옮겨 가고 있습니다", "으로 바뀌고 있습니다"), (r"로 옮겨 가고 있습니다", "로 바뀌고 있습니다"),
            # 화면 품목 이름(영문 TYPE1·코드 → 한글), 0pcs 지역 빼기
            (r"(?<![A-Za-z\[])(?:Crew|Knee|Low|Mid|High|Fake Socks) (?=(?:Crew Socks|Knee-high Socks|Ankle Socks|No-show Socks|Slouch Socks)(?![A-Za-z]))", ""),
            (r"SOCKS\(양말\)", "양말"), (r"SOCKS 전체", "양말 전체"), (rf"{PLAN} SOCKS 한눈에 보기", f"{PLAN} 양말 한눈에 보기"),
            (r"ETC ACC · KEYRING · SUNGLASS ACC · KEYRING · SUNGLASS", "기타 ACC(키링·선글라스)"), (r"ETC ACC · KEYRING · SUNGLASS ACC\+KEYRING", "기타 ACC·키링"),
            (r"미입력 (?=[A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)? 기타 ACC)", ""), (r"(?<![A-Za-z])TBA (?=[A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)? 기타 ACC)", ""),
            (r"제안 0pcs", "제안 기준 물량 없음"), (r"^(한국|중국) 0pcs$", "\\1 기준 물량 없음"),   # 12/22 양말·기타 ACC: 라이프스타일 카드 0pcs 칩
            (r"공통으로 강한 라벨값", "공통으로 판매율이 높은 라벨값"), (r"중국 물량은 0% 줄어듭니다", "중국은 판매 시즌 입고가 없어 물량을 두지 않습니다"),
            (r"시장 추가 모델 [1-9]\d*묶음의 그래픽·조직·컬러를 DNA 기준에 맞춰 정했습니다\.", "시장 추가 모델의 사양은 시장 근거(디자인)로만 정했습니다."),
            (r"\(\d\d[SF] (?:한국|중국) 입고 0pcs\)", ""), (r"ETC 전체", "기타 ACC 전체"), (rf"{PLAN} ETC 한눈에 보기", f"{PLAN} 기타 ACC 한눈에 보기"),
            (r"(\S+) 한국 0pcs·중국 0pcs", r"\1 물량은 본발주 때 결정"), (r"·중국 0pcs", ""), (r"한국 0pcs·", ""),
            (r", 중국 0pcs\(중국 입고 대비 -100\.0%\)로 정합니다\.", "로 정하고, 중국 물량은 두지 않습니다."),
            (r"한국 ([\d,]+)pcs, 중국 0pcs", r"한국 \1pcs"), (r"중국 물량은 100\.0% 줄어듭니다", "중국 물량은 두지 않습니다"),
        ]
    if _SN.acc_group == "BAG" or _SN.item == "POU":   # 12/22 가방 담당(파우치는 기타 ACC 그룹이지만 가방 담당 품목): 가방 페이지만(모자·신발·의류 불변) — 공통 틀·옛 원고의 clarity 금지 낱말
        X_extra += [
            (r"제안 0pcs", "제안 기준 물량 없음"), (r"^(한국|중국) 0pcs$", "\\1 기준 물량 없음"), (r"^(\S+) 한국 0pcs·중국 0pcs$", "\\1 기준 물량 없음"),   # 12/22 가방: 0pcs 틀 카드 칩(양말·기타 ACC 처리와 같게)
            (r"모두 강한 라벨값", "모두 판매율이 높은 라벨값"), (r"덜 약한 라벨값", "판매율이 덜 낮은 라벨값"),
            (r"에서만 강했습니다", "에서만 판매율이 높았습니다"), (r"(?<=[가-힣A-Za-z])가 강했습니다", "의 판매율이 높았습니다"),
            (r"(?<=[가-힣A-Za-z])이 강했습니다", "의 판매율이 높았습니다"), (r"사이를 잇는", "사이에 있는"),
            (r"인스타 핏 라벨은 레귤러가 거의 붙지 않아 핏 비교에서 뺐습니다\. ?", ""),
            (r"공통 기준 표가 의류 축\(핏·기장\)뿐이라 가방 크기·형태를 출처끼리 같은 기준으로 비교하지 못했습니다",
             "시장 출처끼리는 디자인(형태)·소재·컬러 라벨로 비교했고, 가방 크기는 출처마다 라벨이 달라 비교하지 않았습니다"),
            (r"용품 DNA는 회의 원문\(용품 구간\)으로 대조하기 때문에", "가방 DNA는 회의 원문(가방 구간)으로 대조하기 때문에"),
            (r"(\d%)\((\d+\.\d+)배\)", r"\1(그 지역 평균의 \2배)"),   # 한국·중국 표의 맨 배수(check_page)
            (r"지역별로 강한 라벨", "지역별로 판매율이 높은 라벨"), (r"\)가 강했습니다", ")로 판매율이 높았습니다"), (r"오염에 강한", "오염이 덜 묻는"),
            (r"이 이 모양을 잇습니다", "이 이 모양과 같은 계열입니다"), (r"Monogram·Denim을 잇는", "Monogram·Denim과 같은 계열의"),
            (r"\(백팩·버킷\)을 잇는", "(백팩·버킷)과 같은 계열의"), (r"이유가 약했습니다", "이유가 적었습니다"),
            (r"에서만 약한 것은", "에서만 판매율이 낮은 것은"), (r"칸별 소진 속도", "라벨 조합별 소진 속도"),
            (r"크기 · 혼용", "크기"), (r"핏·사이즈", "크기·사이즈"), (r"\(그래픽·핏·소재·컬러\)", "(그래픽·소재·컬러)"),
            (r"라벨 기준 (\d+)개 중 \1개에서", r"라벨 기준 \1개 모두에서"),
            (r"핏은 시장을 따르고, 기능 소재와", "기능 소재와"),
            (r"공통 기준 표의 핏\(슬림·레귤러·여유\)과 기장\(크롭~롱\) 묶음은 가방에 맞지 않아 이 페이지에서는 크기\(Small·Medium·Large\)로 대신 비교했습니다\.",
             "가방은 크기(Small·Medium·Large)로 비교했습니다."),
        ]
    if _SN.acc_group == "SHOES":   # 12/22 신발 담당: 신발 페이지만(모자·가방·의류 불변)
        _ko = KO_NAME.get(stem.split("_")[0])
        if _ko and _SN.type1:   # 화면 품목 이름 = 기존 사이트 한글 이름(TYPE1 영문 대신), [영문] 라벨 칸은 그대로
            X_extra.append((r"(?<![\[A-Za-z])" + re.escape(_SN.type1) + r"(?![\]A-Za-z])", _ko))
        X_extra += [
            (r"유지하는 모델 중 늘릴 후보 모델은 0개입니다\.", "두 해 판매 근거로 늘릴 후보 모델은 없습니다."),
            (r"인스타 핏 라벨은 레귤러가 거의 붙지 않아 핏 비교에서 뺐습니다\. ?", ""),
            (r"이 약했던 것은 아니고", "의 판매율이 낮았던 것은 아니고"), (r"에서 약했던", "에서 판매율이 낮았던"),
            (r"보다 약했고", "보다 낮았고"), (r"시장이 의류보다 약했습니다", "시장 매출 증가율이 낮았습니다"),
            (r"모두 강한 라벨값", "모두 판매율이 높은 라벨값"), (r"열풍 잇는다", "열풍…"),
            (r"중국에서는 강하고 한국에서는 약했", "중국에서는 판매율이 높고 한국에서는 낮았"),
            (r"에서 강했", "에서 판매율이 높았"), (r"모델이 강했", "모델의 판매율이 높았"),
            (r"%로 특히 약했", "%로 특히 낮았"), (r"특히 약했던", "특히 판매율이 낮았던"), (r"크게 약했", "판매율이 크게 낮았"),
            (r"이유도 약했", "이유도 적었"), (r"시장 전체는 약했", "시장 전체 매출 증가율은 낮았"),
            (r"를 잇는 ", "의 후속인 "), (r"옮겨 가는 흐름", "바뀌는 흐름"),
            (r"([A-Za-z]+)이 약했고", r"\1 판매율이 낮았고"), (r"([A-Za-z]+)이 약했던 것", r"\1 판매율이 낮았던 것"), (r"때문에 약했을", "때문에 판매율이 낮았을"),
            (r"Height를 잇습니다", "Height 구성을 유지합니다"), (r"모델이 약했습니다", "모델의 판매율이 낮았습니다"), (r"배보다 약했습니다", "배보다 낮았습니다"),
            (r"시장 강자는", "시장 상위 브랜드는"), (r"DNA 기준\(그래픽·핏·소재·컬러\)", "DNA 기준(그래픽·소재·컬러)"),
            (r"%로 약했지만", "%로 낮았지만"), (r"(\d%)\((\d+\.\d+)배\)", r"\1(그 지역 평균의 \2배)"), (r"의류보다 약했", "의류보다 낮았"), (r"(발주|RAW) 1개를 모두 유지", r"\1 1개를 유지"),
            (r"라벨 기준 (\d+)개 중 \1개에서", "라벨 기준 \\1개 모두에서"),
            (r"DNA는 Wellness를 Slim으로 정의하지만 경쟁사 Wellness 상품은 Comfortable 핏이 많아, 핏은 시장을 따르고 ", "DNA 기준에 맞춰 "),
            (r"핏은 시장을 따르고, 기능 소재와", "기능 소재와"),
            (r"(\+[\d.]+%)로 의류\(\+[\d.]+%\)보다 (?:약했|낮았)고", r"\1였고"),   # 12/22 용품 v2: 시장 기사 문장의 의류 비교 빼기(숫자 그대로)
            (r"·의류 \+[\d.]+%", ""), (r"로 신발이 의류보다 낮았습니다\.", "였습니다."),   # 12/22 용품 v2: 시장 기사 문장의 의류 비교 빼기(SMS_28S 안타)
            (r"시장 성장률은 물량에 곱하지 않았지만, \S+ (?:한국|중국) 이니셜을 \S+보다 [\d.]+% (?:적게|많게) 두는 계산 결과와 일치합니다\.", "시장 성장률은 물량에 곱하지 않았습니다."),   # 12/22 용품 v2: 옛 구성안 이니셜 숫자(새 판 물량과 다름) 빼기
            (r"칸 등급이 호조인 모델 0개는 늘릴 후보로 두되, ", "칸 등급이 호조인 모델이 없어 늘릴 후보는 없고, "),   # 12/22 용품 v2: '0개' 틀
            *((lambda _n: [(re.escape(f"{B} 모델을 모두 유지하기 때문에,"), f"{B} 모델 중 부진 칸 모델 {_n}개를 제외 후보로 두기 때문에,")] if _n else [])(
                sum(1 for _m in json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8")).get("models27", []) if _m.get("verdict") == "제외 후보"))),   # 12/22 용품 v2: 제외 후보가 있는 신발 페이지(LNR_28S)의 '모두 유지' 틀
            *([(r"한국은 26S 입고가 25S보다 늘었는데도 판매가 ([\d,]+)pcs 줄었고, 중국은 입고가 [\d,]+pcs 줄어 판매가 ([\d,]+)pcs 줄었습니다\.",
                 r"한국은 26S에 새 입고 없이 창 시작 재고만 팔아 판매가 \1pcs 줄었고, 중국은 25S 같은 기간 입고 25,235pcs가 26S에는 없어 판매가 \2pcs 줄었습니다."),
                (r"중국 판매율은 25S 마감과 비슷해 중국 수요는 남아 있고", "중국 재고 주수는 60.9주로 한국 194.3주보다 짧아 중국 수요는 남아 있고")] if stem == "CHK_28S" else []),   # 12/22 용품 v2: 옛 카드의 시즌 입고 비교 → 판매 창 기준(accp)
        ]
    if _SN.item in ("SBC", "HAT", "BNE"):   # 12/22 모자 담당: 모자 페이지만(UBC·다른 품목 불변)
        _ko = KO_NAME[_SN.item]
        for _en in dict.fromkeys([{"SBC": "Structured BallCap", "HAT": "HAT · SUN CAP · MESH CAP · BEANIE", "BNE": "BEANIE · WINTER CAP"}[_SN.item], _SN.type1 or ""]):
            if _en:
                X_extra += [(r"HEADWEAR / " + re.escape(_en) + r"(?![A-Za-z·])", "HEADWEAR / " + _ko), (r"(\S+) " + re.escape(_en) + r" 한눈에 보기", r"\1 " + _ko + " 한눈에 보기")]
        X_extra.append((rf"{_SN.base} ([A-Za-z]+) 모델을 빼거나 더할 판매·시장 근거가 없기 때문에, \1 모델은 {B}에 없어 {PLAN}에도 두지 않습니다\.",
                        f"{S26}·{B}에 모두 \\1 모델이 없기 때문에 {PLAN}에도 \\1 모델을 두지 않습니다."))
        X_extra.append((rf"{B}에 ([A-Za-z]+) 모델이 없기 때문에(\([^)]*\)), \1 모델은 {PLAN}에도 두지 않습니다\.",
                        f"{B}에 \\1 모델이 없기 때문에\\2, \\1 모델은 칸 계산식에 들어가지 않았고, 다시 넣을지는 PART 05 결정에서 정합니다."))
        _og = [g["value"] for g in G.get("overall_gaps") or []] if not G.get("adds") else []
        if _og:   # 두 출처 기준을 넘었지만 참고할 MLB 모델이 없어 시장 추가 칸이 되지 않은 구성(HAT_28S braided_straw·Cloche Hat)
            _ogt = "·".join(v.replace("_", " ") for v in _og)
            _ogt += "은" if re.search(r"(Hat|Cap|Panel)$", _ogt) else "는"   # 조사까지 붙인 이름
            X_extra += [(r"두 출처 기준을 넘은 시장 추가 (?:구성|모델)은 없습니다\.", f"두 출처 기준을 넘은 {_ogt} 참고할 MLB 모델이 없어 시장 추가 모델로 두지 않았습니다."),
                        (r"두 출처 이상 확인된 시장 추가 구성은 없습니다\.", f"두 출처 기준을 넘은 {_ogt} 참고할 MLB 모델이 없어 시장 추가 모델로 두지 않았습니다."),
                        (r"시장 비교에서 두 출처 이상 확인된 추가 구성은 없고, ", f"시장 비교에서 두 출처 기준을 넘은 {_ogt} 참고할 MLB 모델이 없어 더하지 않았고, "),
                        (r"경쟁사·인스타·RED 두 출처 이상에서 MLB보다 많은 구성이 없기 때문에, (\S+) 시장 추가 모델은 두지 않고 경쟁사 한 출처 신호만 결정으로 올립니다\.",
                         f"경쟁사·인스타·RED 두 출처 이상에서 MLB보다 많은 {_ogt} 참고할 MLB 모델이 없기 때문에, \\1 시장 추가 모델은 두지 않고 후보와 한 출처 신호를 결정으로 올립니다.")]
        if any(g.get("src") != "경쟁사" for g in G.get("acc_signal") or []):
            X_extra += [(r"경쟁사 한 출처 신호", "한 출처 신호")]
        X_extra += [(rf"→ {PLAN} 제안 0pcs(?: -100\.0%)?", f"→ {PLAN} 제안 없음"), (r"^(한국|중국|동남아 등) 0pcs$", r"\1 없음"),
                    (r"([A-Za-z]+) 한국 0pcs·중국 0pcs", r"\1 물량 없음"), (r"(?<![A-Za-z])HAT 전체", "햇 전체"), (r"(?<![A-Za-z])BEANIE 전체", "비니 전체"),
                    (r"(Wellness (?:한국|중국)) [\d,]+pcs는 (\d{4}년 \d+월) 8주 소진으로 확인", (r"\1 물량은 품목 모델당 평균 물량으로 싣고 \2 8주 소진으로 확인" if (C["plan"]["acc"].get("alloc") or {}).get("pool") else r"\1 물량은 시험 상한으로 싣고 \2 8주 소진으로 확인"))]   # 옛 원고 물량 숫자 · 0pcs 표시
        X_extra += [(r"(?<![가-힣] )(?<![가-힣])스트럭쳐 볼캡 (전체|한눈에 보기)", r"스트럭처 볼캡 \1"),
                    (r"^(\d+)묶음\(([^)]*)\) 모두 (\d+)개입니다\.$", r"시장 추가 모델은 \2 라이프스타일 \1묶음, 모두 \3개입니다.")]   # 화면 품목 이름(상품명 RAW는 그대로) · 묶음 틀 문장
        X_extra += [(r"되살립니다", "다시 넣습니다"), (r"되살리", "다시 넣"), (r"에서만 강했습니다", "에서만 판매율이 높았습니다"),
                    (r"가 강했던 것도", "의 판매율이 높았던 것도"), (r"상대적으로 강한 라벨값", "상대적으로 판매율이 높은 라벨값")]   # 옛 모자 원고 clarity 금지어
        X_extra.append((r"라벨 기준 (\d+)개 중 0개에서 판매율이 평균보다 높은 라벨의 모델 비중이 늘고, 나머지 \1개는 변화가 0\.01배 미만입니다\.",
                        "제안 구성은 라벨 기준 \\1개 모두에서 출발점(기준 구성)과 비교한 변화가 0.01배 미만입니다."))
        _pv = sum(p["vol"] for p in (C["plan"]["acc"].get("prop") or []))
        if _pv:
            _add = f" {B}에 없는 호조 칸에 모델을 다시 넣으면 {n0(_pv)}pcs가 늘어납니다(PART 05)."
            _pl = (C["plan"]["acc"].get("alloc") or {}).get("pool") or {}
            if "v3" in ((C["plan"]["acc"].get("alloc") or {}).get("pool_rule") or ""):   # 12/22 묶음 규칙 v3: 지역 합계는 그대로, 다시 넣는 칸이 합계 안에서 몫을 받음
                _add = f" {B}에 없는 호조 칸에 모델을 다시 넣으면 지역 합계는 그대로이고, 그 칸들이 칸 계산값 {n0(_pv)}pcs 비중만큼 합계 안에서 몫을 받습니다(PART 05)."
            if _pl and "판정 칸 물량" in ((C["plan"]["acc"].get("alloc") or {}).get("pool_rule") or ""):   # 12/22 물량 규칙 v1만(v2 = 모델당 평균이면 다시 넣는 물량은 합계에 더해져 원래 문장이 맞음)(판단 근거 없는 기준 모델 = 품목 전체 칸 묶음): 다시 넣는 물량은 묶음에서 옮겨 가고, 묶음이 모자란 만큼만 합계가 는다
                _inc = sum(max(0, sum(p["vol"] for p in C["plan"]["acc"]["prop"] if p["region"] == r) - (_pl.get(r) or {}).get("vol", 0)) for r in ("KOR", "CHN", "SEA"))
                _add = (f" {B}에 없는 호조 칸에 모델을 다시 넣으면 {n0(_pv)}pcs가 판매 이력 없는 칸의 묶음 물량에서 호조 칸으로 옮겨 가고, 합계는 그대로입니다(PART 05)." if not _inc else
                        f" {B}에 없는 호조 칸에 모델을 다시 넣으면 {n0(_pv)}pcs 가운데 묶음 물량이 모자란 {n0(_inc)}pcs만큼 합계가 늘어납니다(PART 05).")
            X_extra.append((rf"({PLAN} 물량은 {S26} 시즌 전체 입고 [\d,]+pcs보다 [\d.]+% (?:적습니다|많습니다)\. 한국 물량은 [\d.]+% (?:줄고|늘고), 중국 물량은 [\d.]+% (?:줄어듭니다|늘어납니다)\.)(?! {re.escape(B)}에 없는 호조 칸)",
                            r"\1" + _add))
    X += X_extra
    for ls in {k[0] for k in vol}:
        v, s0 = vol.get((ls, "KC"), 0), sto.get((ls, "KC"), 0)
        if v:
            X.append((rf"물량 {S26} 이니셜 오더 [\d,]+ → {PLAN} 제안 {n0(v)}pcs (?:[+-][\d.]+%|시장 추가)",
                      f"물량 {S26} 입고 {n0(s0)} → {PLAN} 제안 {n0(v)}pcs {pct(v, s0)}"))
        for r in ("KOR", "CHN"):
            vr, sr = vol.get((ls, r), 0), sto.get((ls, r), 0)
            if vr:
                X.append((rf"{RN[r]} [\d,]+ → {n0(vr)} (?:[+-][\d.]+%|시장 추가)", f"{RN[r]} {S26} 입고 {n0(sr)} → {n0(vr)} {pct(vr, sr)}"))
    return [(a, b) for a, b in S if a and a != b], X


def _same_counts(html):
    """'Street 21개에서 21개. Sportive 5개에서 5개.'처럼 모델 수가 모두 같은 나열 → 'Street 21개, Sportive 5개로 기준 구성과 같습니다.'"""
    out = []
    B = f"{_SN.base} RAW" if _SN.fw else f"{_SN.base} 발주"
    for m in set(re.findall(r"((?:[A-Z][A-Za-z]+ \d+개에서 \d+개\. ?){2,})", html)):
        ps = re.findall(r"([A-Z][A-Za-z]+) (\d+)개에서 (\d+)개", m)
        if all(a == b for _, a, b in ps):
            nz = [f"{k} {a}개" for k, a, _ in ps if a != "0"]
            out.append((m.strip(), ", ".join(nz) + f"로 {B}와 같습니다."))
    for m in set(re.findall(rf"({_SN.plan} 라이프스타일별 모델 수는 [^\s\"<]+ [^\s\"<]+ 대비 (?:[A-Z][A-Za-z]+ \d+개에서 \d+개로, ?)+[A-Z][A-Za-z]+ \d+개에서 \d+개로 바꿉니다\.)", html)):
        ps = re.findall(r"([A-Z][A-Za-z]+) (\d+)개에서 (\d+)개로", m)
        if all(a == b for _, a, b in ps):
            nz = [f"{k} {a}개" for k, a, _ in ps if a != "0"]
            out.append((m, f"{_SN.plan} 라이프스타일별 모델 수는 {B}와 같이 " + ", ".join(nz) + "입니다."))
    return out


def fix(html, js, stem):
    S, X = rules(stem)
    S += _same_counts(html)
    for a, b in S:
        html = html.replace(a, b)
    for rx, b in X:
        html = re.sub(rx, b, html)
    pairs = json.dumps(S, ensure_ascii=False).replace("</", "<\\/")
    rxs = json.dumps([[rx.replace("(?:", "(?:"), b.replace("\\1", "$1").replace("\\2", "$2")] for rx, b in X], ensure_ascii=False).replace("</", "<\\/")
    G_ADD = "true" if json.loads((ROOT / "research/ne" / f"gap_{stem}.json").read_text(encoding="utf-8")).get("adds") else "false"
    js += ("<script>(function(){var LT=" + ("true" if stem.split("_")[0] in ("SOX", "ETC", "CRB", "HOB", "TOB", "POU", "BGX") else "false") + ",G_ADD=" + G_ADD + ",NEW_L=" + json.dumps(f"{_SN.sales} 입고 없음", ensure_ascii=False) + ",KO=" + json.dumps(KO_NAME.get(stem.split("_")[0], ""), ensure_ascii=False) + ",EN=" + json.dumps((_SN.type1 or "") if KO_NAME.get(stem.split("_")[0]) and len(_SN.type1 or "") > 6 else "", ensure_ascii=False) + ",QTY=" + json.dumps(json.loads((ROOT / "analysis/new" / f"{stem}.json").read_text(encoding="utf-8"))["p4"]["qty"]["text"], ensure_ascii=False).replace("</", "<\\/") + ",S=" + pairs + ",X=" + rxs + ".map(function(p){return [new RegExp(p[0],'g'),p[1]];});"
           "function g(){var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null),n;while(n=w.nextNode()){var t=n.nodeValue,o=t;"
           "if(t.length<4)continue;for(var i=0;i<S.length;i++){if(t.indexOf(S[i][0])>=0)t=t.split(S[i][0]).join(S[i][1]);}"
           "for(var j=0;j<X.length;j++){t=t.replace(X[j][0],X[j][1]);}"
           "if(EN&&!/^\\s*\\[/.test(t)){t=t.replace(new RegExp('(^|[^\\\\[A-Za-z])'+EN.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&')+'(?![\\\\]A-Za-z])','g'),'$1'+KO);}"
           "t=t.replace(/(볼캡|BallCap)는/g,'$1은').replace(/(볼캡|BallCap)를/g,'$1을').replace(/(볼캡|BallCap)가 /g,'$1이 ').replace(/(볼캡|BallCap)와 /g,'$1과 ');if(t.trim()==='시장 추가'&&(!G_ADD||(LT&&n.parentNode&&n.parentNode.parentNode&&/(^|\\D)0 → (\\S+ 제안 )?[\\d,]+(pcs)?\\s*시장 추가/.test(n.parentNode.parentNode.textContent))))t=t.replace('시장 추가',NEW_L);if(t!==o)n.nodeValue=t;}"
           "document.querySelectorAll('span.kv').forEach(function(k){if(LT){k.querySelectorAll('b').forEach(function(x){if(x.textContent.trim()==='0pcs')x.textContent='기준 물량 없음';});}if(/제안 (본발주 때 결정|기준 물량 없음)/.test(k.textContent)){k.querySelectorAll('b').forEach(function(x){if(/^-100\\.0%$/.test(x.textContent.trim()))x.remove();});}});}"
           "function q(){if(document.getElementById('accQty'))return;var n=document.querySelector('p.note.life-regions');if(!n||!QTY)return;"
           "var p=document.createElement('p');p.className='note';p.id='accQty';p.textContent=QTY;n.after(p);}"
           "[0,400,1200,2500,5000,8500].forEach(function(s){setTimeout(function(){q();g();},s);});document.addEventListener('toggle',function(){setTimeout(g,60);},true);})();</script>")
    import ne_acc_v2   # 12/22 용품 v2: PART 01 기간 판매 진단 · PART 03 용품 DNA · 의류 비교 문장 정리(agent/NE_ACC_V2_PLAN.md)
    html, js = ne_acc_v2.fix(html, js, stem)
    return html, js
