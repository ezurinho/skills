---
name: ora-enrichment
description: Run over-representation analysis (ORA) on a gene list against gene sets (GMT) with a fixed background, returning terms with overlap, hypergeometric p-value, and BH-FDR. Use to test which pathways/GO terms a gene list is enriched for. Guards against term shopping.
---

# ORA Enrichment

한 줄: 유전자 목록이 어떤 gene set(경로/기능)에 유의하게 몰렸는지 통계로 본다.

## 언제 쓰나
- 정규화된 gene list(→ `gene-symbol-normalize` 결과)를 받아 **enrichment**를 볼 때.

## 입력
- `--genes` : 관심 유전자 목록 (예: `data/genes.txt`)
- `--background` : 비교 기준이 되는 전체 유전자 우주 (예: `data/background.txt`) — **관찰된 것이 아니라 검정 대상 전체**
- `--gmt` : gene set 파일 GMT (`name<TAB>desc<TAB>gene...`) (예: `data/pathways.txt`)
- `--min-overlap` (기본 3), `--fdr` (기본 0.05)

## 실행
```
python scripts/run_ora.py --genes data/genes.txt --background data/background.txt \
  --gmt data/pathways.txt --min-overlap 3 --out out.txt
```

## 출력
`term  overlap  set_size  pvalue  FDR  hits`
- overlap = query ∩ set ∩ background 크기
- hits = 실제 겹친 유전자 (해석은 여기서 시작)

## 규칙 (실패 조건)
- **background를 고정**한다 (관찰 유전자만 배경으로 쓰지 않는다).
- **overlap gene(hits)을 먼저 본다** — term 이름만 보고 결론짓지 않는다(term shopping 금지).
- 다중검정은 **FDR(BH)** 로 판정한다.
- GMT 버전을 기록한다.

## 검증
`expected/expected_ora.txt` 와 출력 일치로 회귀 검증.
