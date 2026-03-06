# Guide d'Installation

Ce guide vous accompagne pas à pas pour installer **WhisperTranscripteur** sur votre ordinateur Windows et profiter de l'accélération matérielle.

## Étape 1 : Installation de Python
L'application requiert **Python 3.11** ou ultérieur.
1. Rendez-vous sur le site officiel de Python : https://www.python.org/downloads/windows/
2. Téléchargez l'installateur Windows 64-bit pour Python 3.11 ou 3.12.
3. Lors de l'installation, **cochez impérativement la case "Add Python to PATH"** en bas de la fenêtre.
4. Cliquez sur "Install Now".

## Étape 2 : Installation des bibliothèques système (FFmpeg)
L'outil a besoin du composant `FFmpeg` pour extraire instantanément le son des vidéos.
1. Allez sur https://github.com/BtbN/FFmpeg-Builds/releases
2. Téléchargez l'archive `.zip` contenant "win64-gpl" (par exemple `ffmpeg-master-latest-win64-gpl.zip`).
3. Extrayez le dossier téléchargé et renommez-le en `ffmpeg`.
4. Placez ce dossier à la racine de votre disque `C:\` -> Vous devriez avoir: `C:\ffmpeg\bin\ffmpeg.exe`.
5. Ajoutez FFmpeg à vos variables d'environnement Windows :
   - Cherchez "Variables d'environnement" dans la barre de recherche Windows.
   - Cliquez sur "Variables d'environnement...".
   - Dans le cadre du bas (Variables Système), cherchez la ligne `Path`, sélectionnez-la et cliquez sur Modifier.
   - Cliquez sur Nouveau, et ajoutez : `C:\ffmpeg\bin`
   - Validez tout en cliquant sur OK.

## Étape 3 : Installation de CUDA et cuDNN (Accélération Nvidia)
> **Action requise uniquement si vous possédez une carte graphique Nvidia RTX/GTX.**
L'application Whisper via CTranslate2 utilise cuDNN 8 et CUDA 11/12.

Le plus simple sous Windows est souvent de laisser Python télécharger les binaires lors de l'installation de Torch, mais une installation "système" est conseillée pour CTranslate2 :
1. Téléchargez et installez **CUDA Toolkit 12.x** depuis le site de NVIDIA.
2. Téléchargez **cuDNN 8.x** correspondant à votre version de CUDA depuis le portail développeur NVIDIA. Extrayez les dossiers bin/include/lib dans votre installation CUDA (typiquement `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.x`).
*(Note: Si vous rencontrez des problèmes, les librairies packagées par PyTorch sont installées automatiquement à l'Étape 4 et peuvent suffire pour la détection).*

## Étape 4 : Installation du logiciel
1. Ouvrez le dossier `WhisperTranscripteur`.
2. Double-cliquez sur `installer.bat`.
3. Une console s'ouvrira et téléchargera automatiquement toutes les librairies requises (`faster-whisper`, `customtkinter`, `torch`, etc.).
4. Patientez jusqu'au message "Installation terminée avec succès !".

## Étape 5 : Lancement et Vérification
1. Double-cliquez sur `lancer.bat`.
2. L'application graphique s'ouvre. Allez dans l'onglet **Paramètres**.
3. Dans la section "Accélération Matérielle", vérifiez que votre carte graphique est bien détectée (ex: "GPU détecté : NVIDIA GeForce RTX 3060").
   - *Si ce n'est pas le cas, l'application fonctionnera tout de même, mais sur le processeur (CPU) beaucoup plus lentement.*
