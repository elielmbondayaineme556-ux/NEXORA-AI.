# NEXORA AI

NEXORA AI est un projet expérimental de création vidéo assistée par intelligence artificielle.

## Version actuelle : V0.4 — évaluation des routes vidéo

Cette version transforme une idée écrite en storyboard, ajoute des consignes de mouvement, construit une chronologie, prépare une tâche moteur et évalue les options techniques sans lancer de génération externe.

### Modules
- **NEXORA BRAIN** : normalise et analyse le texte, puis repère les éléments narratifs.
- **NEXORA SCENE** : construit les scènes, propose une direction visuelle et un cadrage.
- **NEXORA MOTION** : propose des mouvements de caméra et de sujet sous forme de consignes structurées.
- **NEXORA RENDER** : assemble le storyboard et les mouvements dans un manifeste JSON chronologique.
- **NEXORA ENGINE** : valide le manifeste et prépare une tâche neutre pour un futur fournisseur vidéo.
- **NEXORA VIDEO CORE** : compare les voies techniques possibles et recommande une route sans appeler de service externe ni dépenser de crédits.

## État du choix vidéo

- **Wan 2.2 sur GPU distant** : candidat open-weight. Le dépôt officiel indique une licence Apache 2.0 et décrit un modèle TI2V-5B pouvant produire du texte ou image vers vidéo en 720p. Il nécessite toutefois une machine avec GPU adapté ; ce n'est pas un modèle à exécuter sur le téléphone.
  - Dépôt officiel : https://github.com/Wan-Video/Wan2.2
- **API vidéo hébergée** : peut effectuer le calcul à distance, mais son prix dépend du modèle, de la résolution et de la durée. Il faut vérifier les tarifs et conditions au moment de l'intégration.
  - Exemple de documentation tarifaire : https://docs.dev.runwayml.com/guides/pricing/
- **Calcul sur le téléphone** : non retenu pour l'appareil actuel, qui dispose de 2 Go de RAM.

**Décision provisoire pour le projet à budget nul :** conserver le prototype sans génération payante. Wan 2.2 sur une infrastructure distante reste une piste de recherche, pas un service connecté. Les démonstrations publiques peuvent être limitées, mises en attente ou modifier leurs conditions ; elles ne constituent pas une infrastructure garantie.

> Limite actuelle : aucun fournisseur vidéo n'est connecté. NEXORA VIDEO CORE ne lance aucune génération, ne télécharge aucun modèle et ne dépense aucun crédit. Les modules actuels préparent et valident les instructions ; ils ne produisent pas encore de vidéo.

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

- `GET /health` : état général et configuration du moteur.
- `GET /api/video-core` : options vidéo et recommandation technique.
- `POST /api/generate` : storyboard, mouvements, manifeste de rendu et tâche moteur.

La réponse de `POST /api/generate` inclut aussi `video_core`, qui expose la recommandation calculée pour le prototype à budget nul.
