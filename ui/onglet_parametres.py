import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path
from tkinter import messagebox

from ui.composants import CarteParametre
from donnees.configuration import obtenir_config, sauvegarder_config, _config_actuelle
from core.verification_gpu import obtenir_message_gpu

class OngletParametres(ctk.CTkScrollableFrame):
    def __init__(self, master, on_config_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_config_changed = on_config_changed
        self.grid_columnconfigure(0, weight=1)
        
        self._creer_section_gpu()
        self._creer_section_transcription()
        self._creer_section_fichiers()
        self._creer_section_traitement()
        self._creer_boutons_actions()
        
    def _creer_section_gpu(self):
        carte = CarteParametre(self, "Accélération Matérielle (GPU Nvidia)")
        carte.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        self.label_gpu = ctk.CTkLabel(
            carte.conteneur_interne, 
            text="Vérification en cours...", 
            justify="left"
        )
        self.label_gpu.pack(anchor="w", pady=5)
        
        btn_verif = ctk.CTkButton(
            carte.conteneur_interne, 
            text="Vérifier le GPU", 
            command=self._actualiser_gpu,
            width=150
        )
        btn_verif.pack(anchor="w", pady=(5, 0))
        
        # Premier appel (simulé rapide ou asynchrone idéalement, ici on force le premier synchrone)
        self.after(100, self._actualiser_gpu)

    def _actualiser_gpu(self):
        self.label_gpu.configure(text=obtenir_message_gpu())

    def _creer_section_transcription(self):
        carte = CarteParametre(self, "Modèle et Langue")
        carte.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        # Modèle
        cadre_mod = ctk.CTkFrame(carte.conteneur_interne, fg_color="transparent")
        cadre_mod.pack(fill="x", pady=5)
        ctk.CTkLabel(cadre_mod, text="Modèle Whisper :", width=120, anchor="w").pack(side="left")
        self.cb_modele = ctk.CTkComboBox(
            cadre_mod, 
            values=["tiny", "base", "small", "medium", "large-v3", "large-v3-turbo"],
            state="readonly"
        )
        self.cb_modele.set(obtenir_config("modele_whisper", "base"))
        self.cb_modele.pack(side="left", fill="x", expand=True, padx=10)
        
        # Langue
        cadre_lang = ctk.CTkFrame(carte.conteneur_interne, fg_color="transparent")
        cadre_lang.pack(fill="x", pady=5)
        ctk.CTkLabel(cadre_lang, text="Langue par défaut :", width=120, anchor="w").pack(side="left")
        self.cb_langue = ctk.CTkComboBox(
            cadre_lang, 
            values=["Français", "Anglais", "Espagnol", "Auto-détection"],
            state="readonly"
        )
        # Gestion min/maj
        langue_actuelle = obtenir_config("langue", "fr")
        if langue_actuelle == "fr": self.cb_langue.set("Français")
        elif langue_actuelle == "en": self.cb_langue.set("Anglais")
        elif langue_actuelle == "es": self.cb_langue.set("Espagnol")
        else: self.cb_langue.set("Auto-détection")
        self.cb_langue.pack(side="left", fill="x", expand=True, padx=10)
        
        # Formats de sortie
        cadre_fmt = ctk.CTkFrame(carte.conteneur_interne, fg_color="transparent")
        cadre_fmt.pack(fill="x", pady=5)
        ctk.CTkLabel(cadre_fmt, text="Formats de sortie :", width=120, anchor="w").pack(side="left")
        
        formats_defaut = obtenir_config("formats_sortie", {"txt": True, "srt": True})
        self.var_txt = ctk.BooleanVar(value=formats_defaut.get("txt", True))
        self.var_srt = ctk.BooleanVar(value=formats_defaut.get("srt", True))
        self.var_vtt = ctk.BooleanVar(value=formats_defaut.get("vtt", False))
        self.var_json = ctk.BooleanVar(value=formats_defaut.get("json", False))
        
        ctk.CTkCheckBox(cadre_fmt, text="TXT", variable=self.var_txt).pack(side="left", padx=5)
        ctk.CTkCheckBox(cadre_fmt, text="SRT", variable=self.var_srt).pack(side="left", padx=5)
        ctk.CTkCheckBox(cadre_fmt, text="VTT", variable=self.var_vtt).pack(side="left", padx=5)
        ctk.CTkCheckBox(cadre_fmt, text="JSON", variable=self.var_json).pack(side="left", padx=5)

    def _creer_section_fichiers(self):
        carte = CarteParametre(self, "Dossiers et Comportement")
        carte.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        
        # Dossier de sortie
        cadre_dos = ctk.CTkFrame(carte.conteneur_interne, fg_color="transparent")
        cadre_dos.pack(fill="x", pady=5)
        ctk.CTkLabel(cadre_dos, text="Dossier de sortie :", width=120, anchor="w").pack(side="left")
        
        self.var_dossier = ctk.StringVar(value=obtenir_config("dossier_sortie", str(Path("sorties").resolve())))
        self.entree_dossier = ctk.CTkEntry(cadre_dos, textvariable=self.var_dossier, state="readonly")
        self.entree_dossier.pack(side="left", fill="x", expand=True, padx=(10, 5))
        
        btn_parcourir = ctk.CTkButton(cadre_dos, text="Parcourir", width=80, command=self._parcourir_dossier)
        btn_parcourir.pack(side="left")
        
        # Cases à cocher
        self.var_ignorer = ctk.BooleanVar(value=obtenir_config("ignorer_transcrits", True))
        ctk.CTkCheckBox(
            carte.conteneur_interne, 
            text="Ignorer les fichiers déjà transcrits", 
            variable=self.var_ignorer
        ).pack(anchor="w", pady=(10, 5))
        
        self.var_ouvrir_dossier = ctk.BooleanVar(value=obtenir_config("ouvrir_dossier", False))
        ctk.CTkCheckBox(
            carte.conteneur_interne, 
            text="Ouvrir le dossier après la transcription (fichier unique)", 
            variable=self.var_ouvrir_dossier
        ).pack(anchor="w", pady=5)

    def _creer_section_traitement(self):
        carte = CarteParametre(self, "Performance et Traitement")
        carte.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        
        # Type de calcul
        cadre_calc = ctk.CTkFrame(carte.conteneur_interne, fg_color="transparent")
        cadre_calc.pack(fill="x", pady=5)
        ctk.CTkLabel(cadre_calc, text="Type de calcul :", width=120, anchor="w").pack(side="left")
        self.cb_calcul = ctk.CTkComboBox(
            cadre_calc, 
            values=["float16", "int8", "int8_float16", "float32"],
            state="readonly"
        )
        self.cb_calcul.set(obtenir_config("type_calcul", "float16"))
        self.cb_calcul.pack(side="left", fill="x", expand=True, padx=10)
        
        # Threads simultanés
        cadre_simu = ctk.CTkFrame(carte.conteneur_interne, fg_color="transparent")
        cadre_simu.pack(fill="x", pady=(10, 5))
        ctk.CTkLabel(cadre_simu, text="Jobs simultanés :", width=120, anchor="w").pack(side="left")
        
        self.var_simultanes = ctk.IntVar(value=int(obtenir_config("jobs_simultanes", 1)))
        
        self.label_val_simultanes = ctk.CTkLabel(cadre_simu, text=str(self.var_simultanes.get()), width=20)
        self.label_val_simultanes.pack(side="left", padx=5)
        
        def update_lbl(val):
            self.label_val_simultanes.configure(text=str(int(float(val))))
            
        curseur = ctk.CTkSlider(
            cadre_simu, 
            from_=1, to=4, 
            number_of_steps=3, 
            variable=self.var_simultanes,
            command=update_lbl
        )
        curseur.pack(side="left", fill="x", expand=True, padx=10)

    def _creer_boutons_actions(self):
        cadre_btn = ctk.CTkFrame(self, fg_color="transparent")
        cadre_btn.grid(row=4, column=0, sticky="ew", pady=20)
        
        btn_sauvegarder = ctk.CTkButton(
            cadre_btn, 
            text="Enregistrer les paramètres", 
            fg_color="#2FA572", hover_color="#106A43",
            command=self._sauvegarder
        )
        btn_sauvegarder.pack(side="right", padx=5)
        
        btn_reset = ctk.CTkButton(
            cadre_btn, 
            text="Réinitialiser par défaut", 
            fg_color="transparent", border_width=1, text_color=("gray10", "gray90"),
            command=self._reinitialiser
        )
        btn_reset.pack(side="right", padx=5)

    def _parcourir_dossier(self):
        dossier = filedialog.askdirectory(title="Sélectionner le dossier de sortie")
        if dossier:
            self.var_dossier.set(dossier)

    def _sauvegarder(self):
        # Mettre à jour le dictionnaire existant
        _config_actuelle["modele_whisper"] = self.cb_modele.get()
        
        lang_vue = self.cb_langue.get()
        if lang_vue == "Français": _config_actuelle["langue"] = "fr"
        elif lang_vue == "Anglais": _config_actuelle["langue"] = "en"
        elif lang_vue == "Espagnol": _config_actuelle["langue"] = "es"
        else: _config_actuelle["langue"] = "auto-détection"
            
        _config_actuelle["formats_sortie"] = {
            "txt": self.var_txt.get(),
            "srt": self.var_srt.get(),
            "vtt": self.var_vtt.get(),
            "json": self.var_json.get()
        }
        
        _config_actuelle["dossier_sortie"] = self.var_dossier.get()
        _config_actuelle["ignorer_transcrits"] = self.var_ignorer.get()
        _config_actuelle["ouvrir_dossier"] = self.var_ouvrir_dossier.get()
        _config_actuelle["type_calcul"] = self.cb_calcul.get()
        _config_actuelle["jobs_simultanes"] = int(float(self.var_simultanes.get()))
        
        sauvegarder_config(_config_actuelle)
        messagebox.showinfo("Succès", "Paramètres enregistrés avec succès.")
        
        if self.on_config_changed:
            self.on_config_changed()

    def _reinitialiser(self):
        if messagebox.askyesno("Confirmation", "Voulez-vous vraiment réinitialiser aux paramètres par défaut ?"):
            from donnees.configuration import CONFIG_DEFAUT
            _config_actuelle.clear()
            _config_actuelle.update(CONFIG_DEFAUT.copy())
            sauvegarder_config(_config_actuelle)
            
            # Simple rafraîchissement des valeurs de l'interface
            self.cb_modele.set(_config_actuelle["modele_whisper"])
            self.cb_langue.set("Français")
            self.var_txt.set(True)
            self.var_srt.set(True)
            self.var_vtt.set(False)
            self.var_json.set(False)
            self.var_dossier.set(_config_actuelle["dossier_sortie"])
            self.var_ignorer.set(True)
            self.var_ouvrir_dossier.set(False)
            self.cb_calcul.set("float16")
            self.var_simultanes.set(1)
            self.label_val_simultanes.configure(text="1")
            
            if self.on_config_changed:
                self.on_config_changed()
