import json
from pathlib import Path
from math import floor
import logging

def _format_timestamp(secondes: float, separateur_ms=",") -> str:
    """Convertit des secondes en format temporel HH:MM:SS,mmm"""
    ms = floor((secondes - floor(secondes)) * 1000)
    s = floor(secondes)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}{separateur_ms}{ms:03d}"

def ecrire_txt(segments, chemin_fichier: Path):
    """Écrit les segments en tant que texte brut (.txt)."""
    with open(chemin_fichier, "w", encoding="utf-8") as f:
        for segment in segments:
            f.write(f"{segment.text.strip()}\n")

def ecrire_srt(segments, chemin_fichier: Path):
    """Écrit les segments au format de sous-titre SubRip (.srt)."""
    with open(chemin_fichier, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments, start=1):
            debut = _format_timestamp(segment.start, ",")
            fin = _format_timestamp(segment.end, ",")
            f.write(f"{i}\n{debut} --> {fin}\n{segment.text.strip()}\n\n")

def ecrire_vtt(segments, chemin_fichier: Path):
    """Écrit les segments au format WebVTT (.vtt)."""
    with open(chemin_fichier, "w", encoding="utf-8") as f:
        f.write("WEBVTT\n\n")
        for segment in segments:
            debut = _format_timestamp(segment.start, ".")
            fin = _format_timestamp(segment.end, ".")
            f.write(f"{debut} --> {fin}\n{segment.text.strip()}\n\n")

def ecrire_json(segments, chemin_fichier: Path):
    """Exporte les métadonnées et segments Whisper au format JSON."""
    donnees = []
    # faster-whisper retourne des objets nommés, on copie les attributs basiques
    for segment in segments:
        donnees.append({
            "id": segment.id,
            "debut": segment.start,
            "fin": segment.end,
            "texte": segment.text.strip()
        })
    with open(chemin_fichier, "w", encoding="utf-8") as f:
        json.dump(donnees, f, indent=4, ensure_ascii=False)

def exporter_transcription(segments_liste: list, nom_base: str, dossier_sortie: Path, formats_demandes: dict) -> list:
    """Génère tous les fichiers demandés dans les paramètres."""
    dossier_sortie.mkdir(exist_ok=True, parents=True)
    
    fichiers_crees = []
    
    if formats_demandes.get("txt", True):
        chemin_txt = dossier_sortie / f"{nom_base}.txt"
        ecrire_txt(segments_liste, chemin_txt)
        fichiers_crees.append(str(chemin_txt))
        
    if formats_demandes.get("srt", True):
        chemin_srt = dossier_sortie / f"{nom_base}.srt"
        ecrire_srt(segments_liste, chemin_srt)
        fichiers_crees.append(str(chemin_srt))
        
    if formats_demandes.get("vtt", False):
        chemin_vtt = dossier_sortie / f"{nom_base}.vtt"
        ecrire_vtt(segments_liste, chemin_vtt)
        fichiers_crees.append(str(chemin_vtt))
        
    if formats_demandes.get("json", False):
        chemin_json = dossier_sortie / f"{nom_base}.json"
        ecrire_json(segments_liste, chemin_json)
        fichiers_crees.append(str(chemin_json))
        
    logging.info(f"Exportation terminée. Fichiers créés : {len(fichiers_crees)}")
    return fichiers_crees
