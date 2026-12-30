---
description: Réalise un gros projet de bout en bout (cahier des charges, contrôle automatique, code), relectures par un second agent
---

Build this project completely, without stopping at a plan: {{args}}

1. Write `NOTES.md`: every requirement of the request as a checklist, in its own words, then the design in a few lines. Run `git init` if there is no repository.
2. Before the program, write `controle.sh` at the root. It decides whether the project is finished, so it must not depend on what you believe:
   - it runs the real program, through the exact interface the request describes, on many small cases kept as files in `controle/` (at least one per requirement, then the unusual ones: errors, empty input, combinations of two features);
   - expected results come from the original program when there is one and the request does not forbid it for testing (python3, sqlite3, make, bash...: install it if it is missing): run every case through both and compare output, messages and exit code. Otherwise they are copied from the request, never from what your program prints;
   - for each difference it prints the case, what was expected and what was obtained, then the number of cases passed. It exits with 0 only when all pass, and takes less than five minutes.
3. Get the smallest version that runs end to end, then extend it one requirement at a time: new cases, the code, `controle.sh`, then a commit and the box ticked only if everything passes (`set -o pipefail` when a command is piped before `&& git commit`).
4. Never remove or weaken a case to make it pass. If the same problem resists three attempts, write it in `NOTES.md`, go on with the next requirement and come back to it at the end.
5. When all boxes are ticked, have the program reviewed, in rounds. Your own cases find almost nothing at this point, because you forget the same things in your tests and in your code:
   - call the `relecteur` agent in the foreground. Give it only the folder and the place of the request. Do not tell it what was tested, what passes or what you suspect: it would look at the same places as you;
   - for each problem it proves, add a case to `controle/`, fix the cause and the same fault elsewhere, run `controle.sh`, then commit;
   - start again with a new `relecteur`, until one of them proves no problem.
6. Finish with: how to run it, what works, what does not.
