---
name: DoloPlanet__pixel-avatar
description: Write Korean and English prompts to turn a character reference into a compact, large-headed 2D MMORPG pixel avatar with a MapleStory-like feel. Generate an image only when requested.
license: MIT
---

# Pixel Avatar / 픽셀 아바타

Ask for the character name and a reference image when they are missing. A full-body reference is useful for clothing and equipment. If an image is inaccessible or partly cropped, distinguish visible details from unknown details; do not invent a weapon, accessory or costume and present it as observed.

Summarize the visible identity cues: hair silhouette and color, eyes, outfit, equipment and key colors. Preserve them while changing proportions to a compact game avatar. Draft equivalent Korean and English prompts. Use references/prompts.json as an adaptable example, not a record of a generated image. Honor the user's explicit changes to the defaults.

Default framing: one complete standing figure, both eyes visible, a slightly turned frontal view, a large hair-and-head silhouette around 60% of figure height and short limbs. Default output: white 1080×1080 canvas, centered figure around 75% of canvas height, no added scene or interface. Prefer a compact palette, distinct pixel clusters and simple shading over smooth illustration effects.

Prompt writing is the default. For requested image generation, use an available image tool with the user's reference. If pixel processing is available and authorized, a 60×60 working canvas enlarged 18 times with nearest-neighbor sampling gives an exact 1080×1080 output. Do not claim pixel alignment, transparency, exact dimensions or game-ready import support without checking the actual artifact. Report limitations if the tool cannot produce those properties. The guide does not call a paid ArcRouter endpoint.

## 한국어

캐릭터 이름과 이미지를 받아 실제로 보이는 특징을 먼저 정리합니다. 이미지가 없거나 옷·장비가 잘렸다면 필요한 정보를 확인합니다. 같은 특징을 담은 한국어·영어 프롬프트를 만들고 이미지 생성 여부는 별도로 구분합니다.

메이플풍이라는 표현은 큰 머리·짧은 몸의 2D MMORPG 분위기를 설명합니다. 공식 스프라이트와 동일하다거나 게임에 바로 넣을 수 있다고 보장하지 않습니다. 완성 이미지의 픽셀 격자와 크기는 실제 파일을 검사한 경우에만 확정합니다.

See LICENSE and NOTICE for the ArcRouter license and its scope.
