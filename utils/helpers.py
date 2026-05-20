"""
Fonctions utilitaires communes pour SyncSign
"""

import cv2
import numpy as np

def draw_text_with_background(img, text, position, font_scale=1, color=(0,255,0), bg_color=(0,0,0)):
    """Dessiner du texte avec un fond"""
    font = cv2.FONT_HERSHEY_SIMPLEX
    thickness = 2
    
    # Obtenir la taille du texte
    (text_w, text_h), _ = cv2.getTextSize(text, font, font_scale, thickness)
    
    # Dessiner le fond
    x, y = position
    cv2.rectangle(img, (x-5, y-text_h-5), (x+text_w+5, y+5), bg_color, -1)
    
    # Dessiner le texte
    cv2.putText(img, text, (x, y), font, font_scale, color, thickness)
    
    return img

def resize_frame(frame, max_width=640):
    """Redimensionner l'image pour l'affichage"""
    h, w = frame.shape[:2]
    if w > max_width:
        ratio = max_width / w
        new_h = int(h * ratio)
        return cv2.resize(frame, (max_width, new_h))
    return frame

def get_finger_count(hand_landmarks):
    """
    Compter le nombre de doigts levés
    Basé sur les landmarks MediaPipe
    """
    fingers = []
    
    # Pouce (landmark 4) - comparaison horizontale
    if hand_landmarks.landmark[4].x > hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)
    
    # 4 autres doigts - comparaison verticale
    # Index (8 vs 6)
    if hand_landmarks.landmark[8].y < hand_landmarks.landmark[6].y:
        fingers.append(1)
    else:
        fingers.append(0)
    
    # Majeur (12 vs 10)
    if hand_landmarks.landmark[12].y < hand_landmarks.landmark[10].y:
        fingers.append(1)
    else:
        fingers.append(0)
    
    # Annulaire (16 vs 14)
    if hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y:
        fingers.append(1)
    else:
        fingers.append(0)
    
    # Auriculaire (20 vs 18)
    if hand_landmarks.landmark[20].y < hand_landmarks.landmark[18].y:
        fingers.append(1)
    else:
        fingers.append(0)
    
    return sum(fingers)

def fingers_to_text(finger_count):
    """Convertir le nombre de doigts en texte"""
    mapping = {
        0: ("✊", "POING", "Aucun signe"),
        1: ("☝️", "BONJOUR", "Salutation"),
        2: ("✌️", "MERCI", "Remerciement"),
        3: ("🤟", "JE T'AIME", "Amour/Amitié"),
        4: ("🖖", "QUATRE", "Nombre 4"),
        5: ("🖐️", "BEAUCOUP", "Beaucoup/Tous")
    }
    return mapping.get(finger_count, ("❓", "INCONNU", "Signe non reconnu"))