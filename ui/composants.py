import customtkinter as ctk

class CarteParametre(ctk.CTkFrame):
    """Un conteneur visuel avec un fond légèrement différent pour grouper des options."""
    def __init__(self, master, titre: str, **kwargs):
        super().__init__(master, fg_color=("gray90", "gray16"), corner_radius=8, **kwargs)
        
        self.label_titre = ctk.CTkLabel(
            self, 
            text=titre, 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.label_titre.pack(anchor="w", padx=15, pady=(15, 5))
        
        self.conteneur_interne = ctk.CTkFrame(self, fg_color="transparent")
        self.conteneur_interne.pack(fill="both", expand=True, padx=15, pady=(0, 15))


class BarreStatutBas(ctk.CTkFrame):
    """Barre en bas de fenêtre pour afficher un message."""
    def __init__(self, master, **kwargs):
        super().__init__(master, height=30, fg_color=("gray85", "gray10"), corner_radius=0, **kwargs)
        self.pack_propagate(False)
        self.label = ctk.CTkLabel(self, text="Prêt", font=ctk.CTkFont(size=12))
        self.label.pack(side="left", padx=10)

    def set_texte(self, texte: str):
        self.label.configure(text=texte)
