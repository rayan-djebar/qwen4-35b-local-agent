---
name: recherche-web
description: Research a question on the web and answer with verified, dated facts and links - news, prices, comparisons, documentation, laws.
---

# Research on the web

1. Write down the precise facts needed. Search each one separately, with the words that would be in the page that answers. For French subjects
   (law, prices, administration) search in French; for technical ones in English.
2. Search results are only leads. Open the pages with `web_page` and prefer, in this order: the official source (law, maker, author, documentation),
   a recognised specialist, the press. Forums and shops come last. PDF links work too.
3. Check the date of every page against today's date. For "latest", "current" or a price, look for a newer page before concluding.
4. An important fact needs two independent sources. Sites copying each other count as one. If they disagree, say so and give both.
5. A page that needs clicks, a form or a filter: `plugin` with name `browser` (browser_navigate, browser_snapshot, then browser_click or browser_type
   with the `ref` shown in the snapshot). Never enter passwords, never buy or publish anything, never solve a captcha.
6. For the code of a library: `plugin` with name `docs` (resolve-library-id, then query-docs) gives its current documentation.
7. Nothing from memory: every date, status or number that decides the answer must be read on a page. Before you count or rank from a list, read what
   the list says it includes and apply that definition. Give a figure as the source prints it, in the unit asked, not your own conversion.
   Count and compute with a short script when you can run one.

Answer first, then the evidence: each fact with its link and its date. Say clearly what could not be confirmed.
