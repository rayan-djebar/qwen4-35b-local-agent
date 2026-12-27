---
description: Réalise un gros projet de bout en bout (cahier des charges, tests, code, contrôle) ; taper d'abord /effort xhigh pour une réflexion maximale
---

Build this project completely, without stopping at a plan: {{args}}

1. Write `NOTES.md`: every requirement of the request as a checklist, in its own words, then the design in a few lines. Run `git init` if there is no repository.
2. Get the smallest version that runs end to end, through the exact interface the request describes.
3. Extend it one requirement at a time. For each: a test taken from the request, the code, the whole test suite, a commit, the box ticked. When a real reference program exists and is allowed for testing, compare with it.
4. If the same problem resists three attempts, write it in `NOTES.md` and go on with the next requirement; come back to it at the end.
5. When all boxes are ticked, ask the `relecteur` agent to check the folder against the original request, and fix what it confirms.
6. Finish with: how to run it, what works, what does not.
