import json
import logging
from pathlib import Path

# Chemins par défaut
CHEMIN_APP = Path(__file__).parent.parent.resolve()
FICHIER_CONFIG = CHEMIN_APP / "config.json"
DOSSIER_SORTIES = CHEMIN_APP / "sorties"
DOSSIER_JOURNAUX = CHEMIN_APP / "journaux"

# Configuration par défaut
CONFIG_DEFAUT = {
    "modele_whisper": "base",
    "langue": "fr",
    "formats_sortie": {
        "txt": True,
        "srt": True,
        "vtt": False,
        "json": False
    },
    "dossier_sortie": str(DOSSIER_SORTIES),
    "ignorer_transcrits": True,
    "ouvrir_dossier": False,
    "jobs_simultanes": 1,
    "type_calcul": "float16"
}

def init_dossiers():
    """Crée les dossiers nécessaires s'ils n'existent pas."""
    DOSSIER_SORTIES.mkdir(exist_ok=True, parents=True)
    DOSSIER_JOURNAUX.mkdir(exist_ok=True, parents=True)

def charger_config() -> dict:
    """Charge la configuration depuis config.json ou crée une config par défaut."""
    init_dossiers()
    if not FICHIER_CONFIG.exists():
        sauvegarder_config(CONFIG_DEFAUT)
        return CONFIG_DEFAUT.copy()
    
    try:
        with open(FICHIER_CONFIG, "r", encoding="utf-8") as f:
            config_utilisateur = json.load(f)
            
        # Fusion avec les valeurs par défaut pour les clés manquantes
        config_complete = CONFIG_DEFAUT.copy()
        for cle, valeur in config_utilisateur.items():
            if isinstance(valeur, dict) and cle in config_complete:
                config_complete[cle].update(valeur)
            else:
                config_complete[cle] = valeur
        return config_complete
    except Exception as e:
        logging.error(f"Erreur lors du chargement de la config: {e}. Retour à la config par défaut.")
        return CONFIG_DEFAUT.copy()

def sauvegarder_config(config: dict):
    """Sauvegarde la configuration dans config.json."""
    try:
        with open(FICHIER_CONFIG, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logging.error(f"Erreur lors de la sauvegarde de la config: {e}")

_config_actuelle = charger_config()

def obtenir_config(cle: str, defaut=None):
    """Obtient une valeur de la configuration."""
    return _config_actuelle.get(cle, defaut)

def mettre_a_jour_config(cle: str, valeur):
    """Met à jour une clé de la configuration et la sauvegarde."""
    _config_actuelle[cle] = valeur
    sauvegarder_config(_config_actuelle)
