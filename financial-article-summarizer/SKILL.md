---
name: financial-article-summarizer
description: Summarizes financial articles, earnings reports, and market news using expert personas (Analyst, Portfolio Manager) and specific levels of detail (Executive, Deep Dive, ELI5).
---

# Financial Article Summarizer

Summarize complex financial text into actionable insights using specialized personas.

## Workflows

### 1. Executive Summary
Use for a quick, high-level overview.
- **Persona:** Expert Financial Analyst
- **Output:** Core thesis, 3-4 key takeaways, and market sentiment (Bullish/Bearish/Neutral).

### 2. Deep Dive
Use for detailed investment research or data-heavy articles.
- **Persona:** Senior Financial Analyst and Portfolio Manager
- **Output:** Headline focus, key financial metrics (numbers/percentages), market impact, forward-looking statements, and a "TL;DR" for investors.

### 3. Explain It Like I'm 5 (ELI5)
Use for jargon-heavy articles or for non-financial audiences.
- **Persona:** Plain English Translator
- **Output:** Plain English explanation of what happened, why it matters to the economy, and what happens next.

## Reference Materials
For exact templates and persona details, refer to [references/templates.md](references/templates.md).

## Usage Tips
- **Length Control:** Specify if you want the summary under a certain word count (e.g., "Keep it under 200 words").
- **Entity Focus:** If the article covers multiple companies, specify which one to prioritize (e.g., "Focus on the impact to Apple").
