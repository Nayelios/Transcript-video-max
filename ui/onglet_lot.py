import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path
import datetime

class LigneLot(ctk.CTkFrame):
    def __init__(self, master, nom_fichier: str, **kwargs):
        super().__init__(master, fg_color=("gray85", "gray15"), corner_radius=5, **kwargs)
        self.pack_propagate(False)
        self.configure(height=40)
        
        # ⬜ En attente | 🔄 En cours | ✅ Terminé | ❌ Erreur | ⏭ Ignoré
        self.label_icone = ctk.CTkLabel(self, text="⬜", width=30)
        self.label_icone.pack(side="left", padx=5)
        
        self.label_nom = ctk.CTkLabel(self, text=nom_fichier, anchor="w")
        self.label_nom.pack(side="left", fill="x", expand=True, padx=5)
        
        self.label_statut = ctk.CTkLabel(self, text="En attente", width=120, anchor="e", text_color=("gray50", "gray50"))
        self.label_statut.pack(side="right", padx=10)

    def maj_statut(self, statut: str):
        if "Terminé" in statut:
            self.label_icone.configure(text="✅")
            self.label_statut.configure(text=statut, text_color="#2FA572") # Vert
        elif "Erreur" in statut:
            self.label_icone.configure(text="❌")
            self.label_statut.configure(text=statut, text_color="#D94436") # Rouge
        elif "Ignoré" in statut:
            self.label_icone.configure(text="⏭")
            self.label_statut.configure(text=statut, text_color="#D98A2C") # Jaune/Orange
        elif "En cours" in statut or "Extraction" in statut or "Transcription" in statut or "Chargement" in statut:
            self.label_icone.configure(text="🔄")
            self.label_statut.configure(text=statut, text_color="#3B8ED0") # Bleu
        else:
            self.label_icone.configure(text="⬜")
            self.label_statut.configure(text=statut, text_color=("gray50", "gray50"))


class OngletLot(ctk.CTkFrame):
    def __init__(self, master, gestionnaire_lots, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.gestionnaire = gestionnaire_lots
        self.lignes_fichiers = {}
        self.total_fichiers = 0
        self.fichiers_traites = 0
        
        # Liaison callback pour que le backend dise à l'UI de se mettre à jour
        self.gestionnaire.callback_maj_ui = self._recevoir_maj_worker
        
        self._creer_interface()

    def _recevoir_maj_worker(self, chemin: str, statut: str, progression: int):
        # Utilisation de .after pour éviter les problèmes liés à Tkinter + Threading
        self.after(0, lambda: self._maj_ui(chemin, statut, progression))

    def _maj_ui(self, chemin: str, statut: str, progression: int):
        path_obj = Path(chemin)
        nom = path_obj.name
        
        # Mise à jour de la liste
        if chemin in self.lignes_fichiers:
            self.lignes_fichiers[chemin].maj_statut(statut)
            
        # Comptage et Logs
        if "Terminé" in statut or "Erreur" in statut or "Ignoré" in statut:
            self.fichiers_traites += 1
            texte_prog = f"{self.fichiers_traites} / {self.total_fichiers} fichiers traités"
            self.label_prog_globale.configure(text=texte_prog)
            
            prog_glob = self.fichiers_traites / max(1, self.total_fichiers)
            self.barre_globale.set(prog_glob)
            
            self._ajouter_log(f"[{nom}] {statut}")
            
        elif "en cours" in statut.lower():
            # MAJ de la barre individuelle
            self.barre_actuelle.set(progression / 100.0)
            self.label_prog_actuelle.configure(text=f"Fichier actuel : {progression}%")
            
    def _creer_interface(self):
        # Section Haut : Dossier
        cadre_haut = ctk.CTkFrame(self, fg_color="transparent")
        cadre_haut.pack(fill="x", padx=10, pady=10)
        
        btn_dossier = ctk.CTkButton(cadre_haut, text="Sélectionner un dossier", command=self._choisir_dossier)
        btn_dossier.pack(side="left")
        
        self.entree_dossier = ctk.CTkEntry(cadre_haut, state="readonly", placeholder_text="Aucun dossier sélectionné")
        self.entree_dossier.pack(side="left", fill="x", expand=True, padx=10)
        
        # Section Milieu : Liste
        self.cadre_liste = ctk.CTkScrollableFrame(self)
        self.cadre_liste.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Section Progression
        cadre_prog = ctk.CTkFrame(self, fg_color=("gray90", "gray16"), corner_radius=8)
        cadre_prog.pack(fill="x", padx=10, pady=(0, 10), ipady=5)
        
        self.label_prog_globale = ctk.CTkLabel(cadre_prog, text="0 / 0 fichiers traités")
        self.label_prog_globale.pack(anchor="w", padx=10, pady=(5,0))
        self.barre_globale = ctk.CTkProgressBar(cadre_prog)
        self.barre_globale.set(0)
        self.barre_globale.pack(fill="x", padx=10, pady=(0, 10))
        
        self.label_prog_actuelle = ctk.CTkLabel(cadre_prog, text="Fichier actuel : 0%", text_color=("gray30", "gray70"))
        self.label_prog_actuelle.pack(anchor="w", padx=10)
        self.barre_actuelle = ctk.CTkProgressBar(cadre_prog)
        self.barre_actuelle.set(0)
        self.barre_actuelle.pack(fill="x", padx=10, pady=(0, 10))
        
        # Section Contrôles
        cadre_ctrl = ctk.CTkFrame(self, fg_color="transparent")
        cadre_ctrl.pack(fill="x", padx=10, pady=(0, 10))
        
        self.btn_lancer = ctk.CTkButton(cadre_ctrl, text="Lancer le lot", fg_color="#2FA572", hover_color="#106A43", command=self._lancer_lot, state="disabled")
        self.btn_lancer.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        self.btn_pause = ctk.CTkButton(cadre_ctrl, text="Mettre en pause", fg_color="#D98A2C", hover_color="#B9721D", command=self._pause_lot, state="disabled")
        self.btn_pause.pack(side="left", expand=True, fill="x", padx=5)
        
        self.btn_annuler = ctk.CTkButton(cadre_ctrl, text="Annuler", fg_color="#D94436", hover_color="#A92E22", command=self._annuler_lot, state="disabled")
        self.btn_annuler.pack(side="left", expand=True, fill="x", padx=(5, 0))
        
        # Section Logs
        ctk.CTkLabel(self, text="Journal de traitement :", anchor="w").pack(fill="x", padx=10)
        self.zone_log = ctk.CTkTextbox(self, height=120, state="disabled")
        self.zone_log.pack(fill="x", padx=10, pady=(0, 10))

    def _ajouter_log(self, message: str):
        self.zone_log.configure(state="normal")
        heure = datetime.datetime.now().strftime("%H:%M:%S")
        self.zone_log.insert("end", f"[{heure}] {message}\n")
        self.zone_log.see("end")
        self.zone_log.configure(state="disabled")

    def _choisir_dossier(self):
        dossier = filedialog.askdirectory(title="Sélectionnez le dossier contenant les vidéos")
        if dossier:
            self.entree_dossier.configure(state="normal")
            self.entree_dossier.delete(0, "end")
            self.entree_dossier.insert(0, dossier)
            self.entree_dossier.configure(state="readonly")
            
            extensions_supportees = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".m4v", ".flv"}
            path_dossier = Path(dossier)
            fichiers_video = [f for f in path_dossier.iterdir() if f.is_file() and f.suffix.lower() in extensions_supportees]
            
            # Nettoyage et interface reset
            for widget in self.cadre_liste.winfo_children():
                widget.destroy()
            self.lignes_fichiers.clear()
            
            if not fichiers_video:
                self._ajouter_log("Aucune vidéo trouvée dans le dossier.")
                self.btn_lancer.configure(state="disabled")
                return
                
            self.total_fichiers = len(fichiers_video)
            self.fichiers_traites = 0
            self.label_prog_globale.configure(text=f"0 / {self.total_fichiers} fichiers prêts")
            self.barre_globale.set(0)
            self.barre_actuelle.set(0)
            
            chemins = []
            for f in sorted(fichiers_video, key=lambda x: x.name):
                chemins.append(str(f))
                ligne = LigneLot(self.cadre_liste, f.name)
                ligne.pack(fill="x", pady=2)
                self.lignes_fichiers[str(f)] = ligne
                
            # On demande au gestionnaire de préparer la file d'attente
            # L'effacer avant en cas de re-sélection
            self.gestionnaire.arreter() # Force clear
            self.gestionnaire.ajouter_fichiers(chemins)
            
            self._ajouter_log(f"{self.total_fichiers} fichiers préparés pour le lot.")
            self.btn_lancer.configure(state="normal")

    def _lancer_lot(self):
        self.btn_lancer.configure(state="disabled")
        self.btn_pause.configure(state="normal")
        self.btn_annuler.configure(state="normal")
        self._ajouter_log("Démarrage du traitement par lot...")
        self.gestionnaire.demarrer()
        
    def _pause_lot(self):
        if self.gestionnaire.en_pause.is_set(): # Actuellement en exécution
            self.gestionnaire.mettre_en_pause()
            self.btn_pause.configure(text="Reprendre", fg_color="#2FA572", hover_color="#106A43")
            self._ajouter_log("Lot mis en pause (en attente de la fin du fichier en cours).")
        else: # Actuellement en pause
            self.gestionnaire.reprendre()
            self.btn_pause.configure(text="Mettre en pause", fg_color="#D98A2C", hover_color="#B9721D")
            self._ajouter_log("Reprise du traitement.")

    def _annuler_lot(self):
        self._ajouter_log("Annulation demandée. Arrêt dès que possible...")
        self.gestionnaire.arreter()
        self.btn_pause.configure(state="disabled")
        self.btn_annuler.configure(state="disabled")
        self.btn_lancer.configure(state="normal")
