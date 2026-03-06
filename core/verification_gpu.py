import logging

def verifier_gpu() -> dict:
    """Vérifie la présence et les capacités du GPU Nvidia."""
    info = {
        "cuda_disponible": False, 
        "nom": "Aucun", 
        "memoire_totale_mo": 0, 
        "recommandation_type": "int8"
    }
    
    try:
        import torch
        if torch.cuda.is_available():
            info["cuda_disponible"] = True
            info["nom"] = torch.cuda.get_device_name(0)
            mem_mo = torch.cuda.get_device_properties(0).total_memory / (1024**2)
            info["memoire_totale_mo"] = mem_mo
            
            # Recommandation selon la VRAM (8 Go VRAM permet le float16 confortablement avec des petits/moyens modèles)
            if mem_mo > 8000:
                info["recommandation_type"] = "float16"
            else:
                info["recommandation_type"] = "int8_float16"
                
            logging.info(f"GPU détecté via Torch: {info['nom']} ({mem_mo:.0f} Mo VRAM)")
    except ImportError:
        # Fallback pour vérifier via ctranslate2 si torch n'est pas installé
        try:
            import ctranslate2
            cuda_devs = ctranslate2.get_supported_compute_types("cuda")
            if cuda_devs:
                info["cuda_disponible"] = True
                info["nom"] = "GPU Nvidia (Détecté via ctranslate2)"
                info["recommandation_type"] = "float16" if "float16" in cuda_devs else "int8"
                logging.info(f"GPU détecté via ctranslate2: {info['nom']}")
        except Exception as e2:
            logging.warning(f"Impossible de vérifier le GPU via ctranslate2: {e2}")
    except Exception as e:
         logging.warning(f"Impossible de vérifier le GPU via Torch: {e}")
            
    return info

def obtenir_message_gpu(info: dict = None) -> str:
    """Formate les informations du GPU en texte pour l'interface graphique."""
    if info is None:
        info = verifier_gpu()
        
    if info["cuda_disponible"]:
        mem = info.get("memoire_totale_mo", 0)
        gpu_nom = info.get("nom", "GPU Nvidia")
        if mem > 0:
            return f"GPU détecté : {gpu_nom} — {mem/1024:.1f} Go VRAM\n(Type de calcul recommandé : {info['recommandation_type']})"
        return f"{gpu_nom} détecté\n(Type de calcul recommandé : {info['recommandation_type']})"
    else:
        return "Aucun GPU compatible détecté — Traitement sur CPU (très lent)"
