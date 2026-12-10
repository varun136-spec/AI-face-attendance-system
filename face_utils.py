import cv2
import mediapipe as mp

# -------------------------------
# MediaPipe Initialization
# -------------------------------
mp_face_detection = mp.solutions.face_detection

face_detector = mp_face_detection.FaceDetection(
    model_selection=1,
    min_detection_confidence=0.6
)


def detect_face(frame, margin=25):
    """
    Detects the largest face in the frame.

    Returns:
        face (320x320 BGR image) or None
    """

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = face_detector.process(rgb)

    if not results.detections:
        return None

    # Take the largest detected face
    detection = max(
        results.detections,
        key=lambda d: d.location_data.relative_bounding_box.width *
                      d.location_data.relative_bounding_box.height
    )

    bbox = detection.location_data.relative_bounding_box

    h, w, _ = frame.shape

    x = int(bbox.xmin * w)
    y = int(bbox.ymin * h)
    bw = int(bbox.width * w)
    bh = int(bbox.height * h)

    # Add margin
    x = max(0, x - margin)
    y = max(0, y - margin)

    bw = min(w - x, bw + 2 * margin)
    bh = min(h - y, bh + 2 * margin)

    face = frame[y:y + bh, x:x + bw]

    if face.size == 0:
        return None

    face = cv2.resize(face, (320, 320))

    return face


def detect_face_with_box(frame, margin=25):
    """
    Returns:
        face,
        (x, y, bw, bh)
    """

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = face_detector.process(rgb)

    if not results.detections:
        return None, None

    detection = max(
        results.detections,
        key=lambda d: d.location_data.relative_bounding_box.width *
                      d.location_data.relative_bounding_box.height
    )

    bbox = detection.location_data.relative_bounding_box

    h, w, _ = frame.shape

    x = int(bbox.xmin * w)
    y = int(bbox.ymin * h)
    bw = int(bbox.width * w)
    bh = int(bbox.height * h)

    x = max(0, x - margin)
    y = max(0, y - margin)

    bw = min(w - x, bw + 2 * margin)
    bh = min(h - y, bh + 2 * margin)

    face = frame[y:y + bh, x:x + bw]

    if face.size == 0:
        return None, None

    face = cv2.resize(face, (320, 320))

    return face, (x, y, bw, bh)