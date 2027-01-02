---
name: thinkinghs__hwpx_skills
description: "HWPX 파일(한/글)을 읽고, 편집하고, 새로 만든다. 사용 시점: 사용자가 \"한글 파일\", \"hwpx\", \"공문\", \"회의록\", \"보고서\", \"제안서\"를 만들거나 편집하려 할 때. .hwpx 파일이 첨부되었을 때. 마크다운이나 텍스트를 한/글 양식으로 변환하려 할 때. 표·머리글·바닥글이 있는 한국어 공식 문서를 다룰 때. 표 안의 내용을 찾아 바꾸려 할 때. \"A부서를 B부서로 바꿔줘\", \"공문 양식에 맞춰줘\" 같은 요청."
---

# HWPX Skill

한/글 파일(.hwpx)을 읽고, 편집하고, 새로 만드는 Skill입니다.
공공기관·기업의 공문·회의록·보고서·제안서를 다루는 행정직원을 위해 설계했습니다.

**런타임 요구사항**: Python 3.10+, lxml 5.2+
**지원 형식**: .hwpx (OWPML, KS X 6101) — .hwp(구버전 바이너리)는 미지원

---

## Quick Reference

| 작업 | 스크립트 | 사용 시점 |
|------|---------|----------|
| 파일 열어보기 (텍스트 확인) | `extract_text.py` | "이 hwpx 파일에 뭐가 들어있어?" |
| 구조 확인 (표·이미지 파악) | `extract_structure.py` | "이 파일의 표가 몇 개야?" |
| 마크다운 → 한글 파일 | `md_to_hwpx.py` | "이 md 파일을 한글로 만들어줘" |
| 내용 채워 새 문서 생성 | `build_from_ir.py` | "보고서 양식에 이 내용 넣어줘" |
| 텍스트 찾아 바꾸기 | `apply_edits.py replace` | "A부서를 B부서로 다 바꿔줘" |
| 문단 추가 | `apply_edits.py insert` | "맨 끝에 이 문장 추가해줘" |
| 파일 이상 진단 | `diagnose.py` | "이 파일이 왜 안 열려요?" |
| 파일 검증 | `validate.py` | 생성·편집 후 자동 품질 검사 |
| docx → hwpx 변환 | `docx_to_hwpx.py` | "이 워드 파일을 한글로 바꿔줘" |
| 페이지 분량 추정 | `page_guard.py` | "이 문서 몇 페이지짜리야?" |

---

## When to use this skill

다음 중 하나라도 해당하면 이 Skill을 사용합니다.

**새로 만들기 요청:**
1. "이 회의록 마크다운을 한글 파일로 만들어줘"
2. "공문 양식에 맞춰서 이 내용 넣어줘"
3. "보고서를 hwpx로 저장해줘. 제목이랑 날짜 넣고"
4. "예산 제안서를 한글 문서로 작성해줘"
5. "표가 있는 회의록을 한글로 만들어줘"

**편집·수정 요청:**
6. "이 hwpx 파일에서 표 안에 있는 'A부서'를 'B부서'로 다 바꿔줘"
7. "머리글에 부서명 넣어줘"
8. "이 문서 맨 끝에 '끝.' 추가해줘"
9. "제목 글씨 크게 해줘"
10. "이 hwpx 파일 내용 수정해야 하는데"

**읽기·확인 요청:**
11. "이 hwpx 파일에서 표 내용 뽑아줘"
12. "한글 파일 텍스트만 추출해줘"
13. "이 문서 구조가 어떻게 돼?"
14. "첨부한 hwpx 파일 내용 알려줘"

**변환 요청:**
15. "이 워드 파일을 한글 파일로 바꿔줘"
16. "마크다운을 hwpx로 변환해줘"
17. "이 텍스트를 공문 형식으로 한글 파일 만들어줘"

**진단·분량 요청:**
18. "한글 파일이 안 열려요. 고쳐줘"
19. "이 문서 몇 페이지짜리야?"
20. "hwpx 파일이 깨진 것 같아요"

---

## Workflow

### 읽기 워크플로

```
첨부된 .hwpx 파일이 있을 때:
1. extract_text.py  → 본문·표셀 텍스트 추출
2. extract_structure.py → 섹션·표·이미지 구조 파악
3. 사용자에게 내용 요약 보고
```

### 편집 워크플로

```
기존 .hwpx 파일을 수정할 때:
1. extract_text.py로 현재 내용 확인
2. apply_edits.py replace → 텍스트 치환 (표 셀 포함)
   apply_edits.py insert  → 문단 추가
3. validate.py로 결과 검증
4. 수정된 .hwpx 반환
```

### 생성 워크플로

```
새 한글 파일을 만들 때:
1. 사용자 요청에서 내용 구조화 → JSON IR 작성
   또는 마크다운 파일이 있으면 md_to_hwpx.py 직접 사용
2. build_from_ir.py → .hwpx 생성
3. validate.py로 무결성 검증
4. 완성된 .hwpx 반환
```

### 변환 워크플로

```
다른 형식 → HWPX:
- .md  파일 → md_to_hwpx.py
- .docx 파일 → docx_to_hwpx.py (best-effort, 표 병합 미지원)
생성 후 validate.py로 검증 필수
```

---

## Common patterns

### 패턴 1: 마크다운 → HWPX

```python
from scripts.md_to_hwpx import md_to_hwpx
md_to_hwpx(Path("보고서.md"), Path("보고서.hwpx"))
```

마크다운 규칙: `# 제목` → 22pt 굵게, `## 소제목` → 16pt 굵게,
`| 표 |` → HWPX 표, `**굵게**` `*기울임*` 인라인 서식.

### 패턴 2: 표가 있는 회의록 생성

```python
from scripts.build_from_ir import build_from_ir
ir = {
    "meta": {"title": "회의록"},
    "sections": [{"paragraphs": [
        {"type": "paragraph", "style": "heading1",
         "runs": [{"text": "2026년 4월 예산 회의 회의록"}]},
        {"type": "table", "rows": 2, "cols": 2,
         "cells": [
             {"rowAddr": 0, "colAddr": 0, "rowSpan": 1, "colSpan": 1, "text": "일시"},
             {"rowAddr": 0, "colAddr": 1, "rowSpan": 1, "colSpan": 1, "text": "2026. 4. 29."},
             {"rowAddr": 1, "colAddr": 0, "rowSpan": 1, "colSpan": 1, "text": "장소"},
             {"rowAddr": 1, "colAddr": 1, "rowSpan": 1, "colSpan": 1, "text": "대회의실"},
         ]},
        {"type": "paragraph", "style": "normal",
         "runs": [{"text": "결정 사항: 예산안 원안 통과"}]},
    ]}]
}
build_from_ir(ir, Path("회의록.hwpx"))
```

### 패턴 3: 표 셀 텍스트 치환 (병합 포함)

```python
from scripts.apply_edits import find_replace
n = find_replace("문서.hwpx", "A부서", "B부서", output_path="결과.hwpx")
# 본문 + 표 셀(병합 포함) + 머리글·바닥글 전체 커버
# 반환값: 치환된 횟수
```

### 패턴 4: 공문 템플릿 사용

```python
import json
from scripts.build_from_ir import build_from_ir

with open("templates/gonmun/template.json", encoding="utf-8") as f:
    ir = json.load(f)

# {{...}} placeholder를 실제 값으로 교체한 뒤 IR을 직접 수정하거나
# apply_edits.find_replace로 placeholder를 치환한다.
build_from_ir(ir, Path("공문.hwpx"))
```

**가능한 도메인 템플릿**: `report/`, `gonmun/`, `minutes/`, `proposal/`
각 템플릿 폴더의 `README.md` 참조.

### 패턴 5: 파일 진단 및 자동 복구

```python
from scripts.diagnose import diagnose
from scripts.validate import validate

# 검증
issues = validate(Path("파일.hwpx"))
for issue in issues:
    print(f"[{issue.severity}] {issue.message_ko}")

# 자동 복구 (CLI)
# python -m scripts.diagnose 파일.hwpx --fix
```

### 패턴 6: 텍스트·구조 추출

```python
from scripts.extract_text import extract_text
from scripts.extract_structure import extract_structure

# 텍스트 추출 (머리글·바닥글 포함)
text = extract_text("문서.hwpx", include_header_footer=True)

# JSON IR 형태 구조 추출
struct = extract_structure("문서.hwpx")
tables = [p for sec in struct["sections"]
          for p in sec["paragraphs"] if p["type"] == "table"]
```

---

## JSON IR 스키마 요약

`build_from_ir.py`의 입력 형식:

```json
{
  "meta": {"title": "문서 제목", "author": "작성자"},
  "sections": [
    {
      "paragraphs": [
        {
          "type": "paragraph",
          "style": "normal",
          "runs": [
            {"text": "내용", "bold": false, "italic": false}
          ]
        },
        {
          "type": "table",
          "rows": 2, "cols": 3,
          "cells": [
            {"rowAddr": 0, "colAddr": 0, "rowSpan": 1, "colSpan": 2, "text": "병합 셀"}
          ]
        },
        {
          "type": "image",
          "src": "이미지.png",
          "width": 8000, "height": 6000
        }
      ]
    }
  ]
}
```

`style` 값: `"normal"` | `"heading1"` (22pt) | `"heading2"` (16pt) | `"heading3"` (12pt)

---

## References (progressive disclosure)

필요할 때만 로드하세요:

- `references/owpml-structure.md` — HWPX 전체 ZIP·XML 구조
- `references/header-xml.md` — charPr·paraPr·borderFill ID 체계
- `references/section-xml.md` — secPr, 용지 설정, 열 구성
- `references/tables.md` — 표 셀 병합 (cellzone, colSpan, rowSpan)
- `references/images.md` — BinData 등록, binaryItemIDRef, isEmbeded
- `references/headers-footers.md` — masterPage, 머리글·바닥글 XML 구조
- `references/gonmun-format.md` — 정부 공문 규격 (행정업무운영편람 기준)
- `references/namespaces.md` — 네임스페이스 URI 목록
- `references/common-pitfalls.md` — 흔한 실수 및 디버깅

---

## Limitations

다음은 **지원하지 않습니다**:

| 미지원 항목 | 이유 |
|------------|------|
| .hwp (구버전 바이너리) | 바이너리 형식, OLE 구조 |
| 암호화된 HWPX | 복호화 키 없이 파싱 불가 |
| 복잡한 수식 (LaTeX·MathML) | HWPML 수식 렌더러 미구현 |
| 차트, SmartArt, 도형 그룹 | 구조 복잡, 텍스트만 추출 가능 |
| DOCX 표 셀 병합 변환 | docx_to_hwpx.py는 단순 표만 정확 |
| 머리글·바닥글 *생성* | 읽기·치환만 지원 (생성 미구현) |
| 다단 편집 | 단순화하여 1단으로 처리 |
| 글상자, 그리기 개체 | 텍스트 추출 불가, 무시 |
| 색상·음영 서식 세밀 제어 | 굵기·기울임·크기만 지원 |

**정확도 주의**: `page_guard.py` 분량 추정은 A4·10pt·줄간격 160% 기준
휴리스틱으로, 실제 한/글 페이지 수와 다를 수 있습니다.
