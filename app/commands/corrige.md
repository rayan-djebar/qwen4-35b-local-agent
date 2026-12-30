---
description: Corrige le programme à partir des erreurs collées
---

The user tried the program and reports these errors: {{args}}

1. **Reproduce** each error exactly as reported before changing anything, and keep each one as a small automatic test. If one does not reproduce, ask how it was run.
2. **Find the cause**, not the symptom: group the errors that share a cause, say in one line what is wrong and where. A single cause often explains many errors.
3. **Fix the cause** in the shared place, then try at least three neighbouring cases the user did not mention.
4. **Compare with the original** when it exists on the machine and the request allows it (python, sqlite3, bash, make...): run many small programs through both, not only the tests written for this project.
5. Run every test again. Report plainly: fixed, not fixed, not checked.
