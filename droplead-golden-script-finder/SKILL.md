---
name: droplead-golden-script-finder
description: Finds script patterns that work in droplead (สินเชื่อรถแลกเงิน) telesales calls, one conversation moment at a time — opening, turning point, objection, commit/closing — plus a response-playbook mode for "ลูกค้าถามอะไรบ่อย ควรตอบยังไง". Judges each agent move by the customer's next reaction, validates direction against call_flow_stage, and exports an executive dashboard. Use when the user has pre-filtered droplead transcripts with a per-call stage label and asks what to say at a given moment, e.g. "หา golden script droplead", "วิเคราะห์ opening", "หาจุดเปลี่ยนใจ", "หาประโยคปิดการขาย". Not for scoring a single call, compliance audits, or call-type filtering.
---

# Droplead Golden Script Finder

หา script pattern จากสายเสนอขาย droplead ทีละ **moment** (ช่วงหนึ่งของบทสนทนา) แล้วตัดสินว่าพูดแบบไหนได้ผล จาก **ปฏิกิริยาถัดไปของลูกค้า** ไม่ได้แบ่งสายทั้งสายเป็นดี/ไม่ดี

สกิลนี้ยืนบน 3 หลัก:
1. **หน่วยวิเคราะห์คือ moment** — เทียบช่วงเปิดสายของทุกสายกันเอง ไม่เทียบทั้งสาย
2. **base-rate มาก่อน** — รู้ก่อนว่าปกติ moment นี้เป็นยังไง ถึงจะบอกได้ว่าอะไรดีกว่าค่าเฉลี่ย
3. **validator อยู่ท้ายสาย และวัดคนละเรื่องกับตัวตัดสิน** — ถ้าตัวยืนยันวัดเรื่องเดียวกับตัวตัดสิน ผลจะยืนยันตัวเองเป็นวงกลม (validity #2)

ผู้เกี่ยวข้องมี 2 คน: `user` คือ analyst ที่รันสกิลและอนุมัติทีละ phase ส่วน `ผู้รับ dashboard` คือผู้บริหาร ต้องอ่านเข้าใจได้โดยไม่ต้องรู้ศัพท์เทคนิค (เกณฑ์ภาษาอยู่ใน `references/brand-config.md`)

## กฎภาษาไทย (ใช้กับทุกข้อความที่สกิลเขียน)

ใช้กับทุกอย่างที่ user หรือผู้บริหารจะอ่าน ทั้งข้อความในแชท ตาราง artifact ตอน pause `run_state.md` รายงาน และ dashboard:
- **ไม่ใช้จุดกลาง "·" คั่นข้อความ** ถ้ามีหลายเรื่องให้ขึ้นบรรทัดใหม่หรือทำเป็น bullet ถ้าในประโยคมีรายการสั้น ๆ 2–3 อย่าง ใช้ "และ" หรือจุลภาคได้ เพราะ "·" ทำให้ข้อความดูต่อกันเป็นก้อนเดียว คนอ่านต้องอ่านซ้ำ
- **เว้นวรรคก่อนและหลังตัวเลขกับคำอังกฤษ** เช่น "ได้ 28 จาก 37 สาย", "ส่งทาง LINE แล้ว"
- **ใช้คำที่ทีมพูดกันจริง** ไม่แปลศัพท์เป็นไทยตรงตัวจนคนอ่านต้องแปลกลับในหัว

รายละเอียดและตารางคำสำหรับ dashboard อยู่ใน `references/brand-config.md` §1–3 ส่วน `scripts/check_dashboard.py` จะตรวจทั้ง "·" และการเว้นวรรคบน dashboard ให้

## ทำไมต้องซอยเป็นก้อนเล็ก

ทุก phase ออก artifact ให้ user ตรวจ แล้วหยุดรอ ถ้า AI ตีความผิดตรงไหน user เห็นทันทีก่อนความผิดจะลามไปก้อนถัดไป ถ้าสรุปก้อนใหญ่ทีเดียว การตีความจะฝังอยู่ในข้อสรุปจนตรวจย้อนไม่ได้ วิธีนี้ได้ผลเมื่อรักษาวินัย 3 ข้อต่อไปนี้ไว้ได้

## วินัย 3 ข้อ

1. **งาน deterministic ให้ข้อมูลกับสคริปต์ทำ** — อ่าน outcome จาก column ตรง ๆ หาช่วงเปิดสายจากตำแหน่ง turn และให้ `scripts/tally.py` นับทุกตัวเลข เพราะ LLM นับในหัวผิดได้แบบดูน่าเชื่อ ส่วน AI ทำแค่งานตีความ คือจัดสไตล์และตัดสิน response
2. **pin เกณฑ์ตัดสินก่อน extract** — เขียน proxy เป็นเช็กลิสต์รูปธรรม ให้ user ยืนยัน แล้วใช้เกณฑ์เดียวนี้ทุกแถว ผลจึงทำซ้ำได้ (reproducible)
3. **ทุกก้อนออก artifact แล้วหยุดรอ** — ใช้ตาราง "กฎการ pause" ด้านล่าง

## Input

งาน deterministic ถูกทำมาแล้วนอกสกิล (BigQuery/pipeline) คือกรอง call type และติด label ต่อสาย สกิลรับ 2 ไฟล์ ซึ่งแยกกันไว้เพื่อคุม context:
- `*_meta.csv` — metadata ทุกสาย ไม่มี transcript
- `*_transcripts.jsonl` — key ด้วย `call_id` transcript ต้องมี speaker label และ turn marker (เช่น `[00:02] Agent: ...`) ไม่อย่างนั้นจะหาประโยค agent คู่กับปฏิกิริยาลูกค้าไม่ได้

| column | บทบาท |
|---|---|
| `call_id` | key เชื่อม meta ↔ transcript (เป็นเบอร์โทร จึงถือว่าเป็น PII) |
| `agent_code` | confounder ที่ต้องเช็กทุกสไตล์ (validity #3) |
| `call_flow_stage` | **validator ตัวเดียว** = สายไปได้ลึกสุดถึงขั้นไหน, moment ลึก (objection/commit) ใช้ column นี้หาสายที่ไปถึงด้วย |
| `interested_group` | label ใช้บรรยาย และช่วยหาสายสำหรับ commit ไม่ใช้เป็น validator (validity #2) |
| `next_action` | commit-signal ของ moment commit |

column ขั้นต่ำ:
- meta = `call_id` + `agent_code` + `call_flow_stage`
- transcript = `call_id` + `transcript`
- ถ้าไม่มี `call_flow_stage` ทำได้แค่ Phase 0–2

## Context budget

transcript ภาษาไทยยาวราว 1,500–2,500 token ต่อสาย ชุดหลายร้อยสายจึงโหลดทั้งหมดไม่ได้
- metadata อ่านได้ทั้งชุด ส่วน transcript อ่านเฉพาะ turn ของ moment กับ turn ถัดไป
- extract ทีละ batch 15–20 สาย → append ลง records และ `[moment]_checked.txt` → ทิ้งข้อความดิบ → ทำ batch ต่อไป (ดู "Checkpoint & resume")
- ทุกตัวเลขมาจาก `scripts/tally.py` ที่อ่าน records file

## References

| ไฟล์ | อ่านเมื่อ |
|---|---|
| `references/moments.md` | เริ่ม moment/mode ใดก็ตาม (Phase 0.2) — วิธีหาช่วง, seed สไตล์, proxy, กับดักเฉพาะ |
| `references/moment-extract-format.md` | ก่อน Phase 1 — schema ของ records ทุก moment |
| `references/validity-checks.md` | ก่อน Phase 2, 3, 4 — กันข้อสรุปผิด (อ้างเป็น "validity #N") |
| `references/compliance-floor.md` | Phase 0.1 และก่อนชู pattern ใดเป็น recommendation |
| `references/report-template.md` | Phase 4 |
| `references/brand-config.md` | Phase 4 — ดีไซน์และเกณฑ์ภาษาของ dashboard |
| `references/dashboard-qa.md` | Phase 4.5 — gate ก่อน present |

## Scripts

- `python3 scripts/meta_profile.py META.csv` — นับจำนวนสาย, `call_id` ซ้ำ, ช่องว่าง และค่า distinct + count ของทุก categorical column ใช้ใน Phase 0.0 และ availability scan
- `python3 scripts/tally.py RECORDS.jsonl [--positive …] [--group …] [--stage-order stage_order.json]` — นับ style × response, positive-rate พร้อม 95% CI, ทิศเทียบสไตล์อื่น (▲▼≈), การกระจุกของ agent, floor coverage, floor gate และ stage depth แล้วเขียนผลลง `tally.json` ถ้า records ยังไม่มี `response` (Phase 1) จะนับแค่สไตล์ / % / agent / floor
- `python3 scripts/todo.py META.csv CHECKED.txt [--where …]` — บอกว่าสายไหนยังไม่ได้อ่าน ใช้ตอน resume
- `python3 scripts/check_dashboard.py tally.json dashboard.html` — ตรวจว่าทุก "X จาก N" บน dashboard มีที่มาใน tally, % ตรงกับ count และไม่มีอักษรไทยติดตัวเลขหรืออังกฤษ

ทุกไฟล์เขียนด้วย stdlib ล้วน รันด้วย python3 ได้เลย

## Checkpoint & resume

แชทหลุดได้ทุกเมื่อ (เครื่องค้าง, เน็ตบริษัทบล็อก, หมดโควตา) ฉะนั้นทุกอย่างที่ต้องใช้ทำงานต่อต้องอยู่ในไฟล์ ไม่ใช่อยู่แค่ในแชท

**1 รอบวิเคราะห์ = 1 โฟลเดอร์** `droplead_run_YYYYMMDD-HHMM/` วางข้าง meta โดยใช้เวลาที่เริ่ม Phase 0 (เลขเรียงตามเวลาได้ และไม่มี `:` เพราะ Windows ใช้ในชื่อไฟล์ไม่ได้)
- ข้อมูลชุดใหม่ หรือ user ขอเริ่มใหม่ → สร้างโฟลเดอร์ใหม่ โฟลเดอร์เก่าไม่แตะ
- `/add-moment` กับข้อมูลชุดเดิม → ใช้โฟลเดอร์เดิม เพราะ stage order, floor tag และ dashboard ใช้ร่วมกัน
- บรรทัดแรกของ `run_state.md` คือ `สถานะ: กำลังทำ` หรือ `สถานะ: เสร็จ` (เปลี่ยนเป็นเสร็จหลัง export) บรรทัดถัดมาคือไฟล์ข้อมูลที่ใช้ (ชื่อ meta/transcript + จำนวนสาย)

| ไฟล์ | เขียนเมื่อ | เก็บอะไร |
|---|---|---|
| `run_state.md` | ทุกจุด pause: ก่อนถาม user และหลัง user ตอบ | progress checklist, brief/KPI, column roles, floor ที่ใช้, moment ที่ทำอยู่, proxy checklist ที่ user ยืนยัน, รายการสไตล์, การตัดสินใจและคำตอบของ user แบบคำต่อคำ |
| `stage_order.json` | Phase 0 | ลำดับ stage |
| `[moment]_records.jsonl` | ทุก batch | moment ที่เจอ |
| `[moment]_checked.txt` | ทุก batch | `call_id` ทุกสายที่อ่านจบ บรรทัดละ 1 ค่า รวมสายที่ไม่เจอ moment ด้วย |
| `[moment]_tally.json` | ทุกครั้งที่รัน tally | ตัวเลขทั้งหมด |

ลำดับการเขียนในแต่ละ batch: append records ก่อน แล้วค่อย append checked ถ้าหลุดกลางทาง สายนั้นจะยังไม่อยู่ใน checked และจะถูกอ่านใหม่ แต่ก่อน append ให้ลบแถว records ของ `call_id` ที่ซ้ำออกก่อน

**Resume:** ทุกครั้งที่สกิลเริ่มทำงาน หรือเมื่อ user พิมพ์ `/resume` ให้หาโฟลเดอร์ `droplead_run_*` ที่ `run_state.md` บรรทัดแรกยังเป็น `สถานะ: กำลังทำ`
- ไม่เจอ → เริ่มรอบใหม่
- เจอ 1 โฟลเดอร์ → ถาม user ว่าจะทำต่อ หรือเริ่มรอบใหม่
- เจอหลายโฟลเดอร์ → แสดงรายการ (เวลา, ไฟล์ข้อมูล, phase ล่าสุด) ให้ user เลือก

พอได้โฟลเดอร์แล้ว:
1. อ่าน `run_state.md` แล้วสรุปให้ user ว่าหยุดอยู่ที่ phase ไหนของ moment ไหน และตัดสินอะไรไปแล้วบ้าง
2. ถ้าหยุดกลาง extract ให้รัน `python3 scripts/todo.py META.csv [moment]_checked.txt [--where …]` เพื่อดูสายที่เหลือ
3. ทำต่อจากจุดนั้นด้วยเกณฑ์เดิมใน `run_state.md` โดยไม่ต้องถามสิ่งที่ user ยืนยันไปแล้วซ้ำ ใช้เกณฑ์เดิมเพราะถ้าเปลี่ยนกลางทาง แถวก่อนและหลังหลุดจะตัดสินคนละแบบกัน

## Progress checklist

ก๊อปไว้ใน `run_state.md` และในคำตอบแรกของแต่ละ moment แล้วติ๊กทีละข้อ:
```
Moment: ____
- [ ] 0 brief + column roles + stage order + moment ที่จะทำ → user ยืนยัน
- [ ] 1 locate + base-rate inventory + floor coverage → user ยืนยัน
- [ ] 2.0 proxy checklist → user ยืนยัน
- [ ] 2.1–2.2 records + tally → user ยืนยัน
- [ ] 3 validation + reverse causation + compliance gate → user ยืนยัน
- [ ] 4 report + dashboard → 4.5 QA ผ่าน → user พิมพ์ "อนุมัติ"
```

---

## Phase 0 — Brief & Concept Agenda

ถามทีละข้อ ไม่เทคำถามทั้งหมดรวดเดียว

### 0.0 Confirm input
รัน `meta_profile.py` กับ meta แล้วอ่าน transcript 1–2 บรรทัด
- ยืนยัน column map, จำนวนสาย และรูปแบบ speaker/turn ของ transcript
- QA เบา ๆ: transcript ว่าง, `call_id` ซ้ำ, label ผิดรูป → แจ้ง user และตัดออกแบบบอกจำนวนชัดเจน
- **จัด role ทุก column** เป็น key / validator / confounder / supplementary / ignore column ที่หน้าตาเหมือน confounder (lead source, แคมเปญ, ทีม, ช่วงเวลาโทร) ให้เสนอ role พร้อมเหตุผลแล้วให้ user ตัดสิน เพราะถ้าจัดเป็น supplementary ไปเงียบ ๆ จะพลาดตัวที่ต้องคุม
- **ใช้ค่าจริงของทุก categorical column** จาก `meta_profile.py` ห้ามใช้ค่าที่จำมาจากรอบก่อน เช่น `interested_group` อาจมีค่า "สนใจ แต่ติดเงื่อนไข" ซึ่งวัด eligibility ไม่ได้วัดความสนใจ
- **ทำ stage order กับ user** → เขียนเป็น `stage_order.json` ให้ขั้นที่เป็นความลึกได้เลขลำดับ และให้ค่าที่เป็น **ผลจบสาย** (เช่น "ปฏิเสธ") ได้ `null` เพราะถ้าเอา "ปฏิเสธ" ไปต่อท้ายลำดับ สายที่ถูกปฏิเสธจะถูกนับว่าไปลึกที่สุด ถ้าสัดส่วนสาย `null` สูงมาก ให้บอก user ว่า validator จะอ่อนลง และถามว่ามี column ที่บอกขั้นที่ไปถึงก่อนโดนปฏิเสธไหม

บันทึก: `column_roles`, `category_value_sets`, `stage_order.json`, `total_calls`

### 0.1 Business brief
> "เล่า business context ให้หน่อยครับ — ลูกค้ากลุ่มไหน / agent ขายอะไร / ทำไมลูกค้าต้องการ / โทรหากันยังไง และธุรกิจวัดความสำเร็จของสายประเภทนี้จากอะไร"

ขอแค่ปลายทางกับโดเมน สิ่งที่ยังไม่ถามคือ "สายดีต้องทำ X" เพราะ X คือสิ่งที่สกิลต้องค้นหาเอง ถ้าได้คำตอบมาก่อน การค้นจะเอนตามคำตอบนั้น

ถามคำที่ทีมใช้จริงด้วย เช่น เรียกพนักงานโทรว่า "เจ้าหน้าที่" / "agent" / "TSR" แล้วจดลง `run_state.md` เพื่อให้ dashboard ใช้คำเดียวกับที่ผู้บริหารคุ้น (`brand-config.md` §2)

โหลด `references/compliance-floor.md` → ตั้ง `compliance_floor` (ค่าตั้งต้นคือ F1 ขอบันทึกการสนทนา และ F2 ถามความสะดวก) แล้วถาม user ว่ามี must-do อื่นที่ต้องเพิ่มไหม

### 0.2 Concept agenda
อ่าน `references/moments.md` แล้วเสนอ moment ที่จะทำ ค่าเริ่มต้นคือ **opening** เพราะมีทุกสายและหาช่วงง่ายที่สุด ทำทีละ moment เสมอ

ถ้า user ขอหลาย moment หรือขอ "ทั้งหมด" ให้ทำ **availability scan** ก่อน โดยใช้ count ของ `call_flow_stage`/`next_action` จาก `meta_profile.py` ดูว่าแต่ละ moment มีกี่สาย แล้วเสนอลำดับตาม signal/effort และเตือน moment ที่ n ต่ำ (หลังแตกกลุ่มแล้วเหลือกลุ่มละน้อยกว่า ~15) ว่าจะได้แค่ผลเชิงทิศ ทำก่อนลงแรงอ่าน transcript

### 0.3 สรุปรอ confirm
ทวน brief, KPI, validator (กำกับว่าเป็น intent ไม่ใช่เงินจริง), stage order, และ moment ที่จะทำ

---

## Phase 1 — Locate Moment & Base-rate

### 1.0 หาช่วงของ moment
วิธีหาช่วงต่างกันไปตาม moment ดูใน `moments.md` สำหรับ opening ใช้ตำแหน่ง turn แรก ๆ (T1–3) ของทุกสาย โดยไม่ filter ด้วย stage

### 1.1 Base-rate inventory
จัดกลุ่ม move ที่ agent ใช้ใน moment นี้ออกเป็นสไตล์ โดยตั้งต้นจาก seed ใน `moments.md` แล้วปรับตามที่เจอจริง จากนั้นเขียน records ตาม schema (1 แถวต่อ 1 moment) ตอนนี้ยังไม่ต้องใส่ `response` เพราะเกณฑ์จะ pin ใน Phase 2.0 แล้วรัน `tally.py` เพื่อนับ ซึ่งจะเข้าโหมด inventory เอง
```bash
python3 scripts/tally.py opening_records.jsonl --out opening_inventory.json
```

**artifact:** ตาราง สไตล์ / จำนวน / % / call_id ตัวอย่าง

**floor ไม่ใช่สไตล์:** สิ่งที่ QA บังคับทำ ได้แก่ ขอบันทึก (F1), ถามความสะดวก (F2) และคำทักทายมาตรฐาน ("ขออนุญาตเรียนสายคุณ…", แนะนำตัว) ไม่ใช่ทางเลือกของ agent ให้จัดสไตล์จาก **move เนื้อหาแรกที่ตามมาหลังพิธีเปิด** ส่วน F1/F2 ให้ tag แยกลง `floor_F1`/`floor_F2` ตั้งแต่ตอนอ่านครั้งนี้ (เกณฑ์อยู่ใน `compliance-floor.md`) ให้ user ยืนยันเกณฑ์ F1/F2 ก่อน tag

**artifact:** floor coverage จาก tally (% ที่ทำ พร้อมรายการสายที่ข้าม) ถ้าเกือบทุกสายทำ floor จะไม่ใช่ตัวแยก แต่ถ้าบางสายข้าม ให้จดไว้ เพราะต้องตรวจละเอียดใน Phase 3.3

---

## Phase 2 — Per-moment Mining

### 2.0 Pin proxy
เขียนเกณฑ์ตัดสิน `response` เป็นเช็กลิสต์รูปธรรม ใช้ checklist ของ moment นั้นจาก `moments.md` เป็นตัวตั้งต้น (opening = positive/neutral/negative, commit = strong/medium/weak/none) ให้ user ปรับหรือยืนยัน แล้วใช้เกณฑ์เดียวนี้ทุกแถว

### 2.1 Extract → records
เติม `response` กับ verbatim ลงใน records ชุดเดิมตาม schema ใน `moment-extract-format.md` ให้ verbatim เป็นคำพูดเป๊ะพร้อมเลข turn เพราะ transcript มาจาก STT ถ้าคำคลุมเครือหรือเป็นจุดชี้ขาดให้ mark ⚠️ ส่วน field จาก meta ให้ copy ตรง ๆ

### 2.2 นับด้วย tally
```bash
python3 scripts/tally.py opening_records.jsonl --stage-order stage_order.json --out opening_tally.json
```
**artifact:** ตาราง records (ให้ audit ว่าแต่ละแถวตัดสินยังไง) + ตาราง style × response จาก tally ซึ่งมี:
- positive-rate พร้อม 95% CI และ `positive_rows` (เลขแถวใน records ที่ใช้อ้างอิงได้)
- `direction` — ▲/▼ เฉพาะเมื่อ CI ของผลต่างไม่คร่อม 0 ถ้าคร่อม 0 จะได้ ≈ ซึ่งเป็นแค่ "ข้อสังเกต"
- `confounder_flag` (agent ≤ 3 คน หรือคนเดียวเกิน 50%) และ `small_n_flag` (n < 15) ความหมายและวิธีเขียนดู validity #1 และ #3

---

## Phase 3 — Directional Validation

อ่าน `validity-checks.md` ทั้งไฟล์ก่อนเริ่ม

### 3.1 ทิศด้วย stage depth
เทียบ `mean_depth` และ `stage_counts` ของแต่ละสไตล์กับ `mean_depth` ของทั้ง slice ใน tally ดูว่าสไตล์ที่ positive-rate สูงไปถึง stage ลึกกว่าด้วยไหม ผลนี้เป็นหลักฐานเชิงทิศ ยังไม่ใช่เหตุ-ผล
- `interested_group` ไม่ใช้ยืนยัน (validity #2) ถ้าจะอ้างว่าเป็น "coarsen ของ stage" ให้ cross-tab ดูก่อน แต่ข้อสรุปเรื่องวงกลมยังเหมือนเดิม
- moment ลึก: ตอนหาสายเรา filter ด้วย stage ไปแล้ว ช่วงค่าของ validator จึงแคบ และ commit เกิดท้ายสาย stage อาจถูกบันทึกเพราะการปิดนั้นเอง ให้รายงานว่า validator ของ moment ลึกอ่อนกว่าของ opening

### 3.2 Reverse causation (validity #6)
ถามว่า "ถ้าลูกค้าพร้อมอยู่แล้ว ผลนี้จะเกิดเองไหม ไม่ว่า agent พูดแบบไหน" ถ้าใช่ให้ flag และยก matched-pair เป็นตัวอย่างชี้ทิศ

### 3.3 Compliance gate
ดู `floor_gate` ใน tally (style × floor × positive-rate) ถ้าสไตล์ที่ดูดีได้ผลดีจากกลุ่มที่ข้าม F1/F2 ให้ขึ้นเป็น "ข้อสังเกตส่งต่อทีม compliance" และไม่ใช้เป็น script (ถ้อยคำอยู่ใน `compliance-floor.md`) ให้ทำแบบนี้แทนการลบทิ้ง เพราะ trade-off ระหว่างกฎกับ response เป็นข้อมูลที่ compliance ควรรู้ แต่คนตัดสินต้องเป็นเจ้าของกฎ ไม่ใช่สกิล

**artifact:** ผล validation + ข้อจำกัด + ผล gate

---

## Phase 4 — Synthesis & Export

สร้างหลัง user อนุมัติ Phase 3 แล้ว อ่าน `report-template.md` กับ `brand-config.md` ก่อน
- MD report + HTML dashboard หลายหน้า โดย 1 moment = 1 หน้าขึ้นไป ทุกตัวเลขเอามาจาก `*_tally.json`
- ทุกข้อความที่พูดถึง "สำเร็จ" ต้องกำกับว่าวัดจากปฏิกิริยาในบทสนทนา ไม่ใช่ยอดปิดจริง (validity #5) สำหรับ commit ให้กำกับว่า "รับปากในสาย ไม่ใช่สมัครจริง" (validity #5b)
- **ความรู้ธุรกิจที่ user เสริมกลางทาง** (เช่น "ติดบูโร → เสนอแสนทันใจ") ใช้เป็น action ได้ แต่ให้ติดป้าย "(แนวทางจากฝั่งธุรกิจ)" และบอกว่าไม่ได้สรุปจากข้อมูลชุดนี้ ใช้กรอบ "ลองแล้ววัดผล" ถ้าขัดกับสิ่งที่ข้อมูลบอก ให้ปรับถ้อยคำฝั่งข้อมูลไม่ให้ขัดกันเอง

**Phase 4.5 — Dashboard QA** (บังคับ ทำหลัง build ก่อน present): ทำตาม `dashboard-qa.md` ทั้ง A (สคริปต์) B (9 ข้อ) และ C (4 ข้อ) แล้วรายงานสั้น ๆ ว่า "ตรวจ N จุด แก้ M จุด" ถ้าแก้ตัวเลขหรือป้ายใด ต้องรัน A ซ้ำ

response-playbook: จัด section ตาม **ชนิดคำถามลูกค้า** ในรูป "ลูกค้าถาม X → ตอบแบบ Y ได้ผลที่สุด" พร้อม verbatim

---

## กฎการ pause

| จุด | artifact ที่ต้องแสดงก่อนไปต่อ |
|---|---|
| 0 → 1 | brief + column roles + stage order + moment |
| 1 → 2 | base-rate inventory + floor coverage |
| ก่อน extract | proxy checklist |
| 2 → 3 | records + tally (style × response, agent, CI) |
| 3 → 4 | validation + ข้อจำกัด + compliance gate |
| หลัง build | ผล dashboard QA A + B + C |
| 4 → export | รอ user พิมพ์ "อนุมัติ" / "approve" |

ทุกจุด pause ให้อัปเดต `run_state.md` ก่อนส่งข้อความ

รูปแบบ: `✅ Phase [N] เสร็จ — [สรุป 1 บรรทัด] | พิมพ์ [next] เพื่อไปต่อ`

## คำสั่งในแชท

| คำสั่ง | ผล |
|---|---|
| `/add-moment opening\|turning\|objection\|commit` | เริ่ม moment ใหม่ด้วยโครง Phase 1–4 และวิธีเฉพาะใน `moments.md` |
| `/response-playbook` | เข้า mode response (แกนพลิก) — `moments.md` §response |
| `/restyle [เกณฑ์]` | จัดสไตล์ใหม่ใน records แล้วรัน tally ซ้ำ ไม่ต้องอ่าน transcript ใหม่ถ้า field พอ |
| `/evidence [สไตล์]` | ดึง verbatim ของสไตล์นั้นจาก records |
| `/debate [สไตล์]` | แสดง 2 ฝั่งพร้อม evidence |
| `/status` | แสดง progress checklist จาก `run_state.md` |
| `/resume` | ทำต่อจากที่หลุด (ดู "Checkpoint & resume") |
| `/redo-phase [N]` | ทำ Phase N ซ้ำ |
