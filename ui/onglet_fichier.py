import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path
import threading
import os
import subprocess

from core.transcripteur import TranscripteurWhisper
from donnees.configuration import obtenir_config

class OngletFichier(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.chemin_fichier = None
        
        # Zone centrale (D&D géré par tkinterdnd2)
        self.zone_depot = ctk.CTkButton(
            self, 
            text="Glissez une vidéo ici ou cliquez pour parcourir\n\n(mp4, mkv, avi, mov, webm, m4v, flv)",
            font=ctk.CTkFont(size=16),
            fg_color=("gray85", "gray15"),
            text_color=("gray10", "gray90"),
            border_width=2,
            border_color="gray50",
            hover_color=("gray80", "gray20"),
            corner_radius=15,
            command=self._parcourir
        )
        self.zone_depot.pack(fill="x", padx=20, pady=20, ipady=40)
        
        # Enregistrement pour le Drag and Drop
        self.zone_depot.drop_target_register("DND_Files")
        self.zone_depot.dnd_bind("<<Drop>>", self._au_depot)
        
        # Champ texte chemin
        self.entree_chemin = ctk.CTkEntry(self, state="readonly", placeholder_text="Aucun fichier sélectionné")
        self.entree_chemin.pack(fill="x", padx=20, pady=(0, 20))
        
        # Aperçu
        ctk.CTkLabel(self, text="Aperçu en direct (10 dernières lignes) :", anchor="w").pack(fill="x", padx=20)
        self.zone_texte = ctk.CTkTextbox(self, height=150, state="disabled", wrap="word")
        self.zone_texte.pack(fill="both", expand=True, padx=20, pady=(5, 20))
        
        # Barre de progression
        self.label_statut = ctk.CTkLabel(self, text="En attente...")
        self.label_statut.pack(padx=20, pady=(0, 5))
        
        self.barre_progression = ctk.CTkProgressBar(self)
        self.barre_progression.set(0)
        self.barre_progression.pack(fill="x", padx=20, pady=(0, 20))
        
        # Boutons
        cadre_boutons = ctk.CTkFrame(self, fg_color="transparent")
        cadre_boutons.pack(fill="x", padx=20, pady=(0, 20))
        
        self.btn_lancer = ctk.CTkButton(
            cadre_boutons, 
            text="Lancer la transcription", 
            fg_color="#2FA572", 
            hover_color="#106A43",
            command=self._lancer_transcription,
            state="disabled"
        )
        self.btn_lancer.pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        self.btn_dossier = ctk.CTkButton(
            cadre_boutons, 
            text="Ouvrir le dossier de sortie", 
            command=self._ouvrir_dossier,
            state="disabled"
        )
        self.btn_dossier.pack(side="right", expand=True, fill="x", padx=(10, 0))

    def _au_depot(self, event):
        """Récupère le chemin brut glissé-déposé par l'utilisateur."""
        # Suivant le système (Windows), le chemin peut être de format "{C:/dossier/fichier.mp4}"
        chemin_brut = event.data
        if chemin_brut.startswith('{') and chemin_brut.endswith('}'):
            chemin_brut = chemin_brut[1:-1]
        
        self.chemin_fichier = Path(chemin_brut)
        
        # Simule le reste de l'action existante de Parcourir
        self.entree_chemin.configure(state="normal")
        self.entree_chemin.delete(0, "end")
        self.entree_chemin.insert(0, str(self.chemin_fichier))
        self.entree_chemin.configure(state="readonly")
        
        self.btn_lancer.configure(state="normal")
        self.zone_depot.configure(text=f"Fichier déposé :\n{self.chemin_fichier.name}")
        self.btn_dossier.configure(state="disabled")
        
        self.label_statut.configure(text="Prêt pour la transcription", text_color=("gray10", "gray90"))
        self.barre_progression.set(0)
        self._effacer_apercu()

    def _parcourir(self):
        fichiers = filedialog.askopenfilename(
            title="Sélectionnez une vidéo",
            filetypes=[("Fichiers vidéo", "*.mp4 *.mkv *.avi *.mov *.webm *.m4v *.flv"), ("Tous les fichiers", "*.*")]
        )
        if fichiers:
            self.chemin_fichier = Path(fichiers)
            self.entree_chemin.configure(state="normal")
            self.entree_chemin.delete(0, "end")
            self.entree_chemin.insert(0, str(self.chemin_fichier))
            self.entree_chemin.configure(state="readonly")
            
            self.btn_lancer.configure(state="normal")
            self.zone_depot.configure(text=f"Fichier sélectionné :\n{self.chemin_fichier.name}")
            self.btn_dossier.configure(state="disabled")
            
            self.label_statut.configure(text="Prêt pour la transcription", text_color=("gray10", "gray90"))
            self.barre_progression.set(0)
            self._effacer_apercu()
            
    def _effacer_apercu(self):
        self.zone_texte.configure(state="normal")
        self.zone_texte.delete("1.0", "end")
        self.zone_texte.configure(state="disabled")
        
    def _ajouter_texte_apercu(self, texte: str):
        self.zone_texte.configure(state="normal")
        self.zone_texte.insert("end", texte + "\n")
        
        # Garder seulement les 10 dernières lignes
        lignes = self.zone_texte.get("1.0", "end").split("\n")
        if len(lignes) > 12:
            self.zone_texte.delete("1.0", f"{len(lignes)-12}.0")
            
        self.zone_texte.see("end")
        self.zone_texte.configure(state="disabled")

    def _lancer_transcription(self):
        if not self.chemin_fichier: return
        
        self.btn_lancer.configure(state="disabled")
        self.btn_dossier.configure(state="disabled")
        self._effacer_apercu()
        
        # Lance le thread de transcription séparé pour ne pas geler CustomTkinter
        threading.Thread(target=self._worker_unique, daemon=True).start()
        
    def _maj_ui(self, widget, **kwargs):
        # Modification thread-safe de l'interface graphique via .after
        self.after(0, lambda: widget.configure(**kwargs))
        
    def _worker_unique(self):
        from donnees.gestionnaire_bdd import ajouter_job, mettre_a_jour_statut
        from core.extraction_audio import extraire_audio
        from core.formateur import exporter_transcription
        import time
        import logging
        
        try:
            self._maj_ui(self.label_statut, text="En attente de démarrage...")
            nom_base = self.chemin_fichier.stem
            modele = obtenir_config("modele_whisper", "base")
            langue = obtenir_config("langue", "fr")
            id_job = ajouter_job(self.chemin_fichier.name, modele, langue)
            
            dossier_sortie = Path(obtenir_config("dossier_sortie", "sorties")).resolve()
            dossier_sortie.mkdir(exist_ok=True, parents=True)
            
            # --- Etape 1 : Extraction Audio ---
            self._maj_ui(self.label_statut, text="Extraction audio en cours...")
            chemin_audio = dossier_sortie / f"{nom_base}_temp.wav"
            succes = extraire_audio(self.chemin_fichier, chemin_audio)
            
            if not succes:
                self._maj_ui(self.label_statut, text="Erreur lors de l'extraction audio", text_color="red")
                mettre_a_jour_statut(id_job, "Erreur")
                self._maj_ui(self.btn_lancer, state="normal")
                return
                
            # --- Etape 2 : Transcription ---
            self._maj_ui(self.label_statut, text="Chargement du modèle Whisper...")
            self.after(0, lambda: self.barre_progression.set(0.05))
            
            transcripteur = TranscripteurWhisper.obtenir_instance()
            transcripteur.charger_modele_si_necessaire(modele, obtenir_config("type_calcul", "float16"))
            
            def cb_progression(p):
                self.after(0, lambda: self.barre_progression.set(p / 100.0))
                self._maj_ui(self.label_statut, text=f"Transcription en cours... {p}%")
                
            def cb_segment(txt):
                self.after(0, lambda: self._ajouter_texte_apercu(txt))
                
            debut = time.time()
            segments, info = transcripteur.transcrire(
                str(chemin_audio), langue, cb_progression, cb_segment
            )
            duree = time.time() - debut
            
            # --- Etape 3 : Export et Nettoyage ---
            self._maj_ui(self.label_statut, text="Génération des fichiers de sortie...")
            exporter_transcription(segments, nom_base, dossier_sortie, obtenir_config("formats_sortie"))
            
            if chemin_audio.exists(): chemin_audio.unlink()
            
            mettre_a_jour_statut(id_job, "Terminé ✓", str(dossier_sortie), duree)
            
            # MAJ IU Finale
            self._maj_ui(self.label_statut, text="Terminé ✓", text_color="#2FA572")
            self.after(0, lambda: self.barre_progression.set(1.0))
            self._maj_ui(self.btn_dossier, state="normal")
            self._maj_ui(self.btn_lancer, state="normal")
            
            if obtenir_config("ouvrir_dossier", False):
                self._ouvrir_dossier()
                
        except Exception as e:
            logging.error(f"Erreur UI Fichier Unique: {e}")
            self._maj_ui(self.label_statut, text=f"Erreur: Vérifiez les logs.", text_color="red")
            self._maj_ui(self.btn_lancer, state="normal")
            
    def _ouvrir_dossier(self):
        dossier_sortie = Path(obtenir_config("dossier_sortie", "sorties")).resolve()
        os.startfile(dossier_sortie) # windows only as requested
