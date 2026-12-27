Crée un interpréteur d'un sous-ensemble de Python, en Python pur : un paquet `minipy` (dossier minipy/ avec plusieurs modules : analyse lexicale, analyse syntaxique, exécution...). Interdit d'utiliser eval, exec, compile, ast, tokenize, code ou une bibliothèque externe : tu écris toi-même l'analyse et l'exécution.

Utilisation :
from minipy import executer, ErreurMiniPy
executer("print(1 + 1)")          # -> rend le texte affiché par le programme : '2\n'
et en ligne de commande `python -m minipy programme.py`, qui affiche la sortie du programme.

Le texte affiché doit être exactement celui du vrai Python. À gérer :
- int, float, str, bool, None, list, tuple, dict, set ; littéraux, chaînes simples, doubles, triples, échappements, chaînes f avec expressions et formats (f'{x:.2f}', f'{x!r}', f'{x:>5}') ;
- opérateurs arithmétiques (dont // % **), comparaisons enchaînées, and/or/not avec court-circuit, in, is, opérateurs de bits, expression conditionnelle, affectation := ;
- indexation et tranches (avec pas et indices négatifs), affectation à un élément ou une tranche, del ;
- affectations multiples, déballage avec *, affectations augmentées ;
- if/elif/else, while, for, break, continue, else des boucles, pass, assert ;
- fonctions : valeurs par défaut, arguments nommés, *args, **kwargs, paramètres uniquement nommés, récursivité, fermetures, nonlocal, global, lambda, décorateurs ;
- compréhensions de liste, d'ensemble, de dictionnaire et expressions génératrices ; générateurs avec yield et yield from ;
- classes : héritage, super(), attributs de classe et d'instance, méthodes spéciales (__init__, __str__, __repr__, __eq__, __lt__, __add__, __len__, __getitem__, __iter__, __next__, __call__, __contains__, __enter__, __exit__), property, staticmethod, classmethod ;
- exceptions : try/except/else/finally, except (A, B) as e, raise, raise ... from, exceptions définies par le programme, et les exceptions habituelles levées par les erreurs (ZeroDivisionError, KeyError, IndexError, TypeError, ValueError, AttributeError, NameError, StopIteration) avec le même message que Python dans les cas courants ;
- with ; match n'est pas demandé ; import : seulement math ;
- fonctions intégrées : print (sep, end), len, range, enumerate, zip, map, filter, sorted (key, reverse), reversed, sum, min, max (key, default), abs, round, int, float, str, repr, bool, list, tuple, dict, set, isinstance, type(x).__name__, any, all, iter, next, chr, ord, divmod, hasattr, getattr, setattr ;
- méthodes habituelles de str, list, dict, set.
Une exception non rattrapée dans le programme lève ErreurMiniPy, dont le texte est 'NomDeLException: message' et dont l'attribut `sortie` contient ce qui a été affiché avant. Une erreur de syntaxe lève aussi ErreurMiniPy, avec un texte qui commence par 'SyntaxError'.
Écris aussi des tests.

Dossier de travail : /app
