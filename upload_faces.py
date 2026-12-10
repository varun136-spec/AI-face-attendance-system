import os
import cv2
import numpy as np

from face_utils import detect_face


def save_uploaded_faces(student_id, files):
    """
    Saves uploaded face images after validating and cropping them.

    Returns:
        {
            "saved": int,
            "rejected": int
        }
    """

    student_folder = os.path.join("dataset", student_id)
    os.makedirs(student_folder, exist_ok=True)

    existing = [
        f for f in os.listdir(student_folder)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    next_number = len(existing) + 1

    saved = 0
    rejected = 0

    for file in files:

        if file.filename == "":
            continue

        # Read uploaded image
        data = np.frombuffer(file.read(), np.uint8)

        image = cv2.imdecode(data, cv2.IMREAD_COLOR)

        if image is None:
            rejected += 1
            continue

        # Detect and crop face
        face = detect_face(image)

        if face is None:
            rejected += 1
            continue

        filename = f"{next_number}.jpg"

        cv2.imwrite(
            os.path.join(student_folder, filename),
            face
        )

        next_number += 1
        saved += 1

    return {

        "saved": saved,
        "rejected": rejected

    }