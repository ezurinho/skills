---
name: weekly-token-audit
description: Еженедельный аудит расхода токенов Claude Code — запускается раз в неделю (понедельник 09:00 Kyiv) или вручную. Парсит transcripts, ищет утечки по 5 критериям, пишет осмысленный отчёт на русском, шлёт в Telegram. Использовать когда пользователь говорит «сделай аудит токенов», «что у нас по токенам за неделю», «найди утечки», или при scheduled-запуске.
---

# Weekly Token Audit

Запускается:
- **По cron** — понедельник 09:00 Kyiv в обеих средах (мак + EC2)
- **Вручную** — `/weekly-token-audit` или фразой «сделай аудит токенов»

## Что делать

### Шаг 1. Прогнать парсер и анализатор

Скрипты в `scripts/` рядом с этим skill. Точный путь к плагину
определяется через `PLUGIN_DIR` (обычно `~/Desktop/token-audit-plugin/`
на маке, на проде — путь к клону репо).

```bash
PLUGIN_DIR="${PLUGIN_DIR:-$HOME/Desktop/token-audit-plugin}"
SOURCE="${SOURCE:-local}"  # local | prod

python3 "$PLUGIN_DIR/scripts/parse_transcripts.py" \
    --source "$SOURCE" --days 7
SNAP=$(ls -t "$PLUGIN_DIR/data/snapshots/${SOURCE}-"*.json | head -1)
python3 "$PLUGIN_DIR/scripts/analyze.py" "$SNAP" > /dev/null
ANALYSIS=$(ls -t "$PLUGIN_DIR/data/reports/${SOURCE}-"*-analysis.json | head -1)
cat "$ANALYSIS"
```

Если парсер пустой (нет транскриптов в окне) — отчёт «нет данных за
последние 7 дней», без панических интерпретаций.

### Шаг 2. Прочитать analysis JSON

Структура:
- `totals` — `tokens` (вкл. cache_read), `fresh_tokens_total`
  (cache_creation + output — реальный новый расход)
- `criterion_pareto` — `share_for_80pct` (доля сессий держащих 80%)
- `criterion_cache_hit` — `overall` (0-1, чем выше тем лучше)
- `criterion_subagents.by_type[]` — по каждому subagent: calls,
  total_output_bytes, max_output_bytes, avg_output_bytes
- `criterion_task_output_bloat` — count_above_threshold (порог 50KB),
  median, p90, max output субагентов
- `criterion_daily_anomalies.anomalies[]` — дни с fresh > 2× медианы

### Шаг 3. Интерпретировать каждый критерий

**Pareto.** `share_for_80pct ≤ 0.20` = сильная концентрация (топ-20%
сессий держат 80%). Это **норма для длинных сессий**, не утечка сама
по себе. Утечка — когда **топ-1-2 сессии** жгут больше остальных
вместе. Если `top_count` ≤ 3 при `total_count` > 20 — отдельно
посмотреть top_sessions[].

**Cache-hit.** `overall ≥ 0.95` — норма (Anthropic prompt cache
работает как надо, паузы между сессиями <5 минут). `< 0.85` — флаг
«паузы съедают кэш, перезаписи дороже на ×4». Per-day просадка ниже
средней — отдельный день, не системно.

**Subagents.** Считать каждый subagent_type отдельно. Сравнивать
`avg_output_bytes`:
- < 10KB — норм
- 10-30KB — терпимо
- > 50KB на average — **серьёзный bloat**, этот subagent_type
  возвращает много контента который потом сидит в parent context
  до конца сессии или компакта

**TaskOutput bloat.** `count_above_threshold > 0` — реальная утечка.
Каждый такой большой output (>50KB) **умножается на количество
оставшихся turn'ов в сессии** в parent context. Это самая дорогая
статья из тех что мы видим. Отдельно перечислить какие subagent'ы
это сделали.

**Daily anomalies.** Если `anomalies[]` непустой — упомянуть какой
день и во сколько раз выше медианы. Это сигнал «в этот день что-то
необычное», без выводов «утечка».

### Шаг 4. Сформировать отчёт

Формат — markdown, на русском, средняя длина (40-80 строк). Сохранить в
`$PLUGIN_DIR/data/reports/${SOURCE}-${WEEK}.md` (где WEEK = `YYYY-WNN`).

Структура:

```markdown
# Аудит токенов — {SOURCE}, неделя {WEEK}

## Сводка
- Всего: X токенов (с учётом cache_read)
- Свежий расход (cache_creation + output): Y токенов
- Сессий: N, дней: M
- Cache-hit: Z%
- Срез по моделям: claude-opus-4-7 = ..., и т.д.

## Утечки и аномалии

### {если найдено}
- ⚠ TaskOutput bloat: {N} вызовов выше 50KB. Топ: {103KB от
  general-purpose, 91KB от ...}. Эти выходы остаются в parent
  context и умножают расход на каждом следующем turn'е.
- ⚠ Дневная аномалия: {2026-05-05 был в 2.2× выше медианы
  (4.2M fresh vs 1.9M)}.

### {если ничего критичного}
Утечек по 5 критериям не найдено. Расход равномерный.

## Топ-3 субагента по объёму output
1. general-purpose — 7 вызовов, avg 32KB, max 103KB ← bloat
2. web-researcher — 17 вызовов, avg 22KB, max 38KB
3. claude-code-guide — 8 вызовов, avg 7KB, max 15KB

## Топ-3 сессии
1. {short_id} — X токенов за Y turns ({first_ts} → {last_ts})
2. ...

## Рекомендации
- {если bloat — конкретно: «избегать general-purpose для задач
  возвращающих больше N байт, использовать web-researcher с
  явным лимитом в брифе»}
- {если cache-hit низкий — «работать сериями, не возвращаться
  через 6 часов»}
- {если pareto экстремальный — «топ-сессии стоит разбивать
  компактом раньше»}
```

### Шаг 5. Отправить в Telegram

Если запущено через cron на проде — использовать готовый канал
ara-bot для отправки текстового сообщения. На маке (локальный
запуск) — только сохранить файл, не отправлять (Игорь видит в чате
Antigravity).

Длина сообщения для Telegram — ужать до **топ-3 фактов + ссылка на
файл**:

```
Недельный аудит ({SOURCE}, W{NN}):
1. {главная утечка / самое интересное}
2. {второе}
3. {третье}

Полный отчёт: data/reports/{SOURCE}-{WEEK}.md
```

Если ничего критичного — одно сообщение «Аудит за W{NN}: всё
ровно, утечек не найдено. Свежий расход {X}M токенов, cache-hit
{Z}%».

## Что НЕ делать

- Не паниковать на больших числах `total` — они включают cache_read,
  который дешёвый. Смотреть `fresh_tokens_total`.
- Не считать каждую длинную сессию утечкой — это нормально для
  глубокой работы. Утечка = непропорциональный расход на единицу
  пользы.
- Не перепарсивать transcripts если snapshot за эту неделю уже есть
  и младше 24 часов — переиспользовать.
- Не отправлять в Telegram при ручном запуске на маке (Игорь видит
  результат в чате).

## Failure mode

Если парсер упал — отчёт «парсер сломался: {stderr}», в Telegram
короткое «аудит за W{NN} не запустился, см. logs». Не молчать.
