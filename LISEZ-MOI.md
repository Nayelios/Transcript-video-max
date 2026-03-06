# WhisperTranscripteur

WhisperTranscripteur est une application de bureau complète et native pour Windows, permettant de **transcrire facilement vos fichiers vidéo** et de générer automatiquement des sous-titres (`.srt`, `.vtt`, `.txt`, `.json`), le tout **100% localement et très rapidement grâce à l'accélération matérielle Nvidia**.

L'application repose sur `faster-whisper`, un moteur hautement optimisé (CTranslate2) qui est 2 à 4 fois plus rapide que la version originale d'OpenAI tout en consommant beaucoup moins de mémoire.

---

## 🎯 Fonctionnalités clés

- 💻 **100% Local & Privé** : Aucun de vos fichiers ou enregistrements vocaux ne quitte votre PC. Sécurité et confidentialité garanties.
- 🚀 **Accélération GPU (NVIDIA)** : Utilise la puissance des cœurs CUDA de votre carte graphique NVIDIA.
- 🗂 **Traitement par lot (Batch)** : Chargez un dossier entier contenant des dizaines de vidéos, et laissez l'ordinateur travailler (avec gestion de jobs en parallèle).
- 📜 **Multiformat** : Génération de texte brut et de sous-titres synchronisés (`SRT`, `VTT`).
- 🕒 **Historique local** : Gardez la trace de toutes vos transcriptions avec le journal de base de données intégré.
- 🇫🇷 **Entièrement en Français** : Une interface moderne, intuitive et lisible, complétée par des journaux système clairs en français.

---

## 🚀 Démarrage Rapide (En 3 étapes)

1. **Installer les prérequis** : Suivez le guide détaillé dans `INSTALLATION.md` pour préparer Python, CUDA et FFmpeg sur votre machine.
2. **Double-cliquer sur `lancer.bat`** : L'interface s'ouvrira immédiatement. Au premier lancement, les modèles Whisper seront téléchargés automatiquement (ils seront mis en cache ensuite).
3. **Glissez-Glissez** : Déposez une vidéo dans l'onglet **Fichier unique**, vérifiez que le français est sélectionné dans les Paramètres, et cliquez sur **Lancer**.

---

## 📚 Description des onglets

### 1️⃣ Fichier unique
Déposez une seule vidéo pour la transcrire immédiatement. Vous bénéficiez d'un suivi extrêmement précis avec une barre de progression en temps réel et un **Aperçu en direct** des paroles reconnues afin de juger la qualité du modèle choisi.

### 2️⃣ Lot de fichiers
Sélectionnez un dossier contenant plusieurs vidéos. Elles sont analysées et placées dans une file d'attente. L'application lira séquentiellement (ou en parallèle si configuré) les vidéos, en ignorant intelligemment celles qui possèdent déjà un fichier `.txt` généré.

### 3️⃣ Historique
Un tableau récapitulatif de toutes les transcriptions passées. Vous pouvez filtrer par statut ("Terminé", "Erreur", etc.) et réouvrir les dossiers de destination de vos anciens travaux.

### 4️⃣ Paramètres
Contrôlez le comportement de l'IA et de l'outil :
- Vérifiez la bonne détection de votre GPU.
- Changez la précision de calcul (`float16` pour rapidité/qualité optimale sur GPU récents, `int8` pour économiser la mémoire).
- Changez les formats de sortie et la langue de transcription.

---

## 🧠 Tableau Comparatif des modèles Whisper

Le choix du modèle détermine l'équilibre entre **vitesse**, **qualité d'analyse** et **consommation de VRAM/RAM**. L'application télécharge automatiquement le modèle sélectionné la première fois.

| Modèle | Précision (Qualité) | Mémoire VRAM requise | Vitesse relative | Cas d'usage idéal |
|---|---|---|---|---|
| **tiny** | Passable | ~ 1 Go | Très rapide (10x) | Détection de mots clés basiques, machines très faibles. |
| **base** | Moyenne | ~ 1.5 Go | Rapide (7x) | Transcriptions brouillons, tests d'intégration. |
| **small** | Bonne | ~ 2.5 Go | Modérée (4x) | Standard pour l'anglais, décent pour le français. |
| **medium** | Très Bonne | ~ 5 Go | Lente (2x) | Excellent compromis pour des conférences ou réunions. |
| **large-v3** | Excellente | ~ 10 Go | Très Lente (1x) | Vocabulaire technique, accents complexes, génération pro. |
| **large-v3-turbo** | Excellente | ~ 6 Go | Rapide (8x) | **Recommandé si vous avez un GPU moderne (RTX 30xx/40xx) !** |

> L'application effectuera par défaut son calcul en `float16`. Si vous manquez de mémoire avec les gros modèles, rendez-vous dans les "Paramètres" et sélectionnez "int8".
