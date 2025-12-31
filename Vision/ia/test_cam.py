import cv2
cap = cv2.VideoCapture(0)
print("Tentative ouverture webcam...")
if not cap.isOpened():
    print("Webcam non ouverte")
else:
    print("Webcam ouverte")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("Impossible de lire la frame")
        break
    cv2.imshow("Test Webcam", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()
