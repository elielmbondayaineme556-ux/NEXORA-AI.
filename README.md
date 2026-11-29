# NEXORA AI

NEXORA AI est un projet expérimental de création vidéo assistée par intelligence artificielle.

## Version actuelle : V0.3 — préparation des tâches moteur

Cette version transforme une idée écrite en storyboard, ajoute des consignes de mouvement, construit une chronologie et prépare une tâche indépendante du fournisseur vidéo.

### Modules
- **NEXORA BRAIN** : normalise et analyse le texte, puis repère les éléments narratifs.
- **NEXORA SCENE** : construit les scènes, propose une direction visuelle et un cadrage.
- **NEXORA MOTION** : propose des mouvements de caméra et de sujet sous forme de consignes structurées.
- **NEXORA RENDER** : assemble le storyboard et les mouvements dans un manifeste JSON chronologique.
- **NEXORA ENGINE** : valide ce manifeste et prépare une tâche neutre qui pourra être transmise à un fournisseur vidéo compatible.

> Limite actuelle : le prototype utilise des règles Python simples. NEXORA ENGINE est actuellement sans fournisseur connecté : il prépare et valide les tâches, mais ne génère pas de vidéo. Aucun identifiant secret ou clé API n'est requis pour utiliser le prototype actuel.

## Lancer dans GitHub Codespaces

Dans le terminal du Codespace :

```bash
python -m pip install -r requirements.txt
python app.py
```

Ouvre ensuite l'onglet **Ports**, puis le lien associé au port **5000**.

## Vérifier le prototype

```bash
python -m unittest discover -s tests
```

L'API de vérification est disponible sur `/health`. Elle indique également l'état de NEXORA ENGINE. L'API de storyboard utilise `POST /api/generate` avec un JSON contenant le champ `idea`. La réponse inclut `plan`, `motion`, `render_manifest` et `engine_job`.

## Prochain objectif

Comparer des moteurs vidéo existants selon leurs licences, leurs limites d'utilisation, leurs besoins matériels et leurs coûts avant de choisir une intégration.
