# NEXORA AI

NEXORA AI est un projet expérimental de création vidéo assistée par intelligence artificielle.

## Version actuelle : V0.2 — préparation du rendu

Cette version transforme une idée écrite en storyboard, ajoute des consignes de mouvement et construit un manifeste chronologique destiné à un futur moteur vidéo.

### Modules
- **NEXORA BRAIN** : normalise et analyse le texte, puis repère les éléments narratifs.
- **NEXORA SCENE** : construit les scènes, propose une direction visuelle et un cadrage.
- **NEXORA MOTION** : propose des mouvements de caméra et de sujet sous forme de consignes structurées.
- **NEXORA RENDER** : assemble le storyboard et les mouvements dans un manifeste JSON avec les temps de début et de fin de chaque scène.

> Limite actuelle : le prototype utilise des règles Python simples. NEXORA RENDER prépare les instructions, mais ne génère, n'encode ni ne télécharge aucun fichier vidéo. Aucun modèle vidéo entraîné n'est encore connecté.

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

L'API de vérification est disponible sur `/health`. L'API de storyboard utilise `POST /api/generate` avec un JSON contenant le champ `idea`. La réponse inclut `plan`, `motion` et `render_manifest`.

## Prochain objectif

Étudier une intégration réaliste d'un moteur vidéo existant, en vérifiant d'abord ses besoins matériels, ses licences et ses coûts.
