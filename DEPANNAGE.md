# Dépannage & Erreurs Courantes

Voici la liste des problèmes les plus fréquents rencontrés avec WhisperTranscripteur et les solutions pour y remédier.

## 1. L'application ne démarre pas (ou plante instantanément)

**Symptôme :** En lançant `lancer.bat`, la console s'ouvre pendant une fraction de seconde puis se ferme, ou affiche une erreur `ModuleNotFoundError`.
**Cause probable :** Les dépendances Python ne sont pas installées ou Python n'est pas dans le PATH système.
**Solution :**
1. Ouvrez l'invite de commande (CMD) et tapez `python --version`. Si Windows vous renvoie une erreur, vous devez réinstaller Python (en cochant "Add Python to PATH").
2. Si Python fonctionne, lancez simplement `installer.bat` pour être sûr que toutes les dépendances ont été téléchargées.

## 2. Erreur lors de l'extraction audio ("FFmpeg n'est pas installé")

**Symptôme :** Le job échoue aussitôt et le statut indique "Erreur audio".
**Cause probable :** L'outil `ffmpeg` est introuvable par votre système interactif.
**Solution :**
- Référez-vous à l'étape 2 du guide `INSTALLATION.md`.
- Assurez-vous d'avoir bien ouvert de nouveau votre session Windows ou redémarré votre PC suite à l'ajout à la variable d'environnement `PATH`.

## 3. Le GPU n'est pas détecté dans les paramètres

**Symptôme :** L'onglet "Paramètres" affiche : *Aucun GPU compatible reconnu - Traitement sur CPU*.
**Cause probable :** Vos drivers Nvidia sont très anciens, CUDA/cuDNN n'est pas configuré, ou vous possédez une carte graphique AMD/Intel.
**Solution :**
1. Mettez à jour les pilotes graphiques Nvidia via GeForce Experience ou le site officiel.
2. Assurez-vous d'avoir téléchargé `cuDNN 8` (et non la version 9 récente qui casse certaines compatibilités pour faster-whisper).
3. NB : Si vous avez un Mac ou une carte AMD, faster-whisper ne supporte pas l'accélération native actuellement avec ce paramétrage, le logiciel basculera donc sur le CPU pour que l'opération aboutisse.

## 4. L'application crashe avec une erreur de mémoire "Out Of Memory (OOM)"

**Symptôme :** La console de code ou l'interface se fige brutalement et un message rouge signale une exception `CUDA out of memory`.
**Cause probable :** Le modèle Whisper sélectionné est trop volumineux pour la mémoire VRAM de votre carte vidéo.
**Solution :**
Allez dans l'onglet **Paramètres** :
1. Réglez le paramètre le plus conservateur avec le "Type de calcul" sur **int8** (au lieu de `float16`). Cela divise par 2 l'empreinte mémoire, au prix d'une perte imperceptible de précision.
2. Si cela crashe toujours, sélectionnez un modèle plus petit (ex: passez de `large-v3` à `medium` ou `small`).
3. Vérifiez également que les *Jobs Simultanés* sont réglés sur `1`.

## 5. La transcription manque de ponctuation ou hallucine du texte (répétitions infinies)

**Symptôme :** Whisper répète "Merci pour votre écoute" ou ne met aucune majuscule/ponctuation.
**Solution :**
C'est un comportement connu du modèle Whisper d'OpenAI sur des zones avec de la musique longue sans voix ou un grand brouhaha. Le logiciel de base intègre le filtre *VAD Filter* (Voice Activity Detection), ce qui supprime 95% de ces hallucinations.
Néanmoins, l'amélioration la plus forte dépendra de votre choix de modèle. Le modèle `base` fait l'affaire pour des notes, tandis que le `large-v3-turbo` ou `large-v3` est conseillé pour le travail de finition ou la création de sous-titres officiels.

## 6. Vérifier les Logs pour cibler le problème
N'oubliez pas que toutes les actions réelles sont sauvegardées en français. Si besoin, ouvrez le fichier :
`chemin_du_projet/journaux/app.log` 
Vous y découvrirez en détail les problèmes rencontrés par l'interface ou les modèles.
