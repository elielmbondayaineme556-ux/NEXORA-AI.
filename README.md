# NEXORA AI

## Version actuelle : V10.9 — NEXORA Sound Depth Engine

Le filtre voix applique un passe-haut à 80 Hz, une légère présence à 2,5 kHz et des fondus courts avant mixage. Il ne reconnaît pas la parole et ne garantit pas son intelligibilité.

## Version précédente : V10.5 — NEXORA Audio Auto-Mix Engine

Le moteur applique avant export un gain maître borné de 0,95 et un limiteur sans gain automatique. Les diagnostics V10.4 restent disponibles après export. Il ne réalise pas de normalisation LUFS ni de mesure true peak.

## Version précédente : V10.4 — NEXORA Audio Diagnostic Studio

### NEXORA AUDIO DIAGNOSTIC STUDIO — V10.4

L'atelier mobile affiche désormais le diagnostic audio retourné par le rendu MP4 : état de l'analyse, pic d'échantillon en dBFS, RMS en dBFS, nombre d'échantillons écrêtés, alertes et recommandations. Si l'analyse n'est pas disponible, l'interface l'indique sans bloquer la lecture de la vidéo. Les informations sont affichées à partir du rapport V10.3 transmis par le serveur, sans interprétation HTML des données.

**Limites :** le diagnostic est une aide au contrôle et ne remplace pas l'écoute. Le gain proposé n'est pas appliqué automatiquement ; un nouvel export reste nécessaire pour mettre en œuvre une correction.

## Version précédente : V10.3 — NEXORA Audio Intelligence Engine

### NEXORA AUDIO INTELLIGENCE ENGINE — V10.3

Le module `nexora_audio_intelligence_engine.py` interprète le rapport de forme d'onde V10.2 : écrêtage, niveau RMS très faible ou élevé, silence numérique, marge de crête et offset continu. Il produit des diagnostics et des recommandations bornées, avec un niveau maître indicatif compris entre 0,85 et 1,10. Les recommandations sont intégrées aux métadonnées du rendu MP4 ; aucun changement automatique n'est appliqué au fichier exporté.

**Limites :** les recommandations nécessitant un changement demandent un nouvel export. Les échantillons déjà écrêtés ne peuvent pas être restaurés. V10.3 ne mesure ni le loudness LUFS ni le true peak et ne remplace pas une écoute de contrôle.

## Version précédente : V10.3 — NEXORA Audio Intelligence Engine

## Historique : V10.2 — NEXORA Audio Waveform Analyzer

### NEXORA AUDIO WAVEFORM ANALYZER — V10.2

Le module `nexora_audio_waveform_analyzer.py` lit les échantillons PCM d'un WAV et calcule le pic d'échantillon, le RMS, le niveau en dBFS, l'offset continu et le nombre d'échantillons proches de la pleine échelle. Après l'export MP4, le moteur tente d'extraire la piste audio décodée en PCM pour mesurer le son réellement exporté. Si l'extraction échoue, le rendu vidéo est conservé et le rapport indique que l'analyse est indisponible. Les mesures utilisent la bibliothèque standard Python.

**Limites :** cette version mesure le pic d'échantillon, pas le true peak inter-échantillons ni le loudness LUFS conforme à une norme de diffusion. L'analyse post-export dépend de la disponibilité de FFmpeg et de la piste audio du fichier.

## Version précédente : V10.1 — NEXORA Audio Quality Engine

### NEXORA AUDIO QUALITY ENGINE — V10.1

### NEXORA AUDIO QUALITY ENGINE — V10.1

Le module `nexora_audio_quality_engine.py` contrôle le plan audio validé avant l'export : bornes des gains musicaux, cohérence des scènes, présence de la narration et configuration du limiteur maître. Il produit un rapport par scène, signale les paramètres à vérifier et formule des recommandations d'écoute. Le contrôle est intégré au moteur MP4 et ses résultats sont conservés dans les métadonnées. Les modes CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ sont pris en charge.

**Limite actuelle :** V10.1 analyse le plan de mixage, pas les échantillons du fichier WAV/MP4. Elle ne mesure donc pas encore le loudness intégré ni le true peak et ne peut pas certifier l'absence d'écrêtage. Le limiteur configuré dans le mixage ne remplace pas une mesure audio réelle.

## Version précédente : V10.0 — NEXORA Cinematic Audio Experience

### NEXORA CINEMATIC AUDIO EXPERIENCE — V10.0

Le module `nexora_cinematic_audio_experience.py` réunit les pistes d'ambiance, les effets sonores procéduraux, la musique dirigée et les segments de narration dans un plan audio unique, scène par scène. Il vérifie l'alignement des durées, le mode artistique, les événements audio, les intervalles de narration et les niveaux de mixage. Le moteur MP4 utilise ce plan unifié pour préparer les pistes et conserve le détail dans les métadonnées. Les modes CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ sont pris en charge.

**Limite actuelle :** l'orchestration reste déterministe et utilise des sons synthétiques procéduraux. Elle ne réalise pas encore de mastering professionnel mesuré, de bruitages enregistrés réalistes ou de synchronisation vocale phonème par phonème.

## Version actuelle : V9.9 — NEXORA Cinematic Music Director

### NEXORA CINEMATIC MUSIC DIRECTOR — V9.9

Le module `nexora_cinematic_music_director.py` dirige la piste musicale V9.8 sur la chronologie : il repère les ouvertures, révélations, moments de tension, scènes d'action, passages calmes et conclusions à partir du storyboard. Il prépare une montée, un pic et un relâchement par scène, conserve la continuité du motif musical et réduit le niveau de la musique pendant la narration. Le plan est validé, appliqué au mixage MP4 et exposé dans les métadonnées. Les gains restent bornés et les deux modes artistiques sont pris en charge.

**Limite actuelle :** le directeur applique des règles déterministes à une musique synthétique procédurale. Il ne compose pas encore comme un compositeur humain, ne produit pas d'orchestre réaliste et ne repose pas sur un modèle musical neuronal entraîné.

## Version précédente : V9.8 — NEXORA Music Generation Engine

### NEXORA MUSIC GENERATION ENGINE — V9.8

Le module `nexora_music_generation_engine.py` compose une piste musicale WAV originale à partir de motifs mélodiques, d'accords simples et de pulsations rythmiques. Il adapte le profil musical à l'intention détectée dans chaque scène (merveille, tension, joie, action, calme ou équilibre), conserve une graine pour reproduire le même résultat et prend en charge CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ. La piste est ajoutée au mixage MP4 ; son niveau est abaissé pendant les intervalles de narration.

**Limite actuelle :** il s'agit de composition algorithmique procédurale, avec sons synthétiques simples. Ce n'est pas encore un modèle neuronal de composition, un orchestre virtuel réaliste ou un système de génération musicale de qualité studio.

## Version actuelle : V9.7 — NEXORA Audio Master Engine

### NEXORA AUDIO MASTER ENGINE — V9.7

Le module `nexora_audio_master_engine.py` coordonne les pistes d'ambiance, les effets sonores procéduraux et les segments de narration. Il réduit automatiquement l'ambiance et légèrement les effets pendant les intervalles de narration, conserve le gain vocal et applique un limiteur de crête au mixage final. Le plan est validé et enregistré dans les métadonnées du rendu MP4.

**Limite actuelle :** le mixage est déterministe et utilise des niveaux bornés ; il ne mesure pas la loudness intégrée et ne garantit pas une norme de diffusion. Les sons restent procéduraux et abstraits : ce module ne crée pas encore de musique complète ni de bruitages réalistes enregistrés.

## Version actuelle : V9.6 — NEXORA Sound Effects Engine

### NEXORA SOUND EFFECTS ENGINE — V9.6

Le module `nexora_sound_effects_engine.py` crée des effets audio WAV originaux et procéduraux : petites sonorités de découverte, mouvements stylisés, pulsations abstraites et balayages de transition. Les effets sont placés sur la chronologie puis mixés avec l'ambiance et, si disponible, la narration. Les niveaux et durées sont bornés ; les deux modes artistiques sont pris en charge.

**Limite actuelle :** ces sons sont synthétiques et abstraits, pas des enregistrements réalistes de bruitages ni une bibliothèque de Foley. Les événements sont déterminés par le texte des scènes ou par des repères `sound_cues` explicites.

## Version précédente : V9.5 — NEXORA Sound Design Engine

## Version actuelle : V9.5 — NEXORA Sound Design Engine

### NEXORA SOUND DESIGN ENGINE — V9.5

Le module `nexora_sound_design_engine.py` prépare une piste sonore par scène : ambiance adaptée à l'intention narrative (merveille, tension, joie, action, calme ou équilibre), niveau sonore borné, piste de narration et type de transition audio. Le moteur MP4 applique une automatisation de volume de l'ambiance à partir des intervalles de la timeline et conserve le plan sonore dans ses métadonnées. Les profils fonctionnent en CINÉMA RÉALISTE et en MANGA / DESSIN ANIMÉ.

**Limite actuelle :** l'ambiance reste une tonalité procédurale originale et les profils sont des choix déterministes fondés sur le texte. Les effets sonores détaillés et une bibliothèque musicale ne sont pas encore générés ; les indications d'effets sont des repères de conception, pas des fichiers audio.

## Version précédente : V9.4 — NEXORA Audio & Timeline Sync Engine
## Version actuelle : V9.4 — NEXORA Audio & Timeline Sync Engine

### NEXORA AUDIO & TIMELINE SYNC ENGINE — V9.4

Le module `nexora_audio_timeline_sync_engine.py` aligne les segments de narration sur l'horloge globale de la vidéo et les limites de chaque scène. Il calcule les images de début et de fin à 12 FPS, les repères de synchronisation pour l'anticipation, l'action principale et la stabilisation, puis transmet ce plan au moteur MP4. Le moteur utilise ces intervalles pour déclencher la narration et piloter la synchronisation labiale approximative avec l'enveloppe audio mesurée sur le fichier WAV.

**Limite actuelle :** l'analyse audio mesure l'énergie sonore et ne reconnaît pas les phonèmes ni les mots. Les repères de performance sont temporels et déterministes ; ils ne constituent pas une capture de mouvement ni une animation neuronale.

## Version précédente : V9.3 — NEXORA Timeline Engine
## Version actuelle : V9.3 — NEXORA Timeline Engine

### NEXORA TIMELINE ENGINE — V9.3

Le module `nexora_timeline_engine.py` permet de réordonner les scènes, de régler leur durée de 1 à 10 secondes et de choisir une transition vers la scène suivante : coupe, fondu, balayage ou glissement. La chronologie calcule les positions de début et de fin sans chevauchement et transmet les durées et transitions au manifeste MP4 et au moteur de rendu. L'atelier mobile `/mobile` propose les commandes Monter/Descendre et les réglages par scène.

Les limites sont adaptées au rendu actuel : cinq scènes maximum et 25 secondes au total. Le moteur valide les index, l'ordre unique, les durées et les transitions.

**Limite actuelle :** il s'agit d'une timeline séquentielle simple, pas encore d'un éditeur multipiste ni d'un moteur neuronal de génération vidéo. Le rendu visuel reste procédural 2D.

### NEXORA VIDEO CREATION WORKSPACE — V9.2

L'atelier mobile `/mobile` permet de modifier le titre et la direction visuelle de chaque scène après la génération du storyboard. Les modifications sont transmises au serveur lors du rendu MP4 et appliquées avant la préparation des mouvements et du manifeste vidéo. Les changements sont limités à 120 caractères pour le titre et 1 000 caractères pour la description visuelle, avec validation des index de scène et rejet des doublons.

**Limite actuelle :** l'édition porte sur le texte des scènes et leur direction visuelle. Le rendu reste procédural 2D.

## Version actuelle : V9.2 — Editable Storyboard Workspace

### NEXORA VIDEO CREATION WORKSPACE — V9.2

L'atelier mobile `/mobile` permet maintenant de modifier le titre et la direction visuelle de chaque scène après la génération du storyboard. Les modifications sont transmises au serveur lors du rendu MP4 et appliquées avant la préparation des mouvements et du manifeste vidéo. Les changements sont limités à 120 caractères pour le titre et 1 000 caractères pour la description visuelle, avec validation des index de scène et rejet des doublons.

**Limite actuelle :** l'édition porte sur le texte des scènes et leur direction visuelle. Ce n'est pas encore un éditeur de timeline, un outil de montage multipiste ou un générateur vidéo neuronal. Le rendu reste procédural 2D.

### NEXORA ANDROID CREATION STUDIO — V9.1

L'atelier mobile `/mobile` affiche maintenant l'état du serveur au chargement : version de l'application, version du moteur, disponibilité du rendu MP4 et état indicatif du moteur vocal optionnel. En cas d'échec de connexion, l'interface indique de vérifier le serveur Codespaces et son port.

**Précision importante :** V9.1 est une interface web adaptée au navigateur Android, pas encore une application APK native. Le téléphone pilote l'atelier ; le rendu vidéo est exécuté sur le serveur Codespaces. Le moteur de rendu actuel reste procédural 2D.

### NEXORA CINEMATIC LIGHT & ATMOSPHERE DIRECTOR (V8.9)

Le module `nexora_cinematic_light_atmosphere_director.py` coordonne les plans de lumière et d'atmosphère déjà produits par NEXORA. Il utilise des indices du storyboard pour distinguer une ambiance mystérieuse, dramatique, chaleureuse, pleine d'espoir ou équilibrée. Il ajuste légèrement et dans des limites définies l'intensité lumineuse et atmosphérique pendant le rendu MP4. Le plan est déterministe et enregistré dans les métadonnées.

**Limite actuelle :** cette direction repose sur des règles textuelles et des effets 2D légers. Elle ne remplace pas un éclairage 3D, une simulation volumétrique ou un modèle neuronal entraîné à la direction photographique.

### NEXORA WORLD LIGHTING CONTINUITY ENGINE (V8.5)

Le module `nexora_world_lighting_continuity_engine.py` conserve une signature lumineuse par lieu récurrent : type de lumière, couleur, direction, intensité de base, force des ombres et température de couleur. Les scènes partageant le même identifiant de lieu réutilisent cette signature, même si leur description change. Un réglage explicite `world_lighting` peut définir la lumière initiale d'un lieu. Une pulsation très légère reste animée au fil de la scène. Les plans sont appliqués au rendu MP4 et exposés dans les métadonnées.

**Limite actuelle :** cette continuité est un traitement lumineux 2D déterministe. Elle ne simule pas les rebonds lumineux, les ombres 3D, les matériaux physiques ou l'éclairage global d'un moteur 3D.

## Version précédente : V8.4 — World Detail Engine

### NEXORA WORLD DETAIL ENGINE (V8.4)

Le module `nexora_world_detail_engine.py` ajoute des détails de décor 2D adaptés au thème : lampadaires, enseignes et bancs en ville ; fleurs, rochers et troncs en forêt ; bateaux et bouées près de l'océan ; cactus et rochers dans le désert ; mobilier en intérieur ; cristaux et piliers dans un univers fantastique. Les éléments peuvent être choisis explicitement via `environment_details`, avec un maximum de quatre détails par scène. Leur placement est déterministe pour un même lieu et prend en charge CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ. Les plans sont intégrés au rendu et aux métadonnées.

**Limite actuelle :** il s'agit de petits éléments graphiques procéduraux 2D, pas de modèles 3D détaillés ni d'images générées par un modèle neuronal. La sélection et le placement restent volontairement bornés.

## Version précédente : V8.3 — World Consistency Engine

### NEXORA WORLD CONSISTENCY ENGINE (V8.3)

Le module `nexora_world_consistency_engine.py` prépare une signature visuelle stable par lieu à travers les scènes. Les champs `location_id`, `environment_id` ou `world_id` permettent de relier explicitement plusieurs scènes au même endroit ; les noms de lieu et le type de décor servent de solution de repli. La palette, le thème, la ligne d'horizon et le nombre de repères visuels sont réutilisés. Une palette RGB fournie via `environment_palette` ou `world_palette` est conservée. Le moteur prend en charge CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ et expose ses plans dans les métadonnées MP4.

**Limite actuelle :** la continuité porte sur une signature de décor 2D procédurale. Elle ne garantit pas encore la reproduction pixel par pixel d'un décor complexe, la cohérence d'images générées par un réseau neuronal ou une géométrie 3D persistante.

## Version précédente : V8.2 — Scene Environment Generator

Le moteur V7.8 transforme les changements environnementaux décrits explicitement dans une scène en indications de réaction bornées : pluie, vent, brouillard, éclair ou changement de lumière. Les plans sont enregistrés dans les métadonnées vidéo. Ils ne déclenchent pas encore une perception visuelle autonome, ne génèrent pas de nouveaux éléments météo et ne remplacent pas les moteurs visuels d'atmosphère et d'éclairage.

### NEXORA ENVIRONMENT REACTION ENGINE (V7.8)

Le module `nexora_environment_reaction_engine.py` lit les changements déclarés dans `environment_changes` ou quelques indices textuels du storyboard. Il produit des réactions descriptives déterministes et une intensité comprise entre 0 et 1. Les événements non reconnus sont ignorés. Le rendu conserve les effets visuels déjà fournis par les moteurs d'atmosphère et d'éclairage.

### NEXORA ENVIRONMENT ANIMATION ENGINE (V7.9)

Le module `nexora_environment_animation_engine.py` transforme les indications explicites de pluie, vent, brouillard, éclair ou changement de lumière en overlays 2D animés image par image. Les effets sont déterministes, bornés et légers : petites traînées de pluie, courbes de vent, nappes de brouillard et variations lumineuses. Le rendu prend en charge CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ, avec des accents graphiques plus marqués en mode manga. Les plans sont également exposés dans les métadonnées vidéo.

**Limite actuelle :** ces effets sont des superpositions graphiques procédurales ; ils ne constituent pas une simulation physique de la météo, une génération de décor par modèle neuronal ou une perception visuelle autonome.

### NEXORA ENVIRONMENT PHYSICS ENGINE (V8.0)

Le module `nexora_environment_physics_engine.py` ajoute une réponse environnementale 2D légère et déterministe. Il calcule une réaction amortie au vent pour les objets explicitement déclarés dans `environment_objects` (feuille, tissu, papier ou branche) et dessine de petites ondulations lorsque la pluie touche une surface explicitement déclarée comme eau via `environment_surface: "water"`. Les plans sont validés, bornés et intégrés au rendu vidéo.

**Limite actuelle :** il s'agit d'une approximation graphique 2D. Le moteur ne calcule pas les collisions, la dynamique des fluides, les déformations 3D ou les interactions physiques générales ; il n'invente pas d'objets absents de la scène.

### NEXORA ENVIRONMENT DEFORMATION ENGINE (V8.1)

Le module `nexora_environment_deformation_engine.py` ajoute des effets visuels de transformation de décor pour des événements explicitement déclarés dans `environment_events` : déformation stylisée, effritement ou séparation graphique d'un élément. Les effets restent non graphiques, déterministes et limités à quatre fragments visuels par événement. Les plans sont validés, dessinés dans le rendu et exposés dans les métadonnées.

**Limite actuelle :** il s'agit d'un overlay 2D de mise en scène. Il ne simule pas la résistance des matériaux, les effondrements réels, les collisions ou une destruction physique ; aucun effet n'est déclenché sans événement de storyboard explicite.

### NEXORA SCENE ENVIRONMENT GENERATOR (V8.2)

Le module `nexora_scene_environment_generator.py` transforme les indications de décor d'une scène en une composition 2D procédurale : forêt, ville, océan, désert, montagnes, intérieur ou univers fantastique. Il adapte sa palette et ses détails aux modes CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ. Le plan est déterministe, validé et intégré au rendu ainsi qu'aux métadonnées vidéo.

**Limite actuelle :** ce générateur construit des formes et couches 2D légères à partir du texte de la scène. Il ne produit pas encore des décors photoréalistes, des images dessinées par un modèle neuronal, ni une géométrie 3D détaillée.

## Version actuelle : V7.7 — Environment Attention Timing Engine

Le moteur V7.7 structure dans le temps l'attention d'un personnage envers un élément de décor déjà identifié par le storyboard : anticipation, orientation, observation puis relâchement. Le plan est déterministe, borné et ajouté aux métadonnées du rendu. Il ne s'agit pas d'une perception visuelle autonome ni d'une animation humaine entraînée.

### NEXORA ENVIRONMENT ATTENTION TIMING ENGINE (V7.7)

Le module `nexora_environment_attention_timing_engine.py` transforme une cible d'attention issue de V7.6 en phases temporelles cohérentes. L'intensité est bornée entre 0 et 1 et revient à zéro en fin de scène. Le moteur vidéo expose ces plans dans le manifeste. Cette étape organise le rythme de l'attention ; elle ne crée pas à elle seule de nouveaux mouvements corporels ou de nouvelles images.

### NEXORA ENVIRONMENT INTERACTION ENGINE (V7.6)

Le module `nexora_environment_interaction_engine.py` identifie une cible explicitement fournie par la scène ou quelques indices textuels du storyboard (paysage, fenêtre, porte, ciel, forêt ou eau). Il calcule une direction de regard 2D pour les personnages d'une distribution multi-personnage et consigne le plan dans les métadonnées. Il ne possède pas de compréhension visuelle autonome du décor.

---

NEXORA AI est un projet expérimental de création vidéo. Son moteur graphique commence à être développé directement dans ce dépôt.

## Version actuelle : V7.0 — Character Scene Performance Engine

Le projet transforme une idée en histoire structurée, conserve les repères narratifs entre les scènes, varie les cadrages, adapte les transitions au rythme et encode une courte vidéo MP4 avec son moteur graphique procédural.

### NEXORA CINEMATIC CAMERA ENGINE (V5.8)

Le module `nexora_camera_engine.py` combine les mouvements prévus par le réalisateur avec un cadrage cinématographique léger. Les scènes d'action fictives reçoivent une poussée de caméra plus marquée au moment fort et un léger recadrage dynamique ; les scènes ordinaires bénéficient d'un rapprochement discret. Les profils CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ sont conservés. Les transformations restent bornées et la taille de chaque image MP4 ne change pas. Il s'agit d'une simulation de caméra 2D par zoom et translation Pillow, pas d'une caméra 3D réelle ni d'un ralenti physique.
 Le V4.4 adapte les palettes des accessoires au contexte des scènes. Le V4.5 harmonise les couleurs des personnages avec le style global de la vidéo sans modifier leur identité.

### NEXORA CHARACTER PATH ENGINE (V5.3)

Le module `nexora_character_path_engine.py` transforme le déplacement planifié par V5.2 en trajectoire quadratique de Bézier. Il calcule une position intermédiaire adoucie, avec une courbure légère et des limites strictes, puis le moteur vidéo applique ce décalage à l'ancrage du personnage image par image. Les trajectoires réutilisent uniquement les destinations et déplacements déjà présents dans le plan V5.2 ; elles n'inventent pas de cible et ne réalisent pas d'évitement d'obstacles. Le manifeste expose les plans de trajectoire par scène. Il s'agit d'une planification 2D déterministe, pas d'un modèle de mouvement entraîné.

### NEXORA CHARACTER MOVEMENT ENGINE (V5.2)

Le module `nexora_character_movement_engine.py` transforme uniquement les indications explicites de la scène en déplacements 2D bornés : marche vers l'avant, approche, déplacement latéral à gauche ou à droite et arrêt. Les déplacements sont interpolés progressivement, limités à une petite amplitude et appliqués à l'ancrage du personnage dans le moteur vidéo. Une cible n'est indiquée que si elle existe déjà dans les références de scène ou dans le monde connu ; le moteur n'invente pas de destination. Le manifeste expose un plan de déplacement par scène. Cette logique est déterministe et procédurale, pas un système de navigation appris ni un modèle entraîné.

### NEXORA CHARACTER PHYSICS ENGINE (V5.1)

Le module `nexora_character_physics_engine.py` ajoute une réponse secondaire légère de type ressort amorti : inclinaison du corps, rebond et retour progressif. Les valeurs sont calculées de manière déterministe et bornée à partir de la progression de la scène et du mouvement V5.0. Le moteur vidéo applique une très légère rotation et un décalage vertical au sprite RGBA à chaque image ; le manifeste expose les plans physiques par scène. Il s'agit d'effets 2D procéduraux analytiques, pas d'une simulation physique complète ni d'un modèle entraîné.

### NEXORA CHARACTER MOTION ENGINE (V5.0)

Le module `nexora_character_motion_engine.py` calcule un état de mouvement déterministe pour chaque image : cycle de marche, pointage, célébration, interaction ou repos. Il synchronise la progression du sprite et de petits déplacements bornés avec la progression temporelle de la scène. Le moteur vidéo régénère le sprite RGBA à la progression calculée et l'intègre dans l'image MP4. Le manifeste expose les plans de mouvement par scène. Ce système est une animation 2D procédurale, pas un modèle de mouvement neuronal entraîné.

### NEXORA CHARACTER MOTION EXPORTER (V4.9)

Le module `nexora_character_motion_exporter.py` prépare quatre images PNG RGBA par scène, selon la pose et l'expression planifiées et une progression déterministe de 0 à 1. Il regroupe les images dans une archive ZIP avec `motion_manifest.json`, qui décrit l'ordre des images, la pose, l'expression et la progression. L'API `POST /api/character-motion/export` et le bouton « Exporter les séquences animées (ZIP) » rendent l'archive accessible depuis l'application. Ces séquences sont des images 2D procédurales ; elles ne proviennent pas d'un modèle de mouvement entraîné.

### NEXORA CHARACTER SPRITE INTEGRATION (V4.8)

Le moteur vidéo réutilise maintenant les sprites RGBA préparés par le générateur V4.6. Pour chaque scène, il sélectionne la variante correspondant à la pose et à l'expression planifiées, puis la compose dans l'image MP4. Les sprites sont préparés une fois par rendu et réutilisés pendant les images de la scène ; si une variante manque, le moteur conserve le dessin procédural de secours. Le manifeste indique le nombre de sprites et confirme leur intégration. Cette étape améliore la réutilisation des personnages 2D, sans créer de modèle neuronal entraîné.

### NEXORA CHARACTER ASSET EXPORTER (V4.7)

Le module `nexora_character_asset_exporter.py` exporte les sprites RGBA du générateur V4.6 en fichiers PNG individuels et crée une archive ZIP portable contenant les images et un `manifest.json`. Les noms de fichiers sont assainis, les dimensions et formats sont validés et les métadonnées indiquent la pose, l'expression, le style et l'identité du personnage. L'API `POST /api/character-assets/export` accepte une idée de vidéo et un style visuel, puis renvoie directement l'archive ZIP. Les images restent des illustrations 2D procédurales, pas des images issues d'un modèle neuronal entraîné.

### NEXORA CHARACTER ASSET GENERATOR (V4.6)

Le module `nexora_character_asset_generator.py` produit des sprites de personnages 2D au format RGBA avec fond transparent, en réutilisant le profil d'identité et le moteur de dessin existants. Il génère un jeu de variantes dédupliquées à partir des poses et expressions détectées dans les scènes, avec une palette cohérente (cosmique, néon, coucher de soleil ou minimaliste), des identifiants de sprites stables et un paramètre de progression borné. L'identité du personnage est conservée. Il s'agit d'illustrations procédurales exportables, pas d'un modèle neuronal entraîné ; leur intégration directe dans chaque image du rendu MP4 reste une étape ultérieure.

#
### NEXORA CHARACTER SCENE PERFORMANCE ENGINE (V7.0)

Le module `nexora_character_scene_performance_engine.py` prépare une distribution de jeu pour jusqu'à huit personnages déclarés dans une scène. Il identifie un locuteur, attribue des rôles d'écoute et d'observation, définit des cibles de regard et ajuste l'intensité des réactions selon trois phases temporelles. Le moteur vidéo calcule et consigne ces plans dans les métadonnées pour les deux modes artistiques. Cette version coordonne les intentions de jeu et les réactions dans les données de scène ; le rendu actuel ne dessine pas encore une distribution complète de plusieurs personnages distincts dans chaque image. Il s'agit d'une planification procédurale 2D, pas d'une animation multi-personnage 3D.

### NEXORA CHARACTER BODY LANGUAGE ENGINE (V6.9)\n\nLe module `nexora_character_body_language_engine.py` calcule une posture expressive, une inclinaison légère de la tête, une inclinaison corporelle et une intensité gestuelle selon l'émotion, le rythme et la progression de la scène. Il distingue quatre phases (anticipation, montée, maintien et relâchement), valide les amplitudes et peut moduler l'intensité avec une énergie audio fournie. Le moteur de dessin applique ces indices aux personnages 2D dans les styles CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ. Il s'agit d'animation procédurale 2D, pas de capture de mouvement ni d'animation humaine 3D.\n\n## Modules
- **NEXORA CHARACTER PATH ENGINE (V5.3)** : transforme les déplacements existants en trajectoires 2D de Bézier fluides et bornées ; le moteur vidéo les applique au personnage et expose les plans dans le manifeste.
- **NEXORA CHARACTER MOVEMENT ENGINE (V5.2)** : traduit les indications explicites en marche, approche, déplacement latéral ou arrêt ; limite les déplacements et n'utilise que des cibles déjà identifiées.
- **NEXORA CHARACTER PHYSICS ENGINE (V5.1)** : ajoute une inclinaison, un rebond et un retour amorti bornés aux sprites du rendu MP4 ; expose les plans physiques dans le manifeste.
- **NEXORA CHARACTER MOTION ENGINE (V5.0)** : synchronise la progression des sprites et les micro-déplacements avec chaque image MP4 ; expose les plans de mouvement dans le manifeste.
- **NEXORA CHARACTER MOTION EXPORTER (V4.9)** : exporte quatre images PNG RGBA ordonnées par scène dans une archive ZIP avec manifeste de progression ; téléchargement via `POST /api/character-motion/export`.
- **NEXORA CHARACTER ASSET EXPORTER (V4.7)** : exporte les sprites de personnages V4.6 en PNG transparents et les regroupe dans une archive ZIP avec manifeste JSON ; l'API de téléchargement est disponible via `POST /api/character-assets/export`. Les exports restent procéduraux.
- **NEXORA CHARACTER ASSET GENERATOR (V4.6)** : produit des sprites de personnages RGBA transparents et réutilisables à partir du profil stable, de poses et d'expressions détectées dans les scènes ; les variantes sont dédupliquées et conservent le même identifiant. Le rendu est procédural et les sprites réutilisables sont intégrés dans les images MP4 depuis V4.8.
- **NEXORA CHARACTER STYLE ENGINE (V4.5)** : applique une palette cohérente au personnage selon le style vidéo choisi (cosmique, néon, coucher de soleil ou minimaliste). Le profil stylisé conserve l'identifiant, l'archétype, les accessoires et la silhouette du personnage ; la palette reste identique entre toutes les scènes d'une même vidéo. Il s'agit d'une direction artistique 2D déterministe, pas d'un modèle de personnage entraîné.
- **NEXORA ASSET STYLE ENGINE (V4.4)** : choisit automatiquement un indice de variante de palette selon le style graphique sélectionné (cosmique, néon, coucher de soleil, minimaliste) et les indices explicites du décor (espace, ville, nature, océan, désert, village). Le rendu applique cette variante aux sprites d'accessoires sans changer leurs identifiants stables. La sélection est déterministe et fondée sur des règles, pas sur un modèle entraîné.
- **NEXORA IMAGE VARIATION ENGINE (V4.3)** : calcule jusqu'à six variantes de palette reproductibles pour chaque référence d'asset. L'identifiant d'identité reste stable, tandis que la clé de variation et les couleurs changent ; le générateur d'images peut produire ces variantes en conservant la même silhouette de base. Il s'agit de variations graphiques procédurales, pas d'un modèle d'image entraîné.
- **NEXORA IMAGE ASSET GENERATOR (V4.2)** : transforme les références typées du catalogue en petites illustrations PNG/RGBA déterministes (personnages 2D, accessoires et vignettes de décor). Les sprites d'accessoires sont intégrés au rendu MP4 et réutilisés grâce à leurs identifiants stables. Ce générateur utilise des formes Pillow ; il ne s'agit pas d'un modèle d'image entraîné ni de génération photoréaliste.
- **NEXORA SCENE COMPOSITION ENGINE (V4.1)** : calcule des points d'ancrage 2D pour le sujet et le point focal, reconnaît quelques indications de placement (gauche, droite, centre) et de cadrage (gros plan, plan large), et réserve la zone du texte. Le plan est déterministe et utilisé directement par le rendu ; il ne s'agit pas d'un modèle de vision entraîné.
- **NEXORA VISUAL QUALITY ENGINE (V4.0)** : coordonne les plans d'éclairage, de profondeur, d'atmosphère, de textures et de matières. Il choisit un profil de composition déterministe et protège la zone de texte ; il réutilise les cinq moteurs existants sans recalculer leurs effets au rendu. C'est un coordinateur procédural, pas un modèle visuel entraîné.
- **NEXORA MATERIAL ENGINE (V3.9)** : repère jusqu'à trois matières explicites par scène — bois, métal, pierre, verre, eau, tissu ou terre — puis prépare de petits indices visuels 2D adaptés à chacune. Les plans sont déterministes et transmis au rendu ainsi qu'au manifeste. Il s'agit d'effets stylisés, pas d'un moteur physique PBR ni d'un modèle entraîné.
- **NEXORA TEXTURE ENGINE (V3.8)** : génère des motifs procéduraux légers adaptés à chaque environnement : grain stellaire, lignes architecturales, nervures organiques, rides d'eau, contours de sable et textures de surfaces villageoises. Les plans sont déterministes, limités et intégrés au rendu des scènes ; aucun modèle entraîné ni service externe n'est utilisé.
- **NEXORA ATMOSPHERE ENGINE (V3.7)** : ajoute une brume légère et dix particules d'ambiance déterministes adaptées à l'environnement (étoiles, poussière, pollen, embruns ou voile urbain). Les effets restent discrets, bornés et dessinés dans la zone supérieure pour préserver la lisibilité ; aucun modèle entraîné ni service externe n'est utilisé.
- **NEXORA DEPTH ENGINE (V3.6)** : organise le décor en trois plans — arrière-plan, plan intermédiaire et avant-plan — avec des vitesses de parallaxe distinctes pour renforcer la profondeur sans calcul lourd. Les couleurs et le thème sont déterministes ; ce module est procédural, pas un modèle entraîné.
- **NEXORA LIGHTING ENGINE (V3.5)** : calcule un plan d'éclairage déterministe par scène selon le décor et les indices explicites : lumière du jour, coucher de soleil, clair de lune, néon ou ambiance. Le moteur applique une teinte légère et une direction lumineuse avec des opérations Pillow simples ; aucun modèle entraîné ni service externe n'est utilisé.
- **NEXORA ENVIRONMENT ANIMATION ENGINE (V3.4)** : ajoute des mouvements procéduraux légers aux environnements — dérive des nuages et feuilles, oscillation des vagues, déplacement du sable, scintillement des étoiles et pulsation des fenêtres. Les paramètres sont déterministes, bornés et calculés par scène ; aucun modèle entraîné n'est utilisé.
- **NEXORA CHARACTER SCENE INTERACTION (V3.3)** : coordonne les interactions du personnage avec un accessoire déjà référencé ou avec le décor explicitement identifié. Le plan expose une cible stable, une action, un geste et une indication de focalisation.
- **NEXORA CHARACTER GESTURE ENGINE (V3.2)** : anime de façon déterministe les gestes liés aux accessoires (tenir, présenter, examiner, atteindre), avec de légères variations temporelles et un positionnement de l'objet relatif à la main. Les gestes restent synchronisés avec la progression de la scène ; le système est procédural et non entraîné.
- **NEXORA CHARACTER EMOTION ENGINE (V3.1)** : coordonne de façon déterministe l'expression faciale, la pose et le geste selon les indices explicites de chaque scène. Les gestes liés aux accessoires (tenir, présenter, examiner, atteindre) réutilisent les interactions déjà reconnues par le moteur. Le plan est exposé dans le manifeste de rendu ; il ne s'agit pas d'un modèle entraîné.
- **NEXORA CHARACTER EXPRESSION (V3.0)** : analyse les indices textuels explicites pour sélectionner des expressions neutre, joyeuse, surprise, préoccupée, curieuse, déterminée ou calme. Le rendu ajoute des détails simples aux yeux, sourcils et bouche sans modifier le profil visuel stable du personnage. La sélection est déterministe et n'utilise pas de modèle entraîné.
- **NEXORA CHARACTER INTERACTION (V2.9)** : repère des actions explicites dans le texte (tenir, montrer, examiner ou toucher) et relie le personnage à un accessoire déjà référencé dans le catalogue. Le rendu place une représentation 2D de l'objet près de la main et évite de dessiner une seconde copie de cet accessoire dans le décor. La planification est déterministe et ne repose pas sur un modèle entraîné.
- **NEXORA CHARACTER ANIMATION (V2.8)** : ajoute une animation procédurale plus fluide des personnages, avec cycles de marche, balancement coordonné des bras, léger mouvement vertical et gestes de célébration. Les mouvements sont déterministes et conservent le même profil visuel entre les scènes.
- **NEXORA ASSET ENGINE** : construit un catalogue déterministe d'identifiants stables pour les calques de décor, accessoires et sujets, puis associe ces références typées aux scènes et au manifeste de rendu.
- **NEXORA ASSET RENDERER** : consomme les références typées du catalogue pour dessiner certains accessoires procéduraux (cartes, livres, cristaux, clés, fleurs et lampes) de façon cohérente pendant le rendu MP4. Il ne génère pas d'images par modèle entraîné.
- **NEXORA WORLD ENGINE** : construit un plan de décor 2D réutilisable avec environnement, palette, calques de profondeur, accessoires suivis et règles de continuité communes aux scènes.
- **NEXORA WORLD RENDERER** : transmet le monde au moteur vidéo, dessine les environnements illustrés (dont le village) et représente certains accessoires suivis dans les images rendues. Le rendu reste procédural, pas généré par un modèle entraîné.
- **NEXORA BRAIN** : normalise le texte et prépare le résumé narratif.
- **NEXORA MEMORY ENGINE** : construit un registre narratif des sujets, décors, ambiances et objets explicitement présents dans le prompt, puis l'applique à chaque scène pour renforcer la continuité.
- **NEXORA STORY GENERATOR** : organise le récit en introduction, déclencheur, progression, moment fort et conclusion selon le nombre de scènes ; maintient la continuité du sujet principal avec des règles déterministes.
- **NEXORA PROMPT INTELLIGENCE** : détecte par règles explicables les sujets, environnements, actions, ambiances, styles visuels, éclairages et indications de caméra, puis enrichit les scènes.
- **NEXORA SCENE** : construit les scènes, propose une direction visuelle et un cadrage.
- **NEXORA MOTION** : propose des mouvements de caméra et de sujet.
- **NEXORA DIRECTOR ENGINE** : coordonne le rythme des scènes, les mouvements de caméra, les transitions et les expressions des personnages avec un plan de production déterministe.
- **NEXORA CAMERA ENGINE** : convertit ces indications en zooms, panoramiques et travellings légers, avec interpolation fluide et cadrage constant.
- **NEXORA TRANSITION ENGINE** : assemble les scènes avec fondus enchaînés, fondus, balayages et glissements.
- **NEXORA RENDER** : assemble le storyboard et les mouvements dans un manifeste chronologique.
- **NEXORA ENGINE** : valide et prépare les tâches de rendu.
- **NEXORA AUDIO** : génère une ambiance sonore synthétique originale, adaptée au style visuel, sans utiliser de musique ou d'enregistrement externe.
- **NEXORA VOICE** : prépare un texte de narration découpé par scène et estime sa durée.
- **NEXORA SPEECH** : détecte la présence d'un moteur vocal local optionnel (eSpeak NG ou eSpeak). La synthèse française peut utiliser eSpeak NG ou eSpeak lorsqu'un de ces moteurs locaux est installé. Elle reste optionnelle et n'est pas disponible dans tous les environnements.
- **NEXORA CHARACTER ENGINE** : crée un profil de personnage illustré stable et le réutilise dans toutes les scènes d'une vidéo. Il dessine des personnages 2D simples (explorateur, robot ou personnage principal), avec couleurs de tenue, accessoires, expressions et poses par scène. L'animation des gestes est pilotée par la progression de chaque scène.
- **NEXORA VIDEO CORE** : contient le moteur de rendu original dans `nexora_video_renderer.py`. Il dessine des décors graphiques, anime des formes, affiche les scènes, ajoute les fondus et encode un MP4 avec une piste audio via FFmpeg.

## Ce que le moteur sait faire maintenant

- Exporter les sprites de personnages en fichiers PNG réutilisables ou en archive ZIP contenant un manifeste JSON, via l'API dédiée.

- Calculer des plans d'éclairage cohérents par scène et appliquer une teinte lumineuse légère au rendu.
- Construire une mémoire de continuité commune aux scènes, sans inventer de détails absents du prompt.
- Construire un plan de monde 2D déterministe avec calques de fond, palette et accessoires réutilisables entre les scènes.
- Transmettre les plans de monde au manifeste vidéo et dessiner les décors ainsi que certains accessoires suivis pendant le rendu MP4.
- Construire un catalogue d'assets réutilisables avec des identifiants stables, puis relier les références de décors, objets et personnages à chaque scène et à la chronologie du rendu.
- Transmettre les références typées jusqu'au moteur vidéo et dessiner les accessoires reconnus à partir de ces références plutôt que de relire directement les identifiants du monde.
- Construire une progression narrative cohérente de 2 à 5 scènes avec NEXORA STORY GENERATOR.
- Maintenir des notes de continuité pour conserver le même sujet d'une scène à l'autre.
- Analyser une description et extraire des indices visuels structurés avec NEXORA PROMPT INTELLIGENCE.
- Enrichir chaque scène avec les environnements, ambiances, styles et éclairages détectés.
- Accepter un storyboard NEXORA.
- Créer une animation graphique avec des formes en mouvement et du texte.
- Produire un MP4 en 640×360 à 12 images par seconde.
- Choisir parmi quatre styles graphiques : cosmique, néon, coucher de soleil et minimaliste.
- Détecter des thèmes simples dans le texte des scènes et dessiner des environnements illustrés : espace, ville, nature, océan ou désert.
- Ajouter un mouvement de parallaxe léger aux décors pour renforcer la sensation de déplacement.
- Appliquer des mouvements de caméra calculés : zoom avant/arrière, panoramique gauche/droite et travelling avant/arrière, avec progression adoucie et résolution constante.
- Créer un personnage 2D simple et conserver son profil visuel d'une scène à l'autre.
- Générer des sprites RGBA transparents réutilisables pour les poses et expressions rencontrées dans le storyboard, en conservant le même identifiant de personnage.
- Dédupliquer les variantes de sprites lorsque plusieurs scènes utilisent la même pose et la même expression.
- Adapter la pose du personnage au texte de la scène (debout, marche, désignation ou célébration), sans modifier son identité.
- Adapter les détails du visage au contexte : expressions neutre, joyeuse, surprise, préoccupée, curieuse, déterminée ou calme.
- Relier le personnage à certains objets du catalogue lorsqu'une scène indique clairement qu'il les tient, montre, examine ou touche ; l'objet reste référencé par son identifiant stable.
- Personnaliser certaines couleurs de tenue avec des mots-clés (rouge, bleu, vert, orange, violet, noir, rose ou jaune).
- Ajouter des accessoires simples (sac à dos, chapeau ou antenne) et adapter l'expression du personnage au contenu de chaque scène.
- Ajouter des transitions entre scènes : fondu enchaîné, fondu, balayage gauche/droite et glissement gauche/droite.
- Appliquer un fondu de sortie en fin de vidéo.
- Créer une ambiance sonore synthétique douce et l'intégrer à la piste audio du MP4.
- Adapter les notes de l'ambiance au style visuel choisi.
- Préparer un script de narration chronométré pour chaque scène.
- Synthétiser chaque segment vocal séparément lorsque eSpeak NG ou eSpeak est disponible.
- Positionner chaque segment vocal sur la chronologie de sa scène et le mélanger à l'ambiance sonore.
- Traiter jusqu'à cinq scènes et 25 secondes par vidéo.
- Refuser les manifestes invalides ou trop longs.

**Limite importante :** ce premier moteur produit une vidéo animée de type motion design. Il ne génère pas encore des personnages, paysages ou scènes photoréalistes à partir du texte. Ce n'est pas encore un modèle d'IA vidéo entraîné. Le développement d'un tel modèle nécessitera des données, des expériences et des ressources de calcul beaucoup plus importantes. Le téléphone Android de 2 Go de RAM sert à piloter le projet, pas à entraîner ou exécuter un grand modèle vidéo.

## Lancer dans GitHub Codespaces

Dans le terminal du Codespace :

```bash
python -m pip install -r requirements.txt
python app.py
```

Ouvre ensuite l'onglet **Ports**, puis le lien associé au port **5000**. Écris une idée puis utilise **Créer une vidéo animée test**.

Les vidéos créées sont enregistrées dans `generated_videos/`, peuvent être prévisualisées directement dans la page et sont accessibles par le lien de téléchargement.

## Vérifier le prototype

```bash
python -m unittest discover -s tests
```

- `GET /health` : état général du projet.
- `GET /api/video-core` : options techniques évaluées.
- `GET /api/speech-status` : indique si un moteur vocal local est détecté.
- `POST /api/generate` : storyboard, mouvements et manifeste.
- `POST /api/render` : crée un MP4 avec NEXORA VIDEO CORE et NEXORA AUDIO ; ajoute `include_voice: true` pour demander une narration française optionnelle.
- `POST /api/voice-script` : prépare le texte de narration sans produire encore de fichier vocal.
- `GET /videos/<nom-du-fichier>` : diffuse un MP4 créé pour l'aperçu et le téléchargement.

Les tests automatisés couvrent l'analyse de prompt, l'enrichissement des scènes, la planification du réalisateur, le rendu MP4, les transitions, les styles visuels, la création audio WAV, les scripts vocaux et le placement des segments de narration sur la chronologie.

## Prochain objectif

Étendre la direction artistique aux personnages et aux décors, puis étudier une architecture de génération d'images entraînable.


## V5.4 — Deux modes de création

NEXORA AI propose maintenant deux profils de direction artistique sélectionnables dans l'interface :

- **CINEMA RÉALISTE** : priorise l'éclairage cinématographique, la profondeur, l'atmosphère et la composition de film.
- **MANGA / DESSIN ANIMÉ** : priorise les silhouettes lisibles, les contours dessinés, les expressions et le cel-shading.

Le module `nexora_art_direction_engine.py` produit un profil de direction artistique transmis au manifeste de rendu. Il s'agit d'une première couche de règles déterministes : elle ne transforme pas encore le rendu procédural en photoréalisme ni en véritable génération d'images par modèle entraîné.

Le mode par défaut reste **CINEMA RÉALISTE** pour préserver la compatibilité avec les anciennes requêtes. Pour l'API, le champ facultatif `mode` accepte `cinema_realiste` ou `manga_animation`.


## V5.5 — NEXORA STYLE RENDERER

Le rendu final applique maintenant un traitement différent selon le mode choisi :

- **CINEMA RÉALISTE** : renforcement léger de la couleur, du contraste et de la netteté, avec de fines bandes cinématographiques.
- **MANGA / DESSIN ANIMÉ** : réduction des niveaux de tonalité, accentuation des contours façon encrage et couleurs illustrées.

Le traitement est appliqué image par image après la composition de la scène. Le résultat reste un rendu graphique procédural 2D : le filtre manga ne remplace pas un dessinateur, et le mode cinéma ne produit pas encore de photoréalisme. Le mode actif apparaît aussi dans les informations de la vidéo créée.

Les tests dédiés se trouvent dans `tests/test_style_renderer.py`.


## V5.6 — NEXORA CHARACTER ART ENGINE

Le générateur de sprites applique maintenant des détails de finition cohérents au personnage : coutures et panneaux de tenue, accents de col et de manche, repères de visage et contours adaptés au mode artistique. Le profil, l'identifiant et les couleurs de base restent stables entre les scènes.

- **CINEMA RÉALISTE** : détails de tenue plus discrets et finition douce.
- **MANGA / DESSIN ANIMÉ** : contours plus marqués, accents graphiques et détails de costume stylisés.

Le plan de finition est exposé dans les métadonnées du jeu de sprites. Le traitement reste un dessin 2D procédural avec Pillow ; il ne s'agit pas d'un modèle neuronal entraîné ni d'une génération autonome de visages réalistes.


## V5.7 — NEXORA CINEMATIC ACTION ENGINE

Le moteur détecte les scènes fictives d'action à partir du texte du storyboard et prépare une progression dramatique en trois phases (montée, climax, relâchement). Le rendu ajoute des lignes de vitesse abstraites, des anneaux lumineux et des accents graphiques adaptés aux deux directions artistiques. Les effets sont déterministes, légers et non graphiques ; ils évoquent une chorégraphie de cinéma sans décrire ni simuler des techniques de combat réelles. Cette version améliore la mise en scène visuelle, mais ne crée pas encore de véritables séquences vidéo génératives ni une caméra 3D.

- **CINÉMA RÉALISTE** : accents lumineux subtils et énergie visuelle contrôlée.
- **MANGA / DESSIN ANIMÉ** : lignes de vitesse et éclats graphiques plus marqués.
- **Limite actuelle** : le moteur dessine des effets 2D procéduraux sur les images existantes ; les mouvements complexes entre plusieurs personnages et la génération neuronale restent des étapes futures.


## NEXORA CINEMATIC SHOT DIRECTOR (V5.9)
Le module `nexora_shot_director.py` sélectionne un cadrage par scène à partir du storyboard : plan large d’établissement, gros plan émotionnel, cadrage moyen du personnage ou cadrage dynamique pour une scène d’action fictive. Le choix est déterministe, tient compte du profil CINÉMA RÉALISTE ou MANGA / DESSIN ANIMÉ et alimente le moteur de caméra. Les facteurs de zoom restent bornés. Cette version est un réalisateur de plans à règles explicites, pas un modèle génératif entraîné ni une caméra 3D.


## V6.0 — NEXORA CINEMATIC SCENE DIRECTOR

Le directeur de scènes coordonne maintenant la séquence complète : il évite autant que possible deux cadrages identiques consécutifs, choisit une coupe franche pour les scènes rapides, conserve les transitions explicitement demandées et termine la séquence par un fondu lorsque le storyboard ne précise pas de transition. Il expose aussi une intensité de rythme et indique si l'expression du personnage reste stable ou change d'une scène à l'autre. Les deux modes — CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ — sont transmis à chaque plan de cadrage.

Le manifeste de rendu expose le mode artistique, le type de plan, la raison de transition, l'intensité de rythme et l'état de continuité émotionnelle de chaque scène. Cette version reste un système déterministe à règles explicites. La continuité est estimée à partir des informations présentes dans le storyboard ; elle ne comprend pas encore les intentions complexes d'un réalisateur humain et ne transforme pas le rendu 2D en génération vidéo photoréaliste.


## V6.1 — NEXORA CHARACTER PERFORMANCE ENGINE

Le moteur de performance des personnages ajoute un déroulement temporel en trois phases : anticipation, action principale et récupération. Il adapte la progression des mouvements à ces phases, en tenant compte du rythme de la scène et des poses, expressions et gestes déjà reconnus. Le plan est calculé image par image et exposé dans le manifeste de rendu.

Cette couche améliore le timing des animations 2D existantes ; elle ne crée pas encore de nouvelles performances par apprentissage automatique, de capture de mouvement ni d'animation 3D. Les deux directions artistiques continuent d'utiliser le même plan de performance.


## V6.2 — NEXORA CHARACTER CONTINUITY ENGINE

Le moteur analyse la séquence entière pour conserver un identifiant de personnage stable et décrire les changements d'expression et de pose entre scènes. Il distingue la continuité, le changement de pose, une évolution expressive douce et un changement expressif marqué. Chaque scène reçoit un score de continuité borné, et le plan est validé avant le rendu. Ces données complètent les phases d'anticipation, d'action principale et de récupération de V6.1. Il s'agit d'une analyse déterministe du storyboard, pas encore d'un suivi visuel neuronal ni d'une garantie de ressemblance parfaite entre images générées.


## V6.3 — NEXORA CHARACTER EXPRESSION RENDERER

Le rendu des personnages ajoute une couche de détails faciaux selon l'expression détectée : sourcils plus lisibles, accents discrets pour les personnages humanoïdes et signaux lumineux pour les robots. Le profil **CINÉMA RÉALISTE** utilise des accents sobres ; le profil **MANGA / DESSIN ANIMÉ** ajoute des traits graphiques et des rayons stylisés pour certaines expressions. Cette couche est intégrée au dessin du personnage et reçoit le mode artistique de la scène. Elle reste un dessin 2D procédural : elle n'utilise pas encore de modèle facial neuronal, de capture faciale ou de rendu photoréaliste.


## V6.4 — NEXORA EXPRESSION TIMING ENGINE

Le moteur d'expression anime l'intensité visuelle au cours d'une scène avec quatre étapes : anticipation, montée expressive, maintien et relâchement. Le rythme rapide atteint son intensité plus tôt ; le rythme lent conserve l'expression plus longtemps. Les accents faciaux du moteur V6.3 utilisent cette intensité pour faire évoluer progressivement leur opacité dans les deux modes artistiques. Le calcul reste déterministe et léger ; il ne s'agit pas encore d'une animation faciale neuronale ou d'une capture de performance réelle.


## V6.5 — NEXORA CHARACTER EYE ANIMATION ENGINE

Le moteur anime les clignements à des moments déterministes adaptés au rythme de la scène et ajuste la direction du regard selon l'expression reconnue (curiosité, surprise, inquiétude, calme ou regard frontal). L'ouverture des yeux et l'intensité du clignement restent bornées. Le moteur est intégré au dessin du personnage et expose un plan par scène dans le manifeste de rendu. Il s'agit d'une animation 2D procédurale, sans capture oculaire ni suivi neuronal du regard.


## V6.6 — NEXORA CHARACTER LIP-SYNC ENGINE

Le moteur de synchronisation labiale relie les segments de narration chronométrés aux images de la scène. Pendant un segment vocal, il anime la bouche avec plusieurs formes simples (fermée, ouverte, large ou arrondie) ; en dehors des segments, la bouche reste fermée. Le calcul tient compte du rythme de la scène et conserve le même rendu pour les personnages humanoïdes et les robots, dans les modes CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ.

**Limite actuelle :** la synchronisation utilise les horaires prévus des segments de narration. Elle n'analyse pas encore la forme d'onde audio et ne reconnaît pas les phonèmes ; les mouvements de bouche sont donc approximatifs et peuvent ne pas correspondre exactement à chaque syllabe. Le rendu reste une animation 2D procédurale.


## V6.7 — NEXORA AUDIO-DRIVEN LIP-SYNC ENGINE

Le moteur lit l'énergie RMS réelle des fichiers WAV de narration synthétisés et calcule une enveloppe légère par image vidéo. Cette énergie module l'ouverture de la bouche pendant la parole ; les passages presque silencieux réduisent ou ferment la bouche. L'analyse est préparée une fois par segment vocal pour éviter de relire le fichier à chaque image.

**Limite actuelle :** l'énergie audio ne reconnaît ni les mots ni les phonèmes. Les mouvements restent une approximation basée sur le niveau sonore et le minutage de la narration. Si aucun fichier vocal n'est produit par le moteur de synthèse, NEXORA conserve le comportement approximatif V6.6 basé sur les horaires des segments.


## V6.8 — NEXORA CHARACTER EMOTION PERFORMANCE ENGINE

Le moteur coordonne une courbe expressive en quatre phases (anticipation, montée, maintien et relâchement) avec l'émotion détectée dans la scène. Il module légèrement l'emphase de la bouche pendant la narration à partir de l'intensité expressive et, si disponible, de l'énergie audio mesurée par V6.7. Les plans sont validés et exposés dans les métadonnées du rendu.

**Limite actuelle :** les émotions sont déduites des indications textuelles du storyboard et d'une courbe procédurale. Le moteur ne lit pas encore les émotions réelles dans une voix, un visage filmé ou une performance humaine ; il ne réalise pas de capture faciale neuronale.


## V7.1 — NEXORA MULTI-CHARACTER SCENE RENDERER

Lorsque le storyboard fournit au moins deux personnages dans `characters` ou `cast`, le rendu place maintenant plusieurs silhouettes 2D distinctes dans la même image. Chaque personnage reçoit une position horizontale stable, une échelle adaptée à la taille du groupe, son profil visuel déterministe et son expression. Le personnage désigné comme intervenant peut recevoir l'animation de bouche liée à la narration ; les autres restent sans animation de parole. Le chemin historique à personnage unique est conservé lorsque la scène ne définit pas de groupe.

Les deux modes CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ sont pris en charge. **Limite actuelle :** les personnages sont des dessins 2D procéduraux ; leurs interactions corporelles restent simples. Cette version ne produit pas encore de véritables acteurs 3D, de mouvements complexes de contact ou des images photoréalistes générées par un modèle entraîné.


## V7.2 — NEXORA CHARACTER INTERACTION ENGINE

Le moteur coordonne maintenant les regards entre personnages selon leur placement et la personne qui parle. Les auditeurs orientent leur regard vers l'intervenant ; celui-ci garde un regard dirigé vers le groupe. Des indications de réaction et de geste (écoute attentive, petit hochement, geste d'ouverture de la main ou attention au groupe) sont calculées de façon déterministe et validées. Le moteur de dessin applique également une légère direction latérale des yeux dans les deux modes artistiques.

**Limite actuelle :** les gestes de réaction sont encore des indications de jeu associées à une animation corporelle procédurale simple ; ils ne constituent pas une animation complète des mains ou une capture de performance.

## V7.3 — NEXORA CHARACTER GESTURE ANIMATION ENGINE

Le rendu multi-personnage applique maintenant des gestes visibles et synchronisés à la progression de la scène : ouverture mesurée de la main pour l’intervenant, léger mouvement de tête pour l’auditeur et petite réaction de posture pour les observateurs. Les amplitudes sont bornées et déterministes. Les deux modes CINÉMA RÉALISTE et MANGA / DESSIN ANIMÉ utilisent ces mêmes plans de geste.

**Limite actuelle :** il s’agit d’animation 2D procédurale de bras et de tête, pas d’une capture de mouvement, d’une animation 3D ni d’une simulation complexe des mains.

## V7.4 — NEXORA MULTI-CHARACTER MOVEMENT ENGINE

Le module `nexora_multi_character_movement_engine.py` coordonne les déplacements latéraux, les approches et les reculs d'un groupe à partir des indications explicites de la scène et des rôles (intervenant, auditeur, observateur). Les trajectoires sont progressives, déterministes et bornées ; le moteur vidéo applique les nouvelles positions image par image et expose les plans dans le manifeste.

**Limite actuelle :** il s'agit de déplacements de personnages 2D sur une scène plane. Le système ne fait pas encore de navigation 3D, d'évitement d'obstacles, ni de simulation complexe des contacts.


## V7.5 — NEXORA CHARACTER SPATIAL INTERACTION ENGINE

Le moteur spatial relie le regard et, lorsque la scène le demande explicitement, un léger placement 2D des personnages aux objets déclarés dans `objects` ou `props`. La scène peut désigner une cible avec `focus_object` ou `interaction_target`. Un objet ne reçoit une position d'écran exploitable que si ses données contiennent `screen_x` ou `x` entre 0 et 640 ; sans objet correspondant, le moteur conserve le regard et le placement précédents. Les plans sont déterministes, validés et transmis aux métadonnées du rendu.

**Limite actuelle :** ce système travaille en coordonnées d'écran 2D. Il ne crée pas d'accessoires absents du storyboard et ne réalise ni profondeur 3D, ni détection de collision, ni manipulation physique réaliste des objets.


## V7.6 — NEXORA ENVIRONMENT INTERACTION ENGINE

Le moteur d'interaction avec l'environnement prépare des indications d'attention à partir des éléments explicitement mentionnés dans le storyboard : paysage, fenêtre, porte, ciel, forêt ou étendue d'eau. Une cible plus précise peut être fournie dans `environment_focus`, avec une position d'écran facultative `screen_x` ou `x`. Le moteur produit une intensité d'attention progressive et une direction de regard 2D lorsque la position de la cible est connue. Le plan est validé, utilisé dans le rendu des groupes de personnages et exposé dans les métadonnées du rendu.

**Limite actuelle :** le moteur interprète des indications textuelles et des coordonnées fournies ; il ne voit pas réellement l'image, ne comprend pas automatiquement chaque élément du décor et ne réalise pas de perception spatiale 3D.



## V9.0 — ANDROID APP FOUNDATION

La route `/mobile` fournit une interface web responsive conçue pour les écrans Android modestes. Elle permet de saisir une idée, de choisir CINÉMA RÉALISTE ou MANGA / DESSIN ANIMÉ, de préparer un storyboard avec `/api/generate`, puis de lancer un court rendu MP4 avec `/api/render`. La page utilise le moteur serveur existant : le téléphone pilote l'application et n'a pas besoin d'exécuter les moteurs vidéo localement.

Pour ouvrir l'atelier dans GitHub Codespaces, démarre l'application avec `python app.py`, ouvre l'onglet **Ports**, puis le port **5000** et ajoute `/mobile` à l'adresse. Cette version est une interface web mobile de prototype, pas encore un APK Android installable.

**État technique :** l'interface V9.0 est reliée au moteur procédural 2D existant. Elle ne constitue pas encore une génération neuronale de vidéo, de scènes photoréalistes ou d'animation dessinée automatiquement par un modèle entraîné. Les générations MP4 restent effectuées côté serveur.

## Suite du développement du moteur

La branche moteur continue après V8.5, indépendamment de l'interface V9.0 :

- **V8.6 — NEXORA SCENE DEPTH & PARALLAX ENGINE (intégré) :** trois couches 2D reçoivent des décalages bornés pilotés par la caméra, avec masques progressifs et métadonnées.
- **V8.7 — NEXORA CINEMATIC ENVIRONMENT COMPOSITION (intégré) :** affinage du cadrage, de la hiérarchie visuelle et du placement du sujet selon les indications de plan et la taille du groupe.
- **V8.8 — NEXORA SCENE VISUAL CONTINUITY (prévu) :** stabilité des détails visuels entre les plans d'un même lieu.
- **V8.9 — NEXORA RENDER QUALITY CONTROL (prévu) :** contrôles de qualité et validation des rendus avant export.

Ces éléments sont une feuille de route, pas des fonctionnalités déjà terminées. Chaque version sera ajoutée et testée séparément.


## V8.6 — NEXORA SCENE DEPTH & PARALLAX ENGINE

Le module `nexora_depth_parallax_engine.py` calcule trois couches ordonnées — arrière-plan, plan intermédiaire et premier plan — avec des décalages horizontaux proportionnels à leur facteur de profondeur et au mouvement de caméra. Les décalages sont bornés, appliqués au rendu MP4 avec des masques adoucis et enregistrés dans les métadonnées. Le système reste léger et déterministe.

**Limite actuelle :** la parallaxe est une approximation 2D par bandes superposées. Elle ne reconstruit pas une scène 3D et ne sépare pas automatiquement les objets à partir d'une image.


## V8.7 — NEXORA CINEMATIC ENVIRONMENT COMPOSITION

Le module `nexora_cinematic_composition_engine.py` affine la composition 2D en distinguant les plans orientés environnement, portrait et narration équilibrée. Il adapte les ancres de sujet au nombre de personnages, conserve les zones de texte protégées et applique le placement au rendu des personnages seuls. Les plans sont validés et exposés dans les métadonnées MP4.

**Limite actuelle :** les décisions reposent sur des règles et les indications textuelles du storyboard. Le moteur ne possède pas encore de perception visuelle entraînée et ne recompose pas librement une image comme un directeur artistique humain.


## V8.8 — NEXORA SCENE VISUAL CONTINUITY ENGINE

Le module `nexora_scene_visual_continuity_engine.py` construit une signature visuelle par lieu à partir des plans de monde V8.3 : thème, palette, ligne d'horizon, nombre de repères et mode artistique. Il distingue l'ouverture, la coupe dans un même lieu et le changement de lieu. Les plans sont enregistrés dans les métadonnées du rendu MP4 et testés pour les deux directions artistiques.

**Limite actuelle :** cette continuité est pilotée par les identifiants de lieux et les métadonnées du storyboard. Elle ne suit pas automatiquement des objets dans les pixels et ne remplace pas encore un système d'IA de suivi visuel.


### V10.9 — Dialogue & Music Balance

A scheduled, smooth additional music attenuation envelope follows narration intervals. The renderer evaluates timed volume expressions per audio frame. This is rule-based, not speech recognition or measured loudness normalization. Listen to the exported MP4 to assess the balance.


### V10.9 — Spatial Audio Engine

Procedural effects are placed in the stereo field using scene-indexed positions. This is simple left/right gain panning, not 3D spatial audio or automatic visual tracking. Listen to the exported MP4 on stereo headphones to evaluate it.


### V10.9 — Sound Depth Engine

Adds bounded gain attenuation to procedural effects according to deterministic distance cues. Distance is assigned by event order, not inferred from the image. This is a simple volume cue, not physical acoustics or 3D audio.


### V11.0 — NEXORA CINEMATIC AUDIO ENGINE

Feuille de conduite par scène : ambiance, musique, effets et narration, avec durée de fondu proposée. Le plan est exposé dans les métadonnées du rendu. Les fondus proposés ne sont pas encore appliqués au mix ; les pistes restent procédurales.


### V11.1 — NEXORA AUDIO TRANSITION ENGINE

Applique une atténuation progressive de la musique et de l'ambiance aux frontières internes des scènes. Les voix et effets restent inchangés. Il s'agit d'une enveloppe de volume, pas d'un véritable fondu croisé entre pistes. Métadonnées : audio_transition.
