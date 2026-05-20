"""
Human-in-the-loop : Validation humaine pour les cas critiques
"""

import streamlit as st
from typing import Optional, Dict


class HumanValidator:
    """
    Système de validation humaine pour garantir la sécurité et la fiabilité
    Intervient lorsque la confiance de l'agent est faible
    """
    
    def __init__(self):
        self.validation_history = []
    
    def request_validation(self, data: str, confidence: float, context: Dict = None) -> Optional[str]:
        """
        Demander une validation humaine pour une action critique
        
        Args:
            data: Donnée à valider (signe ou traduction)
            confidence: Niveau de confiance de l'agent (0-1)
            context: Contexte supplémentaire
        
        Returns:
            Donnée validée/corrigée, ou None si rejetée
        """
        
        # Si confiance suffisante, pas besoin de validation
        if confidence >= 0.75:
            return data
        
        # Interface de validation
        st.warning("## ⚠️ Intervention humaine requise")
        st.write(f"**Niveau de confiance de l'agent :** {confidence*100:.0f}%")
        
        if confidence < 0.5:
            st.error("🔴 Confiance très faible - Validation obligatoire")
        else:
            st.info("🟡 Confiance modérée - Vérification recommandée")
        
        st.write(f"**Proposition de l'agent :** `{data}`")
        
        # Options de validation
        col1, col2, col3 = st.columns(3)
        
        validated_data = None
        
        with col1:
            if st.button("✅ Valider", key="hl_validate"):
                validated_data = data
                self._log_validation(data, confidence, "validated")
        
        with col2:
            correction = st.text_input("✏️ Correction:", value=data, key="hl_correction")
            if st.button("📝 Soumettre", key="hl_submit"):
                validated_data = correction
                self._log_validation(data, confidence, f"corrected_to_{correction}")
        
        with col3:
            if st.button("❌ Rejeter", key="hl_reject"):
                validated_data = None
                self._log_validation(data, confidence, "rejected")
        
        return validated_data
    
    def _log_validation(self, data: str, confidence: float, decision: str):
        """Enregistrer l'historique des validations"""
        self.validation_history.append({
            "data": data,
            "confidence": confidence,
            "decision": decision
        })
    
    def get_validation_stats(self) -> Dict:
        """Retourner les statistiques des validations"""
        if not self.validation_history:
            return {"total": 0, "validation_rate": 0}
        
        total = len(self.validation_history)
        validated = sum(1 for v in self.validation_history if v["decision"] == "validated")
        
        return {
            "total": total,
            "validated": validated,
            "rejected": total - validated,
            "validation_rate": validated / total if total > 0 else 0
        }