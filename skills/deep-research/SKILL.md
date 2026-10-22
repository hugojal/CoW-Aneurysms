---
name: deep-research
description: Project-level literature search for biomedical CFD papers, limited to the last 4 years, reading full texts before extracting parameters. Use when a parameter or claim needs a source.
---

# deep-research (project version)

The built-in `/deep-research` is not installed in this environment, so this skill reproduces the method with the PubMed tools.

1. Load the tools: `ToolSearch` with `select:mcp__98b07bec-a894-41df-bf2c-7153c4de8345__search_articles,...get_article_metadata,...get_full_text_article`.
2. Search with **short queries** (3–6 words) and `date_from 2022/01/01`, `date_to 2026/12/31`. Long natural-language queries are ANDed and return nothing. Check that every result is within 4 years of today.
3. Get metadata for the hits and screen titles. Discard other organs (e.g. aortic aneurysms) and clinical-treatment papers.
4. Read the full text from PMC for any paper a parameter will come from. The abstract is not enough for a number.
5. Record the paper in `docs/04-literature.md` with an ID, the status (✅ full text / 📄 abstract / ❓), and exactly what it is used for.
6. Never cite a paper older than 4 years as a parameter source. Mention it as background only.
7. Say what was NOT found. Do not fill gaps from memory.
