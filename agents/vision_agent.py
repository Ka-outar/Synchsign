"""
Agent Vision : Détection et reconnaissance des signes en temps réel
"""

import cv2
import numpy as np


class VisionAgent:
    """
    Agent responsable de la capture vidéo et de la détection des mains
    Utilise OpenCV et la segmentation couleur pour détecter la main
    """
    
    def __init__(self):
        self.cap = None
        self.running = False
        
        # Plage de couleur de peau en HSV
        self.skin_lower = np.array([0, 20, 70])
        self.skin_upper = np.array([20, 150, 255])
    
    def start_camera(self, camera_id: int = 0) -> bool:
        """Démarrer la capture vidéo"""
        self.cap = cv2.VideoCapture(camera_id)
        if not self.cap.isOpened():
            raise RuntimeError("Impossible d'ouvrir la caméra")
        self.running = True
        return True
    
    def stop_camera(self):
        """Arrêter la capture vidéo"""
        self.running = False
        if self.cap:
            self.cap.release()
            self.cap = None
    
    def get_frame(self):
        """Capturer une frame"""
        if not self.cap or not self.running:
            return None
        ret, frame = self.cap.read()
        if not ret:
            return None
        return frame
    
    def detect_hand(self, frame: np.ndarray) -> np.ndarray:
        """Détecter la main par couleur de peau"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self.skin_lower, self.skin_upper)
        mask = cv2.medianBlur(mask, 5)
        mask = cv2.erode(mask, None, iterations=2)
        mask = cv2.dilate(mask, None, iterations=2)
        return mask
    
    def count_fingers(self, mask: np.ndarray) -> int:
        """
        Compter le nombre de doigts levés
        Utilise la méthode des défauts de convexité
        """
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return 0
        
        # Prendre le plus grand contour (la main)
        max_contour = max(contours, key=cv2.contourArea)
        
        # Calculer l'enveloppe convexe
        hull = cv2.convexHull(max_contour, returnPoints=False)
        if hull is None:
            return 0
        
        try:
            defects = cv2.convexityDefects(max_contour, hull)
            if defects is None:
                return 0
            
            finger_count = 0
            for i in range(defects.shape[0]):
                s, e, f, d = defects[i, 0]
                if d > 8000:  # Seuil pour éviter les petits défauts
                    finger_count += 1
            
            # Ajustement : finger_count + 1 donne le nombre de doigts
            return min(finger_count + 1, 5)
        except:
            return 0
    
    def recognize_sign(self, fingers: int) -> dict:
        """Reconnaître le signe à partir du nombre de doigts"""
        mapping = {
            0: {"sign": "POING", "confidence": 0.5},
            1: {"sign": "BONJOUR", "confidence": 0.85},
            2: {"sign": "MERCI", "confidence": 0.85},
            3: {"sign": "JE_T_AIME", "confidence": 0.85},
            4: {"sign": "QUATRE", "confidence": 0.80},
            5: {"sign": "BEAUCOUP", "confidence": 0.90}
        }
        return mapping.get(fingers, {"sign": "INCONNU", "confidence": 0.3})
    
    def process_frame(self, frame: np.ndarray) -> dict:
        """Traiter une frame complète : détection → reconnaissance"""
        if frame is None:
            return {"sign": "ERREUR", "confidence": 0.0}
        
        mask = self.detect_hand(frame)
        fingers = self.count_fingers(mask)
        result = self.recognize_sign(fingers)
        
        # Ajouter la frame annotée pour l'affichage
        annotated = frame.copy()
        cv2.putText(annotated, result["sign"], (50, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
        cv2.putText(annotated, f"Confiance: {result['confidence']*100:.0f}%", 
                   (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return {
            "sign": result["sign"],
            "confidence": result["confidence"],
            "fingers": fingers,
            "annotated_frame": annotated
        }