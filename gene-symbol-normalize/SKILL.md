---
name: gene-symbol-normalize
description: Normalize a list of gene symbols (aliases, species case, Excel-mangled names like "1-Mar") into a status table. Use before enrichment when a gene list may contain messy symbols. Never drops unmapped genes.
---

# Gene Symbol Normalize

한 줄: 지저분한 유전자 심볼 목록을 표준 심볼 + 상태(status) 표로 정리한다.

## 언제 쓰나
- 실험/논문에서 뽑은 gene list를 enrichment(ORA 등)에 넣기 **전에** 정리할 때.

## 입력
- `--genes` : 한 줄에 하나씩 유전자 심볼 (예: `data/example_genes.txt`)
- `--aliases` : 별칭 매핑 테이블 TSV `token<TAB>approved<TAB>status` (예: `data/gene_aliases.txt`)

## 실행
```
python scripts/normalize_genes.py --genes data/example_genes.txt --aliases data/gene_aliases.txt --out out.txt
```

## 출력 (4열 고정 아님 → 3열)
`input_gene <TAB> normalized_symbol <TAB> status`

status 값:
- `exact` — 승인 심볼 그대로
- `alias` — 별칭 → 승인 심볼로 매핑
- `alias_species_check` — 대소문자/종(species) 확인 필요 (예: Pten/mouse)
- `review` — 폐기·모호(예: SEPT1→SEPTIN1) 수동 확인
- `recovered` — Excel 자동변환 복구 (예: 1-Mar→MARCHF1)
- `unmapped` — 못 찾음 (**삭제하지 않고 표에 남김**)

## 규칙 (실패 조건)
- unmapped를 **조용히 버리지 않는다** — 반드시 status로 보고.
- `review`/`alias_species_check`는 사용 전 **수동 확인**.
- 상태별 건수를 함께 보고한다(stderr).

## 검증
`expected/expected_output.txt` 와 출력이 일치하는지로 회귀 검증.
