import sqlite3
import datetime
from pathlib import Path
from donnees.configuration import CHEMIN_APP
import logging

CHEMIN_BDD = CHEMIN_APP / "historique.db"

def _obtenir_connexion():
    """Ouvre et retourne une connexion à la base de données sqlite."""
    # check_same_thread=False permet un accès cross-thread pour les écritures des workers
    return sqlite3.connect(CHEMIN_BDD, check_same_thread=False)

def creer_base_de_donnees():
    """Génère la base SQLite si elle n'existe pas."""
    with _obtenir_connexion() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom_fichier TEXT NOT NULL,
                modele TEXT NOT NULL,
                langue TEXT,
                duree_secondes REAL,
                statut TEXT NOT NULL,
                date_ajout TIMESTAMP NOT NULL,
                chemin_sortie TEXT
            )
        ''')
        conn.commit()
    logging.info("Base de données historique.db chargée.")

def ajouter_job(nom_fichier: str, modele: str, langue: str) -> int:
    """Ajoute un job et retourne son ID."""
    with _obtenir_connexion() as conn:
        cursor = conn.cursor()
        date_actuelle = datetime.datetime.now()
        cursor.execute('''
            INSERT INTO jobs (nom_fichier, modele, langue, statut, date_ajout)
            VALUES (?, ?, ?, ?, ?)
        ''', (nom_fichier, modele, langue, 'En attente', date_actuelle))
        conn.commit()
        return cursor.lastrowid

def mettre_a_jour_statut(id_job: int, statut: str, chemin_sortie: str = None, duree: float = None):
    """Met à jour le statut, et optionnellement le chemin_sortie et la duree."""
    with _obtenir_connexion() as conn:
        cursor = conn.cursor()
        
        champs = ["statut = ?"]
        valeurs = [statut]
        
        if chemin_sortie is not None:
            champs.append("chemin_sortie = ?")
            valeurs.append(chemin_sortie)
            
        if duree is not None:
            champs.append("duree_secondes = ?")
            valeurs.append(duree)
            
        valeurs.append(id_job)
        
        requete = f"UPDATE jobs SET {', '.join(champs)} WHERE id = ?"
        cursor.execute(requete, valeurs)
        conn.commit()

def recuperer_jobs(limite=100, filtre_statut="Tous"):
    """Récupère les jobs avec une limite et un filtre de statut."""
    with _obtenir_connexion() as conn:
        cursor = conn.cursor()
        requete = "SELECT id, nom_fichier, modele, langue, duree_secondes, statut, date_ajout, chemin_sortie FROM jobs"
        valeurs = []
        
        if filtre_statut != "Tous":
            requete += " WHERE statut LIKE ?"
            # On cherche par mot clé approximatif
            valeurs.append(f"%{filtre_statut}%")
            
        requete += " ORDER BY date_ajout DESC LIMIT ?"
        valeurs.append(limite)
        
        cursor.execute(requete, valeurs)
        return cursor.fetchall()
        
def vider_historique():
    """Vide la table de tous les jobs."""
    with _obtenir_connexion() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM jobs")
        conn.commit()
    logging.info("Historique des jobs vidé.")
