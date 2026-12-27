Crée un moteur de base de données SQL en Python pur : un paquet `minisql` (dossier minisql/ avec plusieurs modules) qui s'utilise ainsi :

from minisql import Base, ErreurSQL
b = Base()                      # en mémoire ; Base('fichier.db') enregistre sur le disque et relit au prochain lancement
b.executer('CREATE TABLE t (id INTEGER PRIMARY KEY, nom TEXT NOT NULL, prix REAL, code TEXT UNIQUE)')
b.executer("INSERT INTO t (id, nom, prix) VALUES (1, 'a', 2.5), (2, 'b', NULL)")
b.executer('SELECT nom, prix * 2 AS double FROM t WHERE prix IS NOT NULL')   # -> liste de tuples : [('a', 5.0)]

`executer` rend une liste de tuples pour SELECT, et le nombre de lignes touchées (entier) pour INSERT, UPDATE, DELETE ; None pour le reste. Le comportement doit être celui de SQLite. À gérer :
- CREATE TABLE [IF NOT EXISTS], DROP TABLE [IF EXISTS], types INTEGER, REAL, TEXT ; contraintes PRIMARY KEY, NOT NULL, UNIQUE, DEFAULT valeur ; un INTEGER PRIMARY KEY absent ou NULL reçoit le plus grand + 1 ;
- INSERT de plusieurs lignes, avec ou sans liste de colonnes ; UPDATE ... SET ... WHERE ; DELETE ... WHERE ;
- SELECT avec *, t.*, expressions, alias avec ou sans AS, DISTINCT, WHERE, INNER JOIN / JOIN et LEFT JOIN avec ON (plusieurs jointures possibles, alias de table), GROUP BY, HAVING, ORDER BY (plusieurs clés, ASC/DESC, alias ou numéro de colonne), LIMIT et OFFSET ;
- opérateurs + - * / % || = == <> != < <= > >= AND OR NOT, IS [NOT] NULL, [NOT] IN (liste ou sous-requête), [NOT] BETWEEN, [NOT] LIKE avec % et _ (sans tenir compte de la casse ASCII), CASE WHEN ... THEN ... ELSE ... END (et CASE x WHEN), sous-requêtes scalaires, EXISTS, sous-requêtes corrélées ;
- logique à trois valeurs de NULL, division entière entre entiers, division par zéro qui donne NULL ;
- fonctions COUNT(*), COUNT(x), COUNT(DISTINCT x), SUM, AVG, MIN, MAX, ABS, ROUND, LENGTH, UPPER, LOWER, SUBSTR, COALESCE, IFNULL, NULLIF ;
- UNION, UNION ALL ;
- BEGIN, COMMIT, ROLLBACK ; une instruction qui échoue (contrainte violée au milieu d'un INSERT multiple, par exemple) ne modifie rien ;
- mots-clés sans tenir compte de la casse, commentaires --, chaînes avec '' pour l'apostrophe, noms entre guillemets doubles ;
- toute erreur (syntaxe, table ou colonne inconnue, contrainte) lève ErreurSQL.
Ajoute une ligne de commande : `python -m minisql fichier.db "SELECT ..."` affiche une ligne par résultat, valeurs séparées par | (NULL vide).
Interdit d'utiliser sqlite3 ou une bibliothèque externe. Écris aussi des tests.

Dossier de travail : /app
