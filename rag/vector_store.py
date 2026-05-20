"""
RAG Agentique : Base de connaissances vectorielle pour la LSF
"""

import json
import numpy as np
from typing import List, Dict, Optional


class SignRAG:
    """
    Système de Retrieval-Augmented Generation pour la Langue des Signes
    Permet aux agents de récupérer des connaissances contextuelles
    """
    
    def __init__(self):
        self.knowledge_base = self._init_knowledge_base()
    
    def _init_knowledge_base(self) -> Dict:
        """Initialiser la base de connaissances avec des entrées structurées"""
        return {
            "BONJOUR": {
                "sign": "BONJOUR",
                "description": "Salutation polie en LSF. Index levé, mouvement de l'avant vers l'arrière.",
                "contexts": ["salutation", "politesse", "rencontre"],
                "difficulty": "facile",
                "video_ref": "bonjour_lsf.mp4"
            },
            "MERCI": {
                "sign": "MERCI",
                "description": "Expression de gratitude. Main ouverte du menton vers l'avant.",
                "contexts": ["remerciement", "politesse", "gratitude"],
                "difficulty": "facile",
                "video_ref": "merci_lsf.mp4"
            },
            "JE_T_AIME": {
                "sign": "JE_T_AIME",
                "description": "Expression affective. Trois doigts levés (pouce, index, auriculaire).",
                "contexts": ["amour", "affection", "famille"],
                "difficulty": "moyen",
                "video_ref": "je_t_aime_lsf.mp4"
            },
            "URGENCE": {
                "sign": "URGENCE",
                "description": "Situation critique. Mains croisées devant la poitrine, expression faciale inquiète.",
                "contexts": ["medical", "danger", "urgence", "securite"],
                "difficulty": "moyen",
                "priority": "high",
                "video_ref": "urgence_lsf.mp4"
            },
            "DOCTEUR": {
                "sign": "DOCTEUR",
                "description": "Professionnel de santé. Signe sur le poignet, comme pour prendre le pouls.",
                "contexts": ["medical", "sante", "hopital"],
                "difficulty": "moyen",
                "video_ref": "docteur_lsf.mp4"
            },
            "HOPITAL": {
                "sign": "HOPITAL",
                "description": "Établissement de soins. Croix sur l'épaule.",
                "contexts": ["medical", "sante", "urgence"],
                "difficulty": "moyen",
                "video_ref": "hopital_lsf.mp4"
            },
            "AIDER": {
                "sign": "AIDER",
                "description": "Demander ou proposer de l'aide. Main ouverte vers le haut.",
                "contexts": ["assistance", "aide", "secours"],
                "difficulty": "facile",
                "video_ref": "aider_lsf.mp4"
            }
        }
    
    def search(self, query: str, top_k: int = 3) -> Optional[Dict]:
        """
        Rechercher les entrées les plus pertinentes dans la base
        
        Utilise une recherche sémantique simple basée sur les mots-clés.
        En production, remplacer par des embeddings (sentence-transformers).
        """
        if not query:
            return None
        
        query_lower = query.lower()
        scores = []
        
        for key, value in self.knowledge_base.items():
            score = 0
            
            # Correspondance exacte du signe
            if key.lower() == query_lower:
                score = 1.0
            
            # Correspondance dans la description
            if value["description"].lower().find(query_lower) != -1:
                score += 0.7
            
            # Correspondance dans les contextes
            for context in value["contexts"]:
                if context in query_lower:
                    score += 0.5
            
            # Mot-clés spéciaux
            if query_lower in ["urgent", "danger", "medical"] and "urgence" in value["contexts"]:
                score += 0.8
            
            if score > 0:
                scores.append((score, key, value))
        
        # Trier par score
        scores.sort(key=lambda x: x[0], reverse=True)
        
        if not scores:
            return None
        
        # Retourner les top_k résultats
        results = []
        for i in range(min(top_k, len(scores))):
            score, key, value = scores[i]
            results.append({
                "sign": key,
                "description": value["description"],
                "contexts": value["contexts"],
                "relevance_score": score,
                "priority": value.get("priority", "normal")
            })
        
        return {
            "query": query,
            "results": results,
            "closest_match": results[0] if results else None,
            "has_relevant_context": len(results) > 0
        }
    
    def get_context_for_agent(self, query: str) -> str:
        """Formater le contexte pour un agent"""
        result = self.search(query)
        if not result or not result["results"]:
            return f"Aucune information contextuelle trouvee pour '{query}'."
        
        context = f"Contexte pour '{query}':\n"
        for r in result["results"]:
            context += f"- {r['sign']}: {r['description']}\n"
        
        return context
    
    def add_sign(self, sign: str, description: str, contexts: List[str], difficulty: str = "moyen"):
        """Ajouter dynamiquement un nouveau signe à la base"""
        self.knowledge_base[sign.upper()] = {
            "sign": sign.upper(),
            "description": description,
            "contexts": contexts,
            "difficulty": difficulty,
            "video_ref": f"{sign.lower()}_lsf.mp4"
        }
        return True