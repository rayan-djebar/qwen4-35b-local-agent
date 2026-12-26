---
name: fichiers-bureautique
description: Read PDF, read or create Word, Excel, PowerPoint, images and charts with Python in the workspace.
---

# Office files

To create a PDF, use the skill `documents-pdf` and the tool `make_pdf` instead.

These libraries work in the sandbox. If an import fails, call `install_package` with the package name.

| Need | Package | Import |
|---|---|---|
| Read, merge or split PDF | pypdf | `from pypdf import PdfReader, PdfWriter` |
| Word | python-docx | `import docx` |
| Excel | openpyxl, pandas | `import pandas as pd` |
| PowerPoint | python-pptx | `from pptx import Presentation` |
| Images | pillow | `from PIL import Image` |
| Charts | matplotlib | `import matplotlib; matplotlib.use("Agg")` before pyplot |

- Look at the content before processing it: sheet names, header row, number of pages, empty cells. A PDF without extractable text is a scan: read its
  pages with `look`.
- Never overwrite the user's original file: save under a new name.
- Excel: write real formulas (`=SUM(B2:B9)`) when the user will edit the file. openpyxl does not compute them: check the values in Python.
- French text: keep accents, dates as DD/MM/YYYY and decimal commas in what the user reads.
- Check the result before saying it is done: open the file again with Python; for charts, images and PDF use `look`.
