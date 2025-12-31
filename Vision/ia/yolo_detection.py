# =======================
# INITIALISATION DJANGO
# =======================
import os
import sys
import django
import time
import uuid
import cv2
print("SCRIPT FILE =", __file__)
print("CWD =", os.getcwd())
print("SYS.PATH BEFORE =", sys.path)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
print("SYS.PATH AFTER =", sys.path)
django.setup()
# =======================
# IMPORTS DJANGO
# =======================
from django.core.files.base import ContentFile
from django.utils import timezone
from Vision.models import Infraction, ClasseTenueNonConforme
# =======================
# IMPORT YOLO
# =======================
from ultralytics import YOLO
# =======================
# IMPORT RECONNAISSANCE FACIALE
# =======================
from Vision.ia.face_utils import (
    extract_face,
    load_student_faces,
    recognize_student
)
# =======================
# CONFIGURATION
# =======================
CONFIDENCE_THRESHOLD = 0.70
COOLDOWN_SECONDS = 15
last_infraction_time = 0
# =======================
# CHARGEMENT DU MODÈLE YOLO
# =======================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'ia', 'model', 'best.pt')
model = YOLO(MODEL_PATH)
print("Modèle YOLO chargé avec succès")
# =======================
# CHARGEMENT VISAGES ÉTUDIANTS
# =======================
print("Chargement des visages étudiants...")
students_faces = load_student_faces()
print(f"{len(students_faces)} visages étudiants chargés")
# =======================
# WEBCAM
# =======================
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Impossible d'accéder à la caméra")
    exit()
print("Caméra ouverte avec succès")
# =======================
# BOUCLE PRINCIPALE
# =======================
while True:
    ret, frame = cap.read()
    if not ret:
        print("Erreur de lecture de la frame")
        break
    results = model(frame)
    annotated_frame = results[0].plot()
    cv2.imshow("Détection tenue non conforme", annotated_frame)
    current_time = time.time()
    # =======================
    # ANALYSE DES DÉTECTIONS
    # =======================
    for box in results[0].boxes:
        confidence = float(box.conf[0])
        class_id = int(box.cls[0])
        class_name = model.names[class_id]
        if confidence < CONFIDENCE_THRESHOLD:
            continue
        if current_time - last_infraction_time < COOLDOWN_SECONDS:
            continue
        print(f"Infraction détectée : {class_name} ({confidence:.2f})")
        # =======================
        # CLASSE EN BASE
        # =======================
        classe_obj, _ = ClasseTenueNonConforme.objects.get_or_create(
            nomclass=class_name
        )
        # =======================
        # SAUVEGARDE IMAGE
        # =======================
        filename = f"preuve_{uuid.uuid4()}.jpg"
        _, buffer = cv2.imencode('.jpg', frame)
        infraction = Infraction.objects.create(
            classe=classe_obj,
            preuvephoto=ContentFile(buffer.tobytes(), name=filename),
            date=timezone.now(),
            reconnu=False
        )
        # =======================
        # RECONNAISSANCE FACIALE
        # =======================
        face = extract_face(frame)
        if face is not None and students_faces:
            etudiant = recognize_student(face, students_faces)
            if etudiant:
                infraction.etudiant = etudiant
                infraction.reconnu = True
                infraction.save()
                print(f"Étudiant reconnu : {etudiant.nom} {etudiant.prenom}")
            else:
                print("Visage détecté mais aucun étudiant reconnu")
        else:
            print("Aucun visage détecté")
        last_infraction_time = current_time
        print("Infraction enregistrée en base")
        break  # une seule infraction par cycle
        
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
# =======================
# NETTOYAGE
# =======================
cap.release()
cv2.destroyAllWindows()
print("Caméra libérée, programme arrêté")