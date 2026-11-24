<img src="assets/icon.svg" width="64" height="64" alt="">

# Peintre TCG — Histoire de l’art

Jeu de cartes à collectionner pour réviser l’histoire de l’art (même moteur que MSK TCG).
Ouvrez un booster (glissez pour le déchirer) : chaque carte n’affiche que le tableau. Touchez-la pour révéler **le titre, le peintre, l’année et une anecdote**. Les cartes rejoignent le classeur (mode « Révision » : titres masqués).

- **112 chefs-d’œuvre** de Giotto à Mondrian, classés en 8 mouvements (Primitifs & Renaissance du Nord, Renaissance italienne, Baroque, XVIIIe & Néoclassicisme, Romantisme & Réalisme, Impressionnisme, Post-impressionnisme, Symbolisme & Modernes).
- 5 boosters : Le Grand Musée, Renaissance, Baroque & Lumières, Le XIXe siècle, Vers la modernité.
- 5 boosters / heure, 5 cartes par booster (la plus rare en dernier), cartes jamais vues favorisées.
- Images : reproductions du domaine public (Wikimedia Commons). Les peintres encore sous droits (Picasso, Dalí, Magritte, Hopper…) et Frida Kahlo (pas d’image libre) sont exclus.
- PWA hors-ligne (`data/embedded_data.js`, service worker), pull-to-refresh tactile.

## Ajouter un tableau
1. Ajouter une entrée dans `data/paintings.json` (`wiki` = titre de l’article Wikipédia anglais, ou `commons` = nom du fichier Commons).
2. `python3 scripts/build_cards.py` (télécharge l’image, la convertit en WebP ≤ 1000 px, régénère `data/cards.json` et `data/embedded_data.js`).
3. Incrémenter les `?v=` dans `index.html` et `VERSION` dans `sw.js`.
