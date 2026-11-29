# NEXORA AI

NEXORA AI est un projet expérimental de création vidéo assistée par intelligence artificielle.

## Version actuelle : V0.1

Cette version transforme une idée écrite en storyboard vidéo structuré.

### Modules
- **NEXORA BRAIN** : normalise et analyse le texte, puis repère les éléments narratifs.
- **NEXORA SCENE** : construit les scènes, propose une direction visuelle et un cadrage.
- **NEXORA MOTION** : propose des mouvements de caméra et de sujet sous forme de consignes structurées.
- **NEXORA RENDER** : prévu pour une prochaine version.

> Limite actuelle : le prototype utilise des règles Python simples. Il ne s'agit pas encore d'un modèle entraîné et il ne génère pas de fichier vidéo.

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

L'API de vérification est disponible sur `/health`. L'API de storyboard utilise `POST /api/generate` avec un JSON contenant le champ `idea`.

## Prochain objectif

Étudier l'intégration d'un moteur vidéo existant pour transformer les storyboards et consignes de mouvement en séquences visuelles.
