"""
Agent Avatar : Visualisation des signes
"""

import streamlit as st


class AvatarAgent:
    """
    Agent responsable de l'affichage des signes via un avatar
    Version textuelle enrichie pour la démonstration
    """
    
    def __init__(self):
        self.sign_styles = {
            "BONJOUR": {"color": "#4CAF50", "icon": "👋", "description": "Index levé - Salutation"},
            "MERCI": {"color": "#2196F3", "icon": "🙏", "description": "Deux doigts levés - Remerciement"},
            "JE_T_AIME": {"color": "#E91E63", "icon": "❤️", "description": "Trois doigts levés - Affection"},
            "AIDER": {"color": "#FF9800", "icon": "🤲", "description": "Main ouverte - Demande d'aide"},
            "URGENCE": {"color": "#F44336", "icon": "🚨", "description": "Mains croisées - Situation critique"},
            "AU_REVOIR": {"color": "#9C27B0", "icon": "👋", "description": "Main qui agite - Séparation"},
            "MERCI": {"color": "#4CAF50", "icon": "🙏", "description": "Main sur le menton - Gratitude"},
            "OUI": {"color": "#8BC34A", "icon": "👍", "description": "Pouce levé - Accord"},
            "NON": {"color": "#F44336", "icon": "👎", "description": "Index qui balance - Refus"},
            "POING": {"color": "#795548", "icon": "✊", "description": "Poing fermé"},
            "BEAUCOUP": {"color": "#FFC107", "icon": "🌟", "description": "Main ouverte secouée"},
            "QUATRE": {"color": "#00BCD4", "icon": "🖖", "description": "Quatre doigts levés"},
        }
        
        self.default_style = {"color": "#9E9E9E", "icon": "❓", "description": "Signe non reconnu"}
    
    def render(self, sign: str, confidence: float = 1.0):
        """
        Rendre le signe via l'avatar dans l'interface Streamlit
        """
        style = self.sign_styles.get(sign, self.default_style)
        
        # Déterminer la bordure selon la confiance
        border_color = "#00ff00" if confidence >= 0.7 else "#ffaa00" if confidence >= 0.4 else "#ff0000"
        
        html = f"""
        <div style="
            background: linear-gradient(135deg, {style['color']}20 0%, {style['color']}40 100%);
            border-radius: 20px;
            padding: 25px;
            text-align: center;
            border-left: 5px solid {border_color};
            margin: 15px 0;
            animation: fadeIn 0.5s ease-in;
        ">
            <div style="font-size: 64px; margin-bottom: 15px;">{style['icon']}</div>
            <div style="font-size: 32px; font-weight: bold; color: {style['color']};">
                {sign}
            </div>
            <div style="font-size: 16px; color: #666; margin-top: 10px;">
                {style['description']}
            </div>
            <div style="margin-top: 15px;">
                <div style="background-color: #e0e0e0; border-radius: 10px; height: 8px; width: 100%;">
                    <div style="background-color: {border_color}; width: {confidence*100}%; height: 8px; border-radius: 10px;"></div>
                </div>
                <div style="font-size: 12px; color: gray; margin-top: 5px;">Confiance: {confidence*100:.0f}%</div>
            </div>
        </div>
        <style>
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        </style>
        """
        
        st.markdown(html, unsafe_allow_html=True)
    
    def render_sequence(self, signs: list, confidences: list = None):
        """Rendre une séquence de signes"""
        if not confidences:
            confidences = [0.8] * len(signs)
        
        cols = st.columns(len(signs))
        for i, (col, sign) in enumerate(zip(cols, signs)):
            with col:
                self.render(sign, confidences[i] if i < len(confidences) else 0.8)