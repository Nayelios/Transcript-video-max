import logging
from faster_whisper import WhisperModel

class TranscripteurWhisper:
    _instance = None
    _modele_charge = None
    _nom_modele_actuel = None

    @classmethod
    def obtenir_instance(cls):
        """Pattern Singleton pour garantir qu'un seul modèle est chargé à la fois en RAM/VRAM."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def charger_modele_si_necessaire(self, nom_modele: str, type_calcul: str, callback_info=None):
        """Charge le modèle Whisper si ce n'est pas déjà le cas ou s'il a changé."""
        if self._modele_charge is None or self._nom_modele_actuel != nom_modele:
            if callback_info:
                callback_info(f"Chargement du modèle {nom_modele} en mémoire...")
            logging.info(f"Chargement du modèle Whisper: {nom_modele} (Calcul: {type_calcul})")
            
            try:
                # device="auto" gère automatiquement CUDA si dispo, sinon CPU
                self._modele_charge = WhisperModel(
                    nom_modele, 
                    device="auto", 
                    compute_type=type_calcul
                )
                self._nom_modele_actuel = nom_modele
                logging.info(f"Modèle {nom_modele} chargé avec succès.")
            except Exception as e:
                logging.error(f"Erreur lors du chargement du modèle {nom_modele}: {e}")
                raise e

    def transcrire(self, chemin_audio: str, langue: str, callback_progression=None, callback_segment=None):
        """Lance la transcription locale et retourne les segments."""
        if not self._modele_charge:
            raise RuntimeError("Le modèle n'est pas chargé.")
            
        # Conversion du nom lisible vers code ISO
        lang = None
        langue_minuscule = langue.lower()
        if "français" in langue_minuscule: lang = "fr"
        elif "anglais" in langue_minuscule: lang = "en"
        elif "espagnol" in langue_minuscule: lang = "es"
        # Sinon (ex: Auto-détection), lang = None, le modèle la trouvera

        logging.info(f"Début de la transcription pour {chemin_audio} (Langue cible: {lang or 'Auto'})")
        
        segments_generateur, info = self._modele_charge.transcribe(
            chemin_audio, 
            language=lang,
            beam_size=5,
            vad_filter=True # Supprime les silences
        )
        
        langue_detectee = info.language
        duree_totale = info.duration
        
        logging.info(f"Langue détectée: {langue_detectee.upper()} (Probabilité: {info.language_probability:.2f})")
        
        segments_list = []
        for segment in segments_generateur:
            segments_list.append(segment)
            
            # Évaluation de la progression (approximative selon le temps)
            progression = min(100, int((segment.end / duree_totale) * 100)) if duree_totale > 0 else 0
            
            if callback_progression:
                callback_progression(progression)
                
            if callback_segment:
                callback_segment(segment.text)
                
        return segments_list, info
