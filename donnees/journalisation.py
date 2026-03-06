import logging
from rich.logging import RichHandler
from pathlib import Path
from donnees.configuration import DOSSIER_JOURNAUX

def configurer_journalisation():
    """Configure la journalisation avec Rich pour le terminal et dans un fichier."""
    fichier_log = DOSSIER_JOURNAUX / "app.log"
    
    # Configuration du format du fichier log
    format_fichier = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Handler Fichier
    file_handler = logging.FileHandler(fichier_log, encoding="utf-8")
    file_handler.setFormatter(format_fichier)
    file_handler.setLevel(logging.DEBUG)
    
    # Handler Console avec Rich
    rich_handler = RichHandler(rich_tracebacks=True, markup=True)
    rich_handler.setLevel(logging.INFO)
    
    # Configure le Logger racine
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[rich_handler, file_handler],
        force=True # Écrase la configuration par défaut potentielle
    )
    
    logging.info("[bold green]Système de journalisation initialisé[/bold green] (Logs dans journaux/app.log)")

# Alias pour un accès simple
log = logging
