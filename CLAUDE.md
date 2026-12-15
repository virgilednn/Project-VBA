# Reprendre LOADFLOW

Mission du binôme • Démontrer une saisie logistique Excel/VBA qui traverse Python et alimente deux pages HTML autonomes. Le Word Sujet 12 local prime sur toute suggestion. Relire avant chaque intervention les documents 15, 14, 03 et 04 dans docs, puis le plan 11. En cas de doute métier consulter le Word et consigner la question.

- Priorité P0 à la chaîne complète et à l'explication par les deux élèves. Reporter 3D et optimisation après recette.
- Excel .xlsm, deux UserForms liés minimum, événements, Option Explicit partout, commentaires et types. Module standard avec au moins trois Function et trois Sub paramétrées. Export UTF-8 selon 05.
- Python 3.11+, bibliothèque standard, PEP 8, classes PascalCase, fonctions snake_case documentées ≤ 25 lignes. Configurer chemins, paramètres, libellés et options métier dans config.json.
- Calculs exclusivement dans loadflow/domain.py. Rendu dans render.py et ui. Ne jamais corriger directement les instantanés HTML. Français, badges textuels, contraste et clavier selon 06. Aucun service distant requis.
- Pour chaque évolution, choisir une REQ, ajouter un cas normal et une limite, régénérer avec `python3 -m loadflow config.json`, exécuter `python3 -m unittest`, `node --test tests/view.test.cjs` et les contrôles Ruff du README. Suivre la recette 10 et signaler les essais impossibles.
- Actualiser matrice, tests, état 15, CHANGELOG et décisions 13. Vérifier git status et git diff --cached, conserver les modifications du binôme. Commits ciblés et explicites avec les deux HTML de démonstration. Exclure Word, données privées et caches. Aucun envoi sans accord.
