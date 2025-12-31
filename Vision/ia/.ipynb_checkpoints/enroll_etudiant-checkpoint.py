# -*- coding: utf-8 -*-

# =======================
# INITIALISATION DJANGO
# =======================
import os
import sys
import django
import cv2
import uuid
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, BASE_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# =======================
# IMPORTS DJANGO
# =======================
from django.core.files.base import ContentFile
from Vision.models import Etudiant

# =======================
# WEBCAM
# =======================
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Impossible d'accéder à la caméra")
    exit()

print("📸 Webcam prête pour l'enrôlement")

# =======================
# SAISIE INFORMATIONS
# =======================
mat = input("Matricule : ")
nom = input("Nom : ")
prenom = input("Prénom : ")
faculte = input("Faculté : ")
filiere = input("Filière : ")
promotion = input("Promotion : ")
datenaiss = input("Date de naissance (YYYY-MM-DD):")
datenaiss = datetime.strptime(datenaiss, "%Y-%m-%d").date()
numeros = input("Numéros :")


print("➡️ Appuyez sur 'c' pour capturer le visage")

# =======================
# CAPTURE PHOTO
# =======================
while True:
    ret, frame = cap.read()
    if not ret:
        print("Erreur de lecture caméra")
        break

    cv2.imshow("Enrôlement étudiant - Appuyez sur 'c'", frame)

    if cv2.waitKey(1) & 0xFF == ord('c'):
        break

cap.release()
cv2.destroyAllWindows()

# =======================
# SAUVEGARDE IMAGE
# =======================
filename = f"etudiant_{uuid.uuid4()}.jpg"
_, buffer = cv2.imencode('.jpg', frame)

photo_file = ContentFile(buffer.tobytes(), name=filename)

# =======================
# CRÉATION ÉTUDIANT
# =======================
Etudiant.objects.create(
    mat=mat,
    nom=nom,
    prenom=prenom,
    faculte=faculte,
    filiere=filiere,
    promotion=promotion,
    photo=photo_file,
    datenaiss=datenaiss,
    numeros=numeros
)

print("✅ Étudiant enrôlé avec succès")