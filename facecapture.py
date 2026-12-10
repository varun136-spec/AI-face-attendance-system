import cv2
import mediapipe as mp
import os

# -------------------------------
# MediaPipe Initialization
# -------------------------------
mp_face_detection = mp.solutions.face_detection

face_detector = mp_face_detection.FaceDetection(
    model_selection=1,
    min_detection_confidence=0.6
)

# -------------------------------
# Capture Function
# -------------------------------
def capture_faces(student_id):

    folder = os.path.join("dataset", str(student_id))
    os.makedirs(folder, exist_ok=True)

    camera = cv2.VideoCapture(0)

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    count = 0
    frame_count = 0

    print("Press 'Q' to quit.")

    while True:

        success, frame = camera.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = face_detector.process(rgb)

        if results.detections:

            for detection in results.detections:

                bbox = detection.location_data.relative_bounding_box

                h, w, _ = frame.shape

                x = int(bbox.xmin * w)
                y = int(bbox.ymin * h)
                bw = int(bbox.width * w)
                bh = int(bbox.height * h)

                # Margin
                margin = 25

                x = max(0, x - margin)
                y = max(0, y - margin)

                bw = min(w - x, bw + 2 * margin)
                bh = min(h - y, bh + 2 * margin)

                face = frame[y:y+bh, x:x+bw]

                if face.size == 0:
                    continue

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + bw, y + bh),
                    (0, 255, 0),
                    2
                )

                frame_count += 1

                # Save every 5th frame
                if frame_count % 5 == 0:

                    count += 1

                    face = cv2.resize(face, (320, 320))

                    cv2.imwrite(
                        os.path.join(folder, f"{count}.jpg"),
                        face
                    )

                    cv2.putText(
                        frame,
                        f"Captured : {count}/30",
                        (10, 35),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2
                    )

        cv2.imshow("Face Registration", frame)

        key = cv2.waitKey(1)

        if key == ord('q'):
            break

        if count >= 30:
            break

    camera.release()
    cv2.destroyAllWindows()

    print("Face Registration Completed!")