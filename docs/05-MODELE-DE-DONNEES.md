# Contrat d'échange et UML de travail

Une ligne par palette. UTF-8 avec ou sans BOM, séparateur point-virgule, première ligne obligatoire. Réécrire un instantané complet après modification pour éviter les doublons.

| Champ CSV | Domaine | Exemple |
|---|---|---|
| id | identifiant ASCII unique sans distinction de casse | PL-001 |
| truck | clé de trips ou vide au quai | TR-104 |
| kg | décimal positif, point ou virgule | 810 |
| m3 | décimal positif | 3.1 |
| rank | entier positif si affectée, vide sinon | 1 |
| stop | numéro de remise positif | 3 |
| loaded | 0 à charger, 1 chargée | 1 |

Dans config.json, types associe un type à ses limites kg et m3. trips associe un code à [type, ville de tournée, heure HH:MM, quai]. Un camion représente une tournée sur la journée fictive. Une palette référence zéro ou une tournée, chaque tournée un type. La ville est héritée du camion. Ajouter un référentiel des arrêts et une destination propre à chaque palette pour tester une incompatibilité. Conserver les identifiants en texte dans Excel.

```mermaid
classDiagram
class Palette {
  +str code
  +str truck
  +Decimal kg
  +Decimal m3
  +int rank
  +int stop
  +bool loaded
}
class Trip {
  +str code
  +str city
  +str time
  +str dock
  +Decimal kg
  +Decimal m3
  +Decimal weight
  +Decimal volume
  +list issues
  +bool soon
  +tuple missing
  +evaluate(code, rows, cfg) Trip$
}
class Renderer {
  +dict cfg
  +dict labels
  +dict assets
  +list trips
  +dashboard() str
  +flow(rows) str
  +scene(i,t) str
  +plan(i,t) str
  +inspection(i,t) str
  +control_table() str
  +page(page,content,stamp) str
}
class domain {
  <<module>>
  +read_rows(path, cfg) list
  +parse_palette(record, cfg) Palette
  +controls(items, totals, limits, cfg, missing)
  +primary_issue(t, cfg) tuple
  +summary(trips, cfg) dict
  +percent(ratio) str
  +stage(p, t) str
}
class validation {
  <<module>>
  +validate_config(cfg, source_key) None
}
class excel {
  <<module>>
  +read_excel(path, cfg) list
}
Trip "0..1" o-- "0..*" Palette : rows
Renderer "1" --> "1..*" Trip : trips
Renderer ..> Palette : cartes
domain ..> Palette
domain ..> Trip
excel ..> domain : read_palettes
```

`Trip.evaluate` sélectionne et trie les affectations, calcule les taux, puis appelle `controls` pour la capacité, la séquence et, si un manifeste est fourni, les palettes attendues. Les fonctions `priority`, `action`, `remaining` et `summary` alimentent les contrôles prioritaires et les indicateurs. `Renderer` utilise ces résultats pour produire les deux pages à partir des mêmes objets. `validation.validate_config` contrôle le JSON avant lecture ; `excel.read_excel` relit les cellules enregistrées du classeur et transmet les lignes à `domain.read_palettes`.
