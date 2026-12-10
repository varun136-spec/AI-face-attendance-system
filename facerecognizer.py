import os
import cv2
import time
import threading
import numpy as np
from numpy.linalg import norm
from insightface.app import FaceAnalysis

from database import get_student
from face_utils import detect_face_with_box
from attendance import mark_attendance


class FaceRecognizer:

    def __init__(self):

        
        self.app = FaceAnalysis(name="buffalo_l")
        self.app.prepare(ctx_id=-1, det_size=(320, 320))

        # Recognition Threshold
        self.threshold = 0.65

        # Student Embeddings
        self.students = {}

        # Camera Frame
        self.frame = None

        # Thread Control
        self.running = True

        # Thread Lock
        self.lock = threading.Lock()

        # Latest Recognition Result
        self.last_result = None

        # Attendance Popup
        self.status_text = ""
        self.status_color = (0, 255, 0)
        self.status_end_time = 0

        # Prevent continuous DB calls
        self.current_student = None
        self.last_seen_time = 0

    

    def load_students(self):

        if not os.path.exists("dataset"):
            print("Dataset folder not found.")
            return

        for sid in os.listdir("dataset"):

            folder = os.path.join("dataset", sid)

            if not os.path.isdir(folder):
                continue

            student = get_student(sid)

            if student is None:
                continue

            embeddings = []

            for image_name in os.listdir(folder):

                image_path = os.path.join(folder, image_name)

                image = cv2.imread(image_path)

                if image is None:
                    continue

                faces = self.app.get(image)

                if faces:
                    embeddings.append(faces[0].embedding)

            if len(embeddings) == 0:
                continue

            average_embedding = np.mean(
                embeddings,
                axis=0
            )

            self.students[sid] = {

                "name": student[1],
                "embedding": average_embedding

            }

        print("=" * 50)
        print(f"Students Loaded : {len(self.students)}")
        print("=" * 50)

    

    def compare(self, embedding):

        best_match = None
        highest_score = -1

        for sid, data in self.students.items():

            score = np.dot(
                embedding,
                data["embedding"]
            ) / (
                norm(embedding) *
                norm(data["embedding"])
            )

            if score > highest_score:

                highest_score = score

                best_match = {

                    "id": sid,
                    "name": data["name"],
                    "score": score

                }

        return best_match

    

    def recognition_worker(self):

        while self.running:

            if self.frame is None:
                time.sleep(0.01)
                continue

            frame = self.frame.copy()

            face, box = detect_face_with_box(frame)

            if face is None:

                self.current_student = None

                time.sleep(0.02)
                continue

            faces = self.app.get(face)

            if not faces:
                continue

            embedding = faces[0].embedding

            match = self.compare(embedding)

            if match and match["score"] >= self.threshold:

                student = get_student(match["id"])

                now = time.time()

               
                if student:

                    if (
                        self.current_student != student[0]
                        or
                        now - self.last_seen_time > 5
                    ):

                        marked = mark_attendance(student)

                        if marked:

                            self.status_text = "Attendance Marked"

                            self.status_color = (0, 255, 0)

                        else:

                            self.status_text = "Already Marked Today"

                            self.status_color = (0, 255, 255)

                        self.status_end_time = time.time() + 2

                        self.current_student = student[0]

                    self.last_seen_time = now

                result = {

                    "box": box,
                    "name": match["name"],
                    "score": match["score"]

                }

            else:

                self.current_student = None

                result = {

                    "box": box,
                    "name": "Unknown",
                    "score": 0

                }

            with self.lock:

                self.last_result = result

            # Recognition every 250ms
            time.sleep(0.25)
                

    def start(self):

        cam = cv2.VideoCapture(0)

        cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        print("\nCamera Started...")
        print("Press Q to Quit\n")

        recognition_thread = threading.Thread(
            target=self.recognition_worker,
            daemon=True
        )

        recognition_thread.start()

        fps_time = time.time()

        while True:

            success, frame = cam.read()

            if not success:
                break

            frame = cv2.flip(frame, 1)

            # Latest frame for recognition thread
            self.frame = frame.copy()

            with self.lock:
                result = self.last_result


            if result:

                x, y, w, h = result["box"]

                if result["name"] == "Unknown":

                    color = (0, 0, 255)

                else:

                    color = (0, 255, 0)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    result["name"],
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2
                )

                if result["name"] != "Unknown":

                    cv2.putText(
                        frame,
                        f'Confidence : {result["score"]*100:.2f}%',
                        (10, 35),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.75,
                        (0, 255, 0),
                        2
                    )

                else:

                    cv2.putText(
                        frame,
                        "Unknown Person",
                        (10, 35),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.75,
                        (0, 0, 255),
                        2
                    )

            

            if time.time() < self.status_end_time:

                cv2.rectangle(
                    frame,
                    (8, 60),
                    (360, 105),
                    (40, 40, 40),
                    -1
                )

                cv2.putText(
                    frame,
                    self.status_text,
                    (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    self.status_color,
                    2
                )


            current = time.time()

            fps = 1 / (current - fps_time)

            fps_time = current

            cv2.putText(
                frame,
                f'FPS : {int(fps)}',
                (10, 460),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "AI Face Recognition Attendance System",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

        self.running = False

        recognition_thread.join(timeout=1)

        cam.release()

        cv2.destroyAllWindows()




if __name__ == "__main__":

    from attendance import create_attendance_table

    create_attendance_table()

    recognizer = FaceRecognizer()

    recognizer.load_students()

    recognizer.start()
    