"""
Agent Traduction : Conversion texte naturel ↔ Langue des Signes
"""

import re


class TranslationAgent:
    """
    Agent responsable de la traduction entre le français
    et la Langue des Signes Française (LSF)
    """
    
    def __init__(self):
        self.dictionary = {
            # Salutations
            "bonjour": {"sign": "BONJOUR", "gesture": "Index levé"},
            "salut": {"sign": "BONJOUR", "gesture": "Index levé"},
            "au revoir": {"sign": "AU_REVOIR", "gesture": "Main qui agite"},
            "adieu": {"sign": "AU_REVOIR", "gesture": "Main qui agite"},
            
            # Politesse
            "merci": {"sign": "MERCI", "gesture": "Deux doigts levés (V)"},
            "s'il vous plaît": {"sign": "SVP", "gesture": "Main sur la poitrine"},
            "pardon": {"sign": "PARDON", "gesture": "Main sur le coeur"},
            
            # Émotions
            "je t'aime": {"sign": "JE_T_AIME", "gesture": "Trois doigts levés"},
            "amour": {"sign": "AMOUR", "gesture": "Mains croisées sur le coeur"},
            
            # Actions
            "aide": {"sign": "AIDER", "gesture": "Main ouverte vers le haut"},
            "aider": {"sign": "AIDER", "gesture": "Main ouverte vers le haut"},
            "manger": {"sign": "MANGER", "gesture": "Doigts vers la bouche"},
            "boire": {"sign": "BOIRE", "gesture": "Pouce vers la bouche"},
            
            # Urgences
            "docteur": {"sign": "DOCTEUR", "gesture": "Signe sur le poignet"},
            "hôpital": {"sign": "HOPITAL", "gesture": "Croix sur l'épaule"},
            "urgence": {"sign": "URGENCE", "gesture": "Mains croisées"},
            
            # Quantités
            "beaucoup": {"sign": "BEAUCOUP", "gesture": "Main ouverte secouée"},
            "peu": {"sign": "PEU", "gesture": "Pincette"},
            
            # Négation
            "non": {"sign": "NON", "gesture": "Index qui balance"},
            "oui": {"sign": "OUI", "gesture": "Pouce levé"},
        }
    
    def translate(self, text: str) -> dict:
        """
        Traduire un texte en français vers la LSF
        
        Args:
            text: Phrase en français
            
        Returns:
            Dictionnaire contenant la traduction, le geste et la confiance
        """
        if not text:
            return {"translation": "INCONNU", "gesture": "", "confidence": 0.0}
        
        text_clean = text.lower().strip()
        
        # Recherche exacte
        if text_clean in self.dictionary:
            result = self.dictionary[text_clean]
            return {
                "translation": result["sign"],
                "gesture": result["gesture"],
                "confidence": 0.95
            }
        
        # Recherche partielle
        for key, value in self.dictionary.items():
            if key in text_clean or text_clean in key:
                return {
                    "translation": value["sign"],
                    "gesture": value["gesture"],
                    "confidence": 0.75
                }
        
        # Traduction par défaut avec fallback RAG
        return {
            "translation": "SIGNE_INCONNU",
            "gesture": "Signe non trouvé dans la base",
            "confidence": 0.3,
            "needs_rag": True
        }
    
    def refine_with_context(self, text: str, context: dict) -> str:
        """Affiner la traduction avec le contexte RAG"""
        if context and context.get("closest_match"):
            return context["closest_match"]["sign"]
        return "SIGNE_INCONNU"
    
    def add_custom_translation(self, word: str, sign: str, gesture: str):
        """Ajouter une nouvelle traduction personnalisée"""
        self.dictionary[word.lower()] = {"sign": sign.upper(), "gesture": gesture}