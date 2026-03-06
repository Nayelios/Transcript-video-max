import customtkinter as ctk
import sys
import os

# Contournement du crash "OMP: Error #15: Initializing libiomp5md.dll" 
# fréquent sous Windows avec PyTorch et CTranslate2.
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# CTranslate2 a parfois besoin des DLLs CUDA liées avec PyTorch sous Windows
if os.name == "nt":
    try:
        import site
        # Ajout du chemin bin système 
        for p in site.getsitepackages() + [site.getusersitepackages()]:
            torch_lib = os.path.join(p, "torch", "lib")
            if os.path.exists(torch_lib):
                os.add_dll_directory(torch_lib)
                os.environ["PATH"] = torch_lib + os.pathsep + os.environ.get("PATH", "")
                break
    except Exception:
        pass

# Configuration initiale des dossiers/chemins
from donnees.journalisation import configurer_journalisation
from donnees.gestionnaire_bdd import creer_base_de_donnees
from donnees.configuration import charger_config

# Coeur de métier
from core.gestionnaire_lots import GestionnaireLots

# Interface
from ui.onglet_fichier import OngletFichier
from ui.onglet_lot import OngletLot
from ui.onglet_historique import OngletHistorique
from ui.onglet_parametres import OngletParametres
from ui.composants import BarreStatutBas

from tkinterdnd2 import TkinterDnD, DND_FILES

class TkinterDnD_CTk(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

class ApplicationWhisper(TkinterDnD_CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Whisper Transcripteur - Local & GPU")
        self.geometry("900x700")
        self.minsize(800, 600)
        
        # Initialisations critiques
        configurer_journalisation()
        charger_config()
        creer_base_de_donnees()
        
        # Lancement du gestionnaire background
        self.gestionnaire_lots = GestionnaireLots()
        
        # Construction de l'interface principale
        self._creer_interface()
        
    def _creer_interface(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # TabView principal
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=0, padx=20, pady=(10, 10), sticky="nsew")
        
        self.tabview.add("Fichier unique")
        self.tabview.add("Lot de fichiers")
        self.tabview.add("Historique")
        self.tabview.add("Paramètres")
        
        # Remplissage des onglets
        self.onglet_fichier = OngletFichier(self.tabview.tab("Fichier unique"))
        self.onglet_fichier.pack(fill="both", expand=True)
        
        self.onglet_lot = OngletLot(self.tabview.tab("Lot de fichiers"), self.gestionnaire_lots)
        self.onglet_lot.pack(fill="both", expand=True)
        
        self.onglet_historique = OngletHistorique(self.tabview.tab("Historique"))
        self.onglet_historique.pack(fill="both", expand=True)
        
        self.onglet_parametres = OngletParametres(self.tabview.tab("Paramètres"))
        self.onglet_parametres.pack(fill="both", expand=True)
        
        # Rafraichir l'historique quand on clique sur l'onglet
        def au_changement_onglet():
            if self.tabview.get() == "Historique":
                self.onglet_historique.actualiser_historique()
                
        self.tabview.configure(command=au_changement_onglet)
        
        # Barre de statut en bas
        self.barre_statut = BarreStatutBas(self)
        self.barre_statut.grid(row=1, column=0, sticky="ew")

if __name__ == "__main__":
    # Thème global
    ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
    ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"
    
    app = ApplicationWhisper()
    app.mainloop()
