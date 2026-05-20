"""
Orchestrateur Hiérarchique LangGraph
Version corrigée - Tous les nœuds sont correctement connectés
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from agents.vision_agent import VisionAgent
from agents.translation_agent import TranslationAgent
from agents.avatar_agent import AvatarAgent
from rag.vector_store import SignRAG
from human_in_loop.validator import HumanValidator


class MissionState(TypedDict):
    """État global de la mission"""
    mission_type: Literal["sign_to_text", "text_to_sign"]
    input_data: str | None
    frame: any
    detected_sign: str | None
    translation: str | None
    confidence: float
    needs_validation: bool
    validated_output: str | None
    error: str | None


class SyncSignOrchestrator:
    """
    Orchestrateur Hiérarchique
    """
    
    def __init__(self, confidence_threshold: float = 0.7):
        self.confidence_threshold = confidence_threshold
        self.vision_agent = VisionAgent()
        self.translation_agent = TranslationAgent()
        self.avatar_agent = AvatarAgent()
        self.rag = SignRAG()
        self.validator = HumanValidator()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Construction du graphe d'états LangGraph"""
        
        workflow = StateGraph(MissionState)
        
        # Ajouter les nœuds
        workflow.add_node("vision", self._vision_node)
        workflow.add_node("translate", self._translate_node)
        workflow.add_node("human_validation", self._human_validation_node)
        workflow.add_node("render_avatar", self._render_avatar_node)
        
        # Définir le point d'entrée
        workflow.set_entry_point("vision")
        
        # Transitions
        workflow.add_conditional_edges(
            "vision",
            self._after_vision,
            {
                "translate": "translate",
                "human_validation": "human_validation"
            }
        )
        
        workflow.add_conditional_edges(
            "translate",
            self._after_translation,
            {
                "render_avatar": "render_avatar",
                "human_validation": "human_validation"
            }
        )
        
        workflow.add_edge("human_validation", "render_avatar")
        workflow.add_edge("render_avatar", END)
        
        return workflow.compile()
    
    def _vision_node(self, state: MissionState) -> MissionState:
        """Agent Vision"""
        if state["mission_type"] != "sign_to_text" or state.get("frame") is None:
            return state
        
        result = self.vision_agent.process_frame(state["frame"])
        state["detected_sign"] = result["sign"]
        state["confidence"] = result["confidence"]
        return state
    
    def _translate_node(self, state: MissionState) -> MissionState:
        """Agent Traduction"""
        if state["mission_type"] == "sign_to_text":
            # Traduire le signe détecté en texte
            if state.get("detected_sign"):
                state["translation"] = state["detected_sign"]
        else:
            # Traduire le texte en signe
            text = state.get("input_data", "")
            if text:
                result = self.translation_agent.translate(text)
                state["translation"] = result["translation"]
                state["confidence"] = result["confidence"]
        
        return state
    
    def _human_validation_node(self, state: MissionState) -> MissionState:
        """Validation humaine"""
        data_to_validate = state.get("detected_sign") or state.get("translation") or ""
        validated = self.validator.request_validation(
            data=data_to_validate,
            confidence=state["confidence"],
            context={"mission_type": state["mission_type"]}
        )
        state["validated_output"] = validated
        state["needs_validation"] = False
        if validated:
            state["translation"] = validated
        return state
    
    def _render_avatar_node(self, state: MissionState) -> MissionState:
        """Affichage avatar"""
        output = state.get("validated_output") or state.get("translation") or state.get("detected_sign") or "INCONNU"
        self.avatar_agent.render(output, state["confidence"])
        return state
    
    def _after_vision(self, state: MissionState) -> str:
        """Décision après vision"""
        if state.get("mission_type") != "sign_to_text":
            return "translate"
        
        if state.get("confidence", 1.0) < self.confidence_threshold:
            return "human_validation"
        return "translate"
    
    def _after_translation(self, state: MissionState) -> str:
        """Décision après traduction"""
        if state.get("confidence", 1.0) < self.confidence_threshold:
            return "human_validation"
        return "render_avatar"
    
    def process_sign_to_text(self, frame) -> dict:
        """Mission : Signes → Texte"""
        initial_state: MissionState = {
            "mission_type": "sign_to_text",
            "input_data": None,
            "frame": frame,
            "detected_sign": None,
            "translation": None,
            "confidence": 0.0,
            "needs_validation": False,
            "validated_output": None,
            "error": None
        }
        result = self.graph.invoke(initial_state)
        return {
            "sign": result.get("detected_sign"),
            "translation": result.get("translation"),
            "confidence": result.get("confidence"),
            "validated": result.get("validated_output")
        }
    
    def process_text_to_sign(self, text: str) -> dict:
        """Mission : Texte → Signes"""
        initial_state: MissionState = {
            "mission_type": "text_to_sign",
            "input_data": text,
            "frame": None,
            "detected_sign": None,
            "translation": None,
            "confidence": 0.0,
            "needs_validation": False,
            "validated_output": None,
            "error": None
        }
        result = self.graph.invoke(initial_state)
        return {
            "original": text,
            "translation": result.get("translation"),
            "confidence": result.get("confidence"),
            "validated": result.get("validated_output")
        }
    
    def get_workflow_diagram(self) -> str:
        return """
        Schema du workflow:
        
        vision → [confiance < seuil?] → human_validation → render_avatar → END
                     ↓
                  translate → [confiance < seuil?] → human_validation → render_avatar → END
        """