---
name: swing-radar
description: Use when the user runs /swing-radar or wants Korean swing trading stock recommendations based on technical analysis. Scans KOSPI200+KOSDAQ150, scores by MA alignment, pullback quality, entry signals, and outputs Top 5 with risk profiles to Telegram and Obsidian.
---

# swing-radar v2

KOSPI200 + KOSDAQ150 전체 종목을 기술적 분석 관점에서 스캔하여
스윙 매매 후보 Top 5 종목을 선정하고 손절/목표가와 함께 출력한다.

**v2 변경사항:**
- 일봉 60일 + 주봉 20주 실측 차트 데이터 기반 분석 (추론 → 실측 전환)
- 기술 점수 15점 → 20점 (ADX 추세 강도 + 거래량 확인 항목 추가)
- validator 에이전트 추가 (다중 시간프레임 확인 + 신뢰도 등급 A/B/C)
- ATR 기반 동적 손절 + 등급별 포지션 조절

## 실행 흐름

1. [INIT] 날짜/시각 확인
2. [PARALLEL] sector-analyst + scanner(사전 준비) 동시 스폰
3. [SEQUENTIAL] scanner 본 실행 (sector 결과 반영 + 차트 데이터 조회)
4. [SEQUENTIAL] technician v2 호출 (실측 데이터 기반 채점, 20점 만점)
5. [SEQUENTIAL] validator 호출 (다중 시간프레임 확인 + 신뢰도 등급)
6. [SEQUENTIAL] risk-manager v2 호출 (ATR 손절 + 등급별 포지션)
7. [REPORT] reporter가 텔레그램 + Obsidian 출력
8. [DONE] 완료

## 오케스트레이터 실행 지시

### Phase 1: 초기화

현재 날짜와 시각을 확인한다 (KST).
"Swing Radar v2 스캔을 시작합니다. 예상 소요: 5-7분"을 출력한다.

### Phase 2: 섹터 분석 + 종목 스캔 (병렬)

아래 2개 에이전트를 **단일 메시지에서 동시에** Agent 도구로 스폰한다:

**Agent 1 (sector-analyst):**
- 먼저 `C:/Users/jinwonk/.claude/skills/swing-radar/agents/sector-analyst.md` 파일을 Read 도구로 읽는다.
- 그 다음 `C:/Users/jinwonk/.claude/skills/swing-radar/config/sector-mapping.yaml` 파일을 Read 도구로 읽는다.
- prompt: [sector-analyst.md 전체 내용] + "\n\n## sector-mapping\n" + [sector-mapping.yaml 내용] + "\n\n분석 날짜: {오늘날짜}"
- subagent_type: general-purpose

**Agent 2 (scanner 사전 준비):**
- 이 단계에서 scanner는 sector-analyst 결과가 필요하므로, 대신 뉴스 기반 사전 스캔을 수행한다.
- 먼저 `C:/Users/jinwonk/.claude/skills/swing-radar/agents/scanner.md` 파일을 Read 도구로 읽는다.
- prompt: [scanner.md 전체 내용 중 Step 1~3만] + "\n\n## sector-mapping\n" + [sector-mapping.yaml 내용] + "\n\nsector_data는 아직 없음. sector-mapping의 모든 섹터를 대상으로 키움 API 가격 조회만 먼저 수행하라. Step 4~6는 생략하고 raw price 데이터만 JSON 출력하라.\n\n스캔 날짜: {오늘날짜}"
- subagent_type: general-purpose

2개 모두 완료 후 결과를 수집한다.

### Phase 3: 종목 스캔 + 차트 데이터 조회

Agent 도구로 scanner를 다시 호출한다:
- 먼저 `C:/Users/jinwonk/.claude/skills/swing-radar/agents/scanner.md` 파일을 Read 도구로 읽는다.
- prompt: [scanner.md 전체 내용]
  + "\n\n## sector-mapping\n" + [sector-mapping.yaml 내용]
  + "\n\n## strategy\n" + [strategy.yaml 내용]
  + "\n\n## sector_data\n" + [Phase 2 sector-analyst JSON 결과]
  + "\n\n## raw_prices\n" + [Phase 2 scanner 사전 준비 JSON 결과]
  + "\n\nraw_prices 데이터를 활용하여 Step 4~6를 수행하라. **반드시 Step 4에서 fetch_chart.py를 호출하여 차트 데이터를 조회하라.** --weekly 플래그를 포함하여 주봉 데이터도 함께 조회하라.\n\n스캔 날짜: {오늘날짜}"
- subagent_type: general-purpose

### Phase 4: 기술적 분석 (v2, 20점 만점)

Agent 도구로 technician을 호출한다:
- 먼저 `C:/Users/jinwonk/.claude/skills/swing-radar/agents/technician.md` 파일을 Read 도구로 읽는다.
- prompt: [technician.md 전체 내용]
  + "\n\n## strategy\n" + [strategy.yaml 내용]
  + "\n\n## candidates\n" + [Phase 3 scanner JSON 결과]
  + "\n\n## sector_data\n" + [Phase 2 sector-analyst JSON 결과]
  + "\n\n**candidates의 chart_data를 활용하여 실측 기반으로 채점하라. chart_data가 없는 종목만 fallback 방식을 사용하라.**"
- subagent_type: general-purpose

### Phase 5: 다중 시간프레임 검증 (신규)

Agent 도구로 validator를 호출한다:
- 먼저 `C:/Users/jinwonk/.claude/skills/swing-radar/agents/validator.md` 파일을 Read 도구로 읽는다.
- prompt: [validator.md 전체 내용]
  + "\n\n## strategy\n" + [strategy.yaml 내용]
  + "\n\n## top5\n" + [Phase 4 technician JSON 결과]
  + "\n\n**각 종목의 chart_data.weekly 데이터를 활용하여 주봉 추세를 확인하고 신뢰도 등급을 부여하라.**"
- subagent_type: general-purpose

### Phase 6: 리스크 계산 (v2)

Agent 도구로 risk-manager를 호출한다:
- 먼저 `C:/Users/jinwonk/.claude/skills/swing-radar/agents/risk-manager.md` 파일을 Read 도구로 읽는다.
- prompt: [risk-manager.md 전체 내용]
  + "\n\n## strategy\n" + [strategy.yaml 내용]
  + "\n\n## validated_top5\n" + [Phase 5 validator JSON 결과]
  + "\n\n**chart_data.atr 값을 활용하여 ATR 동적 손절을 계산하라. confidence_grade에 따라 포지션을 조절하라.**"
- subagent_type: general-purpose

### Phase 7: 출력

Agent 도구로 reporter를 호출한다:
- 먼저 `C:/Users/jinwonk/.claude/skills/swing-radar/agents/reporter.md` 파일을 Read 도구로 읽는다.
- prompt: [reporter.md 전체 내용]
  + "\n\n## risk_profiles\n" + [Phase 6 risk-manager JSON 결과]
  + "\n\n## sector_data\n" + [Phase 2 sector-analyst JSON 결과]
  + "\n\ndate: {오늘날짜}\ntime: {현재시각}\ntelegram_chat_id: 7356750469\nelapsed: {소요시간}"
- subagent_type: general-purpose

### Phase 8: 완료

"Swing Radar v2 완료. 텔레그램 전송 및 Obsidian 저장 완료."를 출력한다.

## 투자 면책 조항

이 스킬의 모든 출력은 투자 권유가 아닙니다.
실측 차트 데이터 기반 분석이지만 실시간 시세를 완벽히 반영하지 않습니다.
모든 투자 결정은 본인 책임입니다.
