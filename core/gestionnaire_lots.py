import threading
import queue
import logging
import time
from pathlib import Path

from core.transcripteur import TranscripteurWhisper
from core.extraction_audio import extraire_audio
from core.formateur import exporter_transcription
from donnees.gestionnaire_bdd import ajouter_job, mettre_a_jour_statut
from donnees.configuration import obtenir_config

class GestionnaireLots:
    def __init__(self, callback_maj_ui=None):
        self.file_attente = queue.Queue()
        self.threads_actifs = []
        
        # Events pour le contrôle d'exécution
        self.en_pause = threading.Event()
        self.en_pause.set() # True = pas en pause
        self.annuler = threading.Event()
        
        self.callback_maj_ui = callback_maj_ui
        self.transcripteur = TranscripteurWhisper.obtenir_instance()
        
    def ajouter_fichiers(self, liste_chemins: list):
        """Ajoute de nouveaux fichiers dans la file d'attente d'exécution."""
        for chemin in liste_chemins:
            self.file_attente.put(Path(chemin))
            
    def demarrer(self):
        """Démarre le traitement du lot complet."""
        self.annuler.clear()
        self.en_pause.set()
        
        nb_threads = int(obtenir_config("jobs_simultanes", 1))
        
        # Nettoyer les références des anciens threads terminés
        self.threads_actifs = [t for t in self.threads_actifs if t.is_alive()]
        
        for _ in range(nb_threads):
            t = threading.Thread(target=self._worker, daemon=True)
            t.start()
            self.threads_actifs.append(t)
            
    def mettre_en_pause(self):
        """Met la file d'attente en pause (le fichier en cours se termine ou non selon la granularité)."""
        self.en_pause.clear()
        
    def reprendre(self):
        """Relance la file d'attente après une pause."""
        self.en_pause.set()
        
    def arreter(self):
        """Annule complètement l'exécution."""
        self.annuler.set()
        self.en_pause.set() # Débloquer pour que la boucle puisse s'arrêter
        
        # On vide brutalement la file d'attente
        while not self.file_attente.empty():
            try:
                self.file_attente.get_nowait()
            except queue.Empty:
                break
                
    def _worker(self):
        """Boucle du thread de traitement récupérant les fichiers un à un."""
        while not self.annuler.is_set():
            try:
                # Timeout pour permettre l'interruption par event
                chemin_fichier = self.file_attente.get(timeout=1)
            except queue.Empty:
                break # File vide, on termine le thread
                
            self.en_pause.wait() # Bloque si l'application est en statut 'Pause'
            if self.annuler.is_set(): break
            
            try:
                self._traiter_fichier(chemin_fichier)
            except Exception as e:
                logging.error(f"Erreur critique sur {chemin_fichier.name}: {e}")
            finally:
                self.file_attente.task_done()
                
    def _traiter_fichier(self, chemin_video: Path):
        """Traitement complet d'un fichier vidéo (Extraction -> Transcription -> Export)."""
        nom_base = chemin_video.stem
        
        modele = obtenir_config("modele_whisper", "base")
        langue = obtenir_config("langue", "fr")
        id_job = ajouter_job(chemin_video.name, modele, langue)
        
        chemin_sortie_dossier = Path(obtenir_config("dossier_sortie", str(Path("sorties").resolve())))
        chemin_sortie_dossier.mkdir(exist_ok=True, parents=True) # S'assurer que le dossier existe
        
        # Filtre "Ignorer les transcriptions existantes"
        if obtenir_config("ignorer_transcrits", True):
            if (chemin_sortie_dossier / f"{nom_base}.txt").exists():
                logging.info(f"Fichier {chemin_video.name} déjà transcrit (ignoré).")
                mettre_a_jour_statut(id_job, "Ignoré")
                if self.callback_maj_ui:
                    self.callback_maj_ui(str(chemin_video), "Ignoré", 100)
                return
        
        if self.callback_maj_ui:
            self.callback_maj_ui(str(chemin_video), "Extraction audio...", 0)
        
        mettre_a_jour_statut(id_job, "En cours")
        
        # --- ETAPE 1 : Extraction Audio ---
        chemin_audio = chemin_sortie_dossier / f"{nom_base}_temp.wav"
        succes_audio = extraire_audio(chemin_video, chemin_audio)
        
        if not succes_audio:
            mettre_a_jour_statut(id_job, "Erreur")
            if self.callback_maj_ui:
                self.callback_maj_ui(str(chemin_video), "Erreur audio", 0)
            return
            
        if self.annuler.is_set(): return
        
        # --- ETAPE 2 : Transcription ---
        if self.callback_maj_ui:
            self.callback_maj_ui(str(chemin_video), "Chargement du modèle...", 5)
            
        type_calcul = obtenir_config("type_calcul", "float16")
        duree_exec = 0
        
        try:
            debut_temps = time.time()
            self.transcripteur.charger_modele_si_necessaire(modele, type_calcul)
            
            def cb_prog(progression):
                if self.callback_maj_ui:
                    # Ne pas surcharger l'UI si nécessaire, on passe la progression globale
                    self.callback_maj_ui(str(chemin_video), f"Transcription... {progression}%", progression)
            
            def cb_seg(texte):
                pass # Utile pour l'onglet 'Fichier Unique', moins pour le lot
            
            segments, info_whisper = self.transcripteur.transcrire(
                str(chemin_audio), 
                langue,
                callback_progression=cb_prog,
                callback_segment=cb_seg
            )
            duree_exec = time.time() - debut_temps
            
            # --- ETAPE 3 : Exportation des rendus ---
            if self.callback_maj_ui:
                self.callback_maj_ui(str(chemin_video), "Génération fichiers...", 99)
                
            exporter_transcription(
                segments, 
                nom_base, 
                chemin_sortie_dossier, 
                obtenir_config("formats_sortie")
            )
            
            # --- ETAPE 4 : Nettoyage final et succès ---
            if chemin_audio.exists():
                try: chemin_audio.unlink()
                except: pass
                
            mettre_a_jour_statut(
                id_job, 
                "Terminé ✓", 
                str(chemin_sortie_dossier), 
                duree_exec
            )
            
            if self.callback_maj_ui:
                self.callback_maj_ui(str(chemin_video), "Terminé ✓", 100)
            
        except Exception as e:
            logging.error(f"Erreur de transcription pour {chemin_video.name}: {e}")
            mettre_a_jour_statut(id_job, "Erreur")
            if self.callback_maj_ui:
                self.callback_maj_ui(str(chemin_video), "Erreur", 0)
            if chemin_audio.exists():
                try: chemin_audio.unlink()
                except: pass
