import cv2
import time
import uuid
from ultralytics import YOLO
from django.utils import timezone
from django.core.files.base import ContentFile

from Vision.models import Infraction, ClasseTenueNonConforme
from Vision.ia.face_utils import extract_face, load_student_faces, recognize_student

CONFIDENCE_THRESHOLD = 0.70
COOLDOWN_SECONDS = 15
last_infraction_time = 0

MODEL_PATH = "Vision/ia/model/best.pt"
model = YOLO(MODEL_PATH)

cap = cv2.VideoCapture(0)
students_faces = load_student_faces()

def gen_frames():
    global last_infraction_time

    while True:
        success, frame = cap.read()
        if not success:
            break

        results = model(frame)
        annotated = results[0].plot()

        current_time = time.time()

        for box in results[0].boxes:
            confidence = float(box.conf[0])
            class_id = int(box.cls[0])
            class_name = model.names[class_id]

            if confidence < CONFIDENCE_THRESHOLD:
                continue
            if current_time - last_infraction_time < COOLDOWN_SECONDS:
                continue

            classe_obj, _ = ClasseTenueNonConforme.objects.get_or_create(
                nomclass=class_name
            )

            filename = f"preuve_{uuid.uuid4()}.jpg"
            _, buffer = cv2.imencode('.jpg', frame)

            infraction = Infraction.objects.create(
                classe=classe_obj,
                preuvephoto=ContentFile(buffer.tobytes(), name=filename),
                date=timezone.now(),
                reconnu=False
            )

            face = extract_face(frame)
            if face is not None and students_faces:
                etudiant = recognize_student(face, students_faces)
                if etudiant:
                    infraction.etudiant = etudiant
                    infraction.reconnu = True
                    infraction.save()

            last_infraction_time = current_time
            break

        ret, buffer = cv2.imencode('.jpg', annotated)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
