import cv2
import os
import numpy as np
from Vision.models import Etudiant
# =======================================
# Détecteur de visages OpenCV (Haar)
# =======================================
CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(CASCADE_PATH)
# =======================================
# ORB (OpenCV standard)
# =======================================
orb = cv2.ORB_create(nfeatures=1000)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def extract_face(image):
    """
    Détecte et extrait le premier visage trouvé dans une image
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.3,
        minNeighbors=5
    )
    if len(faces) == 0:
        print("[DEBUG] Aucun visage détecté")
        return None
    x, y, w, h = faces[0]
    face = gray[y:y+h, x:x+w]
    print("[DEBUG] Visage extrait")
    return face
def load_student_faces():
    """
    Charge les visages étudiants + calcule les descripteurs ORB
    """
    students_data = []
    for student in Etudiant.objects.exclude(photo=""):
        img_path = student.photo.path
        if not os.path.exists(img_path):
            continue
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue
        img = cv2.resize(img, (200, 200))
        kp, des = orb.detectAndCompute(img, None)
        if des is None:
            continue
        students_data.append({
            "etudiant": student,
            "descriptors": des
        })
        print(f"[DEBUG] ORB chargé pour {student.mat}")
    print(f"[DEBUG] Total visages ORB chargés : {len(students_data)}")
    return students_data
def recognize_student(face, students_data, min_matches=25):
    """
    Reconnaissance faciale via ORB
    """
    face = cv2.resize(face, (200, 200))
    kp_face, des_face = orb.detectAndCompute(face, None)
    if des_face is None:
        print("[DEBUG] Aucun descripteur sur le visage détecté")
        return None
    best_match = None
    best_score = 0
    for data in students_data:
        matches = bf.match(des_face, data["descriptors"])
        matches = sorted(matches, key=lambda x: x.distance)
        score = len(matches)
        print(f"[DEBUG] Matchs avec {data['etudiant'].mat} : {score}")
        if score > best_score:
            best_score = score
            best_match = data["etudiant"]
    print(f"[DEBUG] Meilleur score ORB : {best_score}")
    if best_score >= min_matches:
        print(f"[DEBUG] Étudiant reconnu : {best_match.mat}")
        return best_match
    print("[DEBUG] Aucun étudiant reconnu (score insuffisant)")
    return None