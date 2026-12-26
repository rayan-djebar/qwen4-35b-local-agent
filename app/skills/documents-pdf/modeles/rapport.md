---
title: Consommation électrique du campus
subtitle: Bilan du premier semestre et trois mesures à décider
author: Prénom Nom
date: 14 mars 2026
cover: true
toc: true
accent: "#1d4e6b"
---

## L'essentiel

La consommation a baissé de 11 % en un an, mais deux bâtiments sur neuf concentrent la moitié du gaspillage restant. Trois mesures, toutes finançables cette année, suffiraient à atteindre l'objectif fixé pour 2027.

<div class="chiffres">
<div><b>412 MWh</b>consommés au 1<sup>er</sup> semestre</div>
<div><b>−11 %</b>par rapport à l'an dernier</div>
<div><b>2 sur 9</b>bâtiments au-dessus du seuil</div>
</div>

!!! note "Décision attendue"
    Autoriser le remplacement des régulations de chauffage des bâtiments A et D avant l'été.

## Où part l'énergie

Le chauffage reste le premier poste. L'éclairage recule nettement depuis le passage aux LED[^led].

| Poste | 2025 (MWh) | 2026 (MWh) | Évolution |
|---|---:|---:|---:|
| Chauffage | 251 | 229 | −9 % |
| Informatique | 118 | 113 | −4 % |
| Éclairage | 94 | 70 | −26 % |

[^led]: Travaux terminés en octobre 2025.

### Méthode de calcul

Chaque bâtiment est comparé à sa surface chauffée $S$ et aux degrés-jours $D$ de la période :

$$ I = \frac{E}{S \times D} $$

Le calcul tient en une fonction :

```python
def intensite(energie_kwh, surface_m2, degres_jours):
    """Consommation ramenée à la surface et au froid réel."""
    return energie_kwh / (surface_m2 * degres_jours)
```

## Les trois mesures

1. **Remplacer les régulations de chauffage** des bâtiments A et D : c'est le gain le plus sûr.
2. **Éteindre les salles informatiques la nuit**, sauf les deux salles ouvertes en continu.
3. **Afficher la consommation** de chaque bâtiment dans son hall.

!!! warning "Point à vérifier"
    Le devis du bâtiment D date de 2025 et doit être actualisé.
