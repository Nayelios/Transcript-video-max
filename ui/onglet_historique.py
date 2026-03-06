import customtkinter as ctk
import os
import subprocess
from tkinter import messagebox
from pathlib import Path
from donnees.gestionnaire_bdd import recuperer_jobs, vider_historique

class LigneHistoriqueData(ctk.CTkFrame):
    def __init__(self, master, donnees_job, master_onglet, **kwargs):
        super().__init__(master, fg_color=("gray85", "gray15"), corner_radius=0, **kwargs)
        self.master_onglet = master_onglet
        
        # donnees_job : (id, nom_fichier, modele, langue, duree_secondes, statut, date_ajout, chemin_sortie)
        self.id_job = donnees_job[0]
        self.nom_fichier = donnees_job[1]
        self.modele = donnees_job[2]
        self.langue = donnees_job[3]
        
        # Formatage durée
        duree_sec = donnees_job[4]
        self.duree = f"{int(duree_sec)}s" if duree_sec else "-"
            
        self.statut = donnees_job[5]
        
        # Formatage date
        try:
            date_ajout = donnees_job[6][:19] # Troncature des millisecondes
        except:
            date_ajout = donnees_job[6]
            
        self.chemin_sortie = donnees_job[7]
        
        # Grid layout for table appearance
        self.grid_columnconfigure((0,1,2,3,4,5,6), weight=1)
        self.grid_columnconfigure(0, weight=3) # Nom de fichier plus large
        
        ctk.CTkLabel(self, text=self.nom_fichier, anchor="w").grid(row=0, column=0, padx=5, sticky="ew")
        ctk.CTkLabel(self, text=self.modele).grid(row=0, column=1, padx=5)
        ctk.CTkLabel(self, text=self.langue).grid(row=0, column=2, padx=5)
        ctk.CTkLabel(self, text=self.duree).grid(row=0, column=3, padx=5)
        
        # Code couleur statut
        couleur_statut = ("gray20", "gray80")
        if "Terminé" in self.statut: couleur_statut = "#2FA572"
        elif "Erreur" in self.statut: couleur_statut = "#D94436"
        elif "Ignoré" in self.statut: couleur_statut = "#D98A2C"
        
        ctk.CTkLabel(self, text=self.statut, text_color=couleur_statut).grid(row=0, column=4, padx=5)
        ctk.CTkLabel(self, text=date_ajout, text_color=("gray50", "gray50")).grid(row=0, column=5, padx=5)
        
        # Bouton dossier
        if self.chemin_sortie and Path(self.chemin_sortie).exists():
            btn_ouvrir = ctk.CTkButton(self, text="Dossier", width=60, height=24, command=self._ouvrir_dossier)
            btn_ouvrir.grid(row=0, column=6, padx=5, pady=5)
        else:
            ctk.CTkLabel(self, text="-", text_color=("gray50", "gray50")).grid(row=0, column=6, padx=5)

    def _ouvrir_dossier(self):
        try:
            if os.name == 'nt':
                os.startfile(self.chemin_sortie)
            else:
                subprocess.Popen(['xdg-open', self.chemin_sortie])
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'ouvrir le dossier :\n{e}")

class OngletHistorique(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.statut_select = ctk.StringVar(value="Tous")
        
        self._creer_en_tete()
        
        # Tableau Headers
        header_frame = ctk.CTkFrame(self, fg_color=("gray75", "gray25"), height=30, corner_radius=0)
        header_frame.pack(fill="x", padx=10, pady=(10, 0))
        header_frame.grid_columnconfigure((0,1,2,3,4,5,6), weight=1)
        header_frame.grid_columnconfigure(0, weight=3)
        
        headers = ["Fichier", "Modèle", "Langue", "Durée", "Statut", "Date", "Action"]
        for i, col in enumerate(headers):
            anchor = "w" if i == 0 else "center"
            ctk.CTkLabel(header_frame, text=col, font=ctk.CTkFont(weight="bold")).grid(row=0, column=i, sticky=anchor if i==0 else "", pady=2)
            
        self.cadre_liste = ctk.CTkScrollableFrame(self)
        self.cadre_liste.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.actualiser_historique()

    def _creer_en_tete(self):
        cadre_filtres = ctk.CTkFrame(self, fg_color="transparent")
        cadre_filtres.pack(fill="x", padx=10, pady=(10, 0))
        
        ctk.CTkLabel(cadre_filtres, text="Filtre statut :").pack(side="left", padx=(0, 5))
        cb_statuts = ctk.CTkComboBox(
            cadre_filtres, 
            values=["Tous", "Terminé", "Erreur", "Ignoré", "En attente"],
            variable=self.statut_select,
            command=lambda _: self.actualiser_historique(),
            state="readonly",
            width=120
        )
        cb_statuts.pack(side="left")
        
        btn_refresh = ctk.CTkButton(cadre_filtres, text="Actualiser", width=100, command=self.actualiser_historique)
        btn_refresh.pack(side="left", padx=10)
        
        btn_vider = ctk.CTkButton(
            cadre_filtres, 
            text="Vider l'historique", 
            fg_color="transparent", 
            border_width=1,
            text_color="#D94436",
            border_color="#D94436",
            hover_color="#3D120E",
            width=130, 
            command=self._vider_historique
        )
        btn_vider.pack(side="right")

    def actualiser_historique(self):
        for widget in self.cadre_liste.winfo_children():
            widget.destroy()
            
        filtre = self.statut_select.get()
        jobs = recuperer_jobs(limite=100, filtre_statut=filtre)
        
        if not jobs:
            lbl_vide = ctk.CTkLabel(self.cadre_liste, text="Aucun enregistrement trouvé.", text_color=("gray50", "gray50"))
            lbl_vide.pack(pady=20)
            return
            
        for idx, job in enumerate(jobs):
            # Alternance de couleurs (optionnel, mais propre)
            ligne = LigneHistoriqueData(self.cadre_liste, job, self)
            ligne.pack(fill="x", pady=1)

    def _vider_historique(self):
        if messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer tout l'historique des transcriptions ?"):
            vider_historique()
            self.actualiser_historique()
