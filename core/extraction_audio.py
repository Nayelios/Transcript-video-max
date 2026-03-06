import subprocess
import logging
from pathlib import Path

def verifier_ffmpeg() -> bool:
    """Vérifie si ffmpeg est installé et accessible dans le PATH système."""
    try:
        subprocess.run(
            ["ffmpeg", "-version"], 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE, 
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW # Empêche la console de pop sous Windows
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def extraire_audio(chemin_video: Path, chemin_sortie_audio: Path) -> bool:
    """Extrait la piste audio d'une vidéo vers un fichier wav."""
    if not verifier_ffmpeg():
        logging.error("L'exécutable FFmpeg n'est pas installé ou n'est pas trouvé dans le PATH.")
        # Sous Windows on pourrait aussi chercher dans un sous-dossier, l'utilisateur final doit l'installer.
        return False
        
    commande = [
        "ffmpeg",
        "-y", # Écrase le fichier s'il existe
        "-i", str(chemin_video),
        "-vn", # Ignore la vidéo
        "-acodec", "pcm_s16le", # Codec audio standard supporté nativement et de manière optimale par whisper
        "-ar", "16000", # Frequence d'échantillonnage 16kHz requise par whisper
        "-ac", "1", # Mono
        str(chemin_sortie_audio)
    ]
    
    try:
        logging.info(f"Début de l'extraction audio pour {chemin_video.name}")
        subprocess.run(
            commande, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE, 
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        logging.info(f"Extraction audio terminée: {chemin_sortie_audio.name}")
        return True
    except subprocess.CalledProcessError as e:
        erreur_decodee = e.stderr.decode('utf-8', errors='ignore')
        logging.error(f"Erreur FFmpeg durant l'extraction: {erreur_decodee}")
        return False
    except Exception as e:
        logging.error(f"Exception imprévue lors de l'extraction audio: {e}")
        return False
