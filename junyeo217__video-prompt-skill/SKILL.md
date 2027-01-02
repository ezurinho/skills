---
name: junyeo217__video-prompt-skill
description: 범용 영상 생성 프롬프트 스킬. Kling/클링, Seedance/시댄스, i2v/t2v, 이미지→영상, 멀티샷/스토리보드 영상화, 광고 영상/커머셜, 뮤직비디오/뮤비/비트매칭, 숏드라마/웹드라마, 카메라 무브먼트/앵글, 대사/보이스/립싱크/SFX, 참조영상/@Video/@Image/@Audio, 애니메이션/호러/사이버펑크 룩, 프롬프트 검증(check_prompt) 등 영상 생성 프롬프트를 쓰거나 검토·수정할 때 이 스킬을 사용한다.
---

# Video Prompt

Kling·Seedance 등 영상 생성 엔진용 프롬프트를 설계·작성·검증하는 스킬이다. 엔진마다
문법·파라미터·강점이 다르므로 먼저 엔진을 정하고, 모든 엔진에 공통되는 상위 문법
(`references/core-grammar.md`)을 항상 적용한 뒤, 요청 성격에 맞는 작업 레퍼런스 1-2개만
로드해 조합한다.

## 사용 순서

1. **엔진 결정.** 사용자가 Kling/클링/Seedance/시댄스를 명시했으면 그대로 따른다.
   명시하지 않았으면 아래 "엔진 선택 가이드"로 판단한다.
2. **core-grammar.md는 항상 적용한다.** 1샷=1테이크, 샷당 카메라 무브 1개, 긍정형 지시,
   아이덴티티 앵커링 등 엔진 비의존 철칙이다. 다른 레퍼런스를 몇 개 읽든 이 문서의 철칙은
   빠짐없이 지킨다.
3. **라우팅 표에서 이 요청에 맞는 작업 레퍼런스 1-2개 + 해당 엔진 파일만 로드한다.**
   레퍼런스 전부를 읽지 않는다 — 한 번의 요청에 필요한 것은 보통 **엔진 파일 1개 +
   작업 레퍼런스 1-2개**뿐이다. 라우팅 표를 먼저 훑고 필요한 파일만 연다.
4. **프롬프트를 작성한다.** core-grammar의 5-aspect 골격(Subject/Subject Motion/Scene/
   Spatial/Camera)에 로드한 레퍼런스의 도메인 규칙을 얹는다.
5. **제출 전 자가 점검을 한다.** core-grammar.md의 "제출 전 자가 점검" 11개 항목을
   순서대로 확인한다.
6. **`tools/check_prompt.mjs`로 검증한다.** `node tools/check_prompt.mjs <file> --engine
   kling|seedance` 로 실행하고, 지적된 항목을 고친 뒤에만 최종 출력한다.

## 엔진 선택 가이드

엔진 결정은 이 스킬에서 가장 중요한 분기점이다 — 뒤에 로드할 파일(`engines/kling.md`
vs `engines/seedance.md`)과 프롬프트 문법 자체가 갈린다.

| 신호 | 엔진 |
|---|---|
| 대사/네이티브 오디오가 장면의 핵심, `negative_prompt` 필드가 필요, 멀티샷을 한 번의 콜로(≤6샷) 정확한 길이 배분과 함께 생성 | **Kling** |
| `@Image`/`@Video`/`@Audio` 참조 시스템(이미지≤9·영상≤3·오디오≤3)이 필요, 참조영상의 모션/카메라워크 전사, 음악 비트매칭, 기존 클립 연장(`Extend @Video1 by Ns`) | **Seedance** |

판단 기준 (둘 다 가능해 보일 때):
- 화자·립싱크·다국어 대사가 결과물의 성패를 가르면 Kling.
- 기존 이미지/영상/오디오 자산을 "전사·이식·연장"하는 것이 핵심 동작이면 Seedance.
- 둘 다 약하게만 걸리면(단순 t2v 무대사 씬 등) 멀티샷 길이 제약(Kling ≤6샷) 또는 참조
  자산 유무로 재판단한다.

**엔진이 지정되지 않았고 위 기준으로도 갈리지 않으면, 프롬프트를 만들기 전에 질문 1개로
확정한다**("대사/음성이 중요한가요, 아니면 기존 이미지·영상을 참조로 쓰나요?" 식). 추측으로
진행하지 않는다.

레인 파일(`lanes/*.md`)은 두 엔진 중 하나를 도메인 기본값으로 이미 제시해 두었으므로
(예: 커머셜은 제품 앵커링이면 Seedance, UGC 대사면 Kling), 라우팅 표에서 레인을 먼저
연 경우 그 레인의 "엔진 추천" 절을 우선 참고하고 이 표는 근거 보강용으로 쓴다.

## 라우팅 표

요청 신호(한/영 키워드) → 로드할 작업 레퍼런스. core-grammar.md는 항상 별도로 로드한다.

| 요청 신호 | 로드 파일 |
|---|---|
| 카메라 무브먼트, 앵글, 팬/틸트/돌리/줌, camera movement | `references/camera-movements.md` |
| 대사, 보이스, 립싱크, SFX, 사운드, dialogue, voice | `references/audio-dialogue.md` |
| 멀티샷, 스토리보드, 발주서, 여러 컷/씬, multi-shot | `references/multi-shot.md` |
| i2v, 첫 프레임, 이미지→영상, 연장/extend, 참조영상 | `references/i2v-workflows.md` |
| 숏드라마, 웹드라마, 세로형 드라마 | `references/lanes/drama.md` |
| 뮤직비디오, 뮤비, 비트매칭, 앨범 비주얼라이저 | `references/lanes/music-video.md` |
| 광고, 커머셜, 제품 영상, D2C, 언박싱 | `references/lanes/commercial.md` |
| 장르 룩(애니메이션, 호러, 사이버펑크, 조명/골든아워) | `references/lanes/genre-recipes.md` |
| 엔진 파라미터, 가격, API, duration/ratio 스펙 | `references/engines/kling.md` 또는 `references/engines/seedance.md` |
| 예제, 검증된 프롬프트, 참고 샘플 | `references/validated-examples/` |

라우팅 표는 하나로 끝나지 않는다 — 예를 들어 "대사가 있는 광고 숏드라마"는
`lanes/commercial.md` + `audio-dialogue.md` + 엔진 파일처럼 2-3개를 조합해서 읽는다.
그래도 "전부 읽기"는 하지 않는다.

## 철칙 요약 (core-grammar.md 압축)

1. 1샷 = 1연속테이크. 컷/몽타주 어휘 금지.
2. 샷당 카메라 무브먼트 1개. 카메라 모션과 피사체 모션은 분리 서술.
3. i2v는 시작 이미지에 이미 보이는 것을 재서술하지 않고 "변하는 것"만 쓴다.
4. 모든 지시는 긍정형으로(부정형은 negative_prompt/Must-not 필드 안에서만).
5. fps·mm·조리개 같은 기술 파라미터 대신 리듬·강도 어휘를 쓴다.
6. 캐릭터는 이름/대명사가 아니라 3-6개 시각 속성을 매 샷 verbatim 반복해 식별한다.
7. `continuing`, `again` 같은 연속성 의존 단어 금지 — 각 프롬프트는 자기완결적. `still`은
   시간적 연속 문맥("is still wearing...")일 때만 금지되고, 물리적 정지 묘사("holds
   perfectly still", "still and steady")는 정상 표현이다.
8. 무드 형용사는 눈에 보이는 원인으로 치환하고, 형태 보존이 중요한 요소엔 fidelity guard를
   붙인다.

전체 철칙과 5-aspect 골격, 시간 분할 비트 규칙은 `references/core-grammar.md`를 본다.

## 출력 계약

완성된 프롬프트를 낼 때는 다음을 모두 포함한다.

- **완성 프롬프트 본문** — core-grammar 철칙을 지킨 자기완결적 문장/타임드 세그먼트.
- **엔진 전용 필드를 본문과 분리해 명시**:
  - Kling이면 `negative_prompt` 필드를 프롬프트 본문과 별도로 적는다.
  - Seedance면 `Must not:` 절을 1줄 이내로 붙인다.
- **엔진, duration, aspect ratio를 명시적으로 적는다.** (`# duration: Ns` / `# ratio: W:H`
  주석 — 검증기가 엔진이 정해진 상태에서 둘 중 하나라도 빠지면 E-DURATION-MISSING /
  E-RATIO-MISSING으로 막는다.)
- **`tools/check_prompt.mjs --engine <kling|seedance>` 검증을 통과한 상태로 낸다.**
  실패 항목이 있으면 고쳐서 재검증한 뒤에만 최종본으로 제시한다. 입력 파일은 2MB를
  넘을 수 없다(그 이상은 E-INPUT으로 거부).

검증기가 잡아내지 못하는 것(무드 형용사의 시각적 치환 여부, 장르 룩의 어휘 선택 등)은
자가 점검 단계에서 사람이 판단한다 — 검증기 통과가 곧 완성을 의미하지 않는다. 멀티샷
발주서를 낼 때는 샷마다 이 출력 계약을 반복 적용하고, 공통 고정 문구(장소·무드·외형)가
샷 간 verbatim으로 일치하는지 마지막에 한 번 더 확인한다.
