---
name: documents-pdf
description: Make a professional, well laid out PDF - report, homework, course sheet, CV, letter, invoice, flyer. Read it before using make_pdf.
---

# Professional PDF documents

`make_pdf(source, output)` prints a Markdown or HTML file on A4 pages, then shows you the pages. Do not use reportlab or LaTeX for this.

## 1. Choose the source

- **Report, homework, course, letter, notes: Markdown.** The layout is automatic. Start from `modeles/rapport.md`.
- **CV, invoice, flyer, certificate, anything with a special layout: HTML.** Start from `modeles/cv.html` or `modeles/facture.html`, which use the theme
  through `<link rel="stylesheet" href="/_theme/theme.css">`. Keep that link, adapt `--accent` and the small style block.

## 2. Markdown: what the theme understands

Front matter between `---` lines: `title`, `subtitle`, `author`, `date`, `accent` (a dark colour, "#1d4e6b"), `lang` (fr by default),
`cover: true` (cover page: 5 pages or more), `toc: true` (contents with page numbers: 4 headings or more), `footer` (text at the bottom, the title by default),
`compact: true` (small margins and text: revision sheet, one-page summary), `pages: 2` (**page limit asked by the user**: the program tightens pictures, spacing
and margins by itself until it fits; when it cannot, it says so: then remove text. Never look into the theme files, never shrink pictures yourself).

- Start the sections at `##`; the title comes from the front matter.
- Table: `|---:|` aligns numbers on the right. Always do it for numbers, never for text: the first column (names) stays `|---|`.
- Box: `!!! note "Title"` then the text indented by 4 spaces. Also `warning` and `success`.
- Key figures: `<div class="chiffres"><div><b>42 %</b>label</div>...</div>`, 2 to 4 of them, only with true figures.
- Two columns: `<div class="colonnes" markdown>` containing two `<div markdown>`.
- Image or chart: `![Caption](chart.png)` alone on its line. Opening picture of a sheet or a report: `![Caption](picture.png){.bandeau}`, a wide band. Formula: `$x^2$` or `$$ ... $$`. Code: fenced with its language. Note: `[^1]`.
- New page before a heading: `## Heading {.saut}`.

## 3. Write first, decorate little

- **Course sheet or any document with facts: sources first.** Before writing, read one or two reliable pages (`web_search`, then `web_page`; delegate to the researcher when
  there is more) and take the figures, equations, directions and spelling of the technical words from them, not from memory. Balance every chemical equation
  atom by atom, and check that a total stated twice is the same. Cite these pages in one last line.
- The first section gives the answer or the decision, in a few lines. A heading says what the section shows. One idea per paragraph.
- Use a table for facts compared on several criteria, a list for real steps or items, sentences for reasoning.
- One accent colour, no emoji, no centred paragraphs, no text in capitals, at most one box per page: a box around everything highlights nothing.
- Charts: matplotlib at `dpi=200`, 6.5 x 3.2 inches, same accent colour, no frame on the top and right, axis names with units, no title inside
  (the caption does it). Use the font "Segoe UI" when available.
- **Diagram with boxes and arrows (process, cycle, phases, architecture, protocol, states, classes, timeline): a Mermaid block in the Markdown.** The
  layout is automatic, nothing overlaps, and you write it yourself without the coder. Never draw such a diagram with matplotlib. The words after
  `mermaid` are the caption:

      ```mermaid The two phases and what they exchange
      flowchart TD
        L(["Light"]) --> P["Photochemical phase<br/>thylakoid membrane"]
        P -- "ATP + NADPH" --> C["Calvin cycle<br/>stroma"]
        C -- "ADP + NADP⁺" --> P
      ```

  In a flowchart, put every text between double quotes (not in the other types); 5 words at most per line, `<br/>` for a new line, `₂` and `⁺` typed directly, no LaTeX. Also: `sequenceDiagram`,
  `stateDiagram-v2`, `classDiagram`, `erDiagram`, `timeline`, `mindmap`. 12 boxes at most: two simple diagrams are better than a crowded one.
  Then read every arrow again: its direction and its label must agree with your text, with the same quantities.
- Diagram computed from data (binary tree, weighted graph, automaton with tested transitions): let the code compute the positions from the tested data,
  never type coordinates by hand. Binary tree: x = rank of the node in the in-order traversal, y = -depth, links read from the nodes. Then `look` at the image alone and read every link again:
  in a search tree, a greater child must be drawn on the right of its parent. A wrong diagram is worse than none.
- Body text between 9.5 and 11 pt. Never enlarge text or spacing to fill a page: white space at the bottom of a page is normal.
- Do not guess the gender of a person from the first name: use neutral wording ("en licence 3", "à la recherche de"). Do not announce a future event
  or a cause that no source confirms.
- Never invent a name, a figure, a source or an address: write [to complete] and tell the user.

## 4. Check every page, then deliver

Look at each page image returned by `make_pdf`, and ask for the others with `look` and `pages`. Fix the source and print again until there is:
no heading alone at the bottom of a page, no table or code cut badly, no page almost empty, no text outside the margins, no raw Markdown sign visible, no
wrong accent, no word from another language, and numbers that agree between the text, the tables and the charts. Two or three passes are normal.
Deliver the PDF and give its path. Keep the source file so that the user can ask for changes.
