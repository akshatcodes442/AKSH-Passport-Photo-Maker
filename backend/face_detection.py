import os
from pathlib import Path

os.environ.setdefault("OPENCV_FORCE_DNN_ENGINE", "4")

import cv2
import numpy as np
from PIL import Image


MODEL_PATH = (
    Path(__file__).resolve().parent
    / "models"
    / "face_detection_yunet_2026may.onnx"
)


def _create_detector(image_width: int, image_height: int):
    if not MODEL_PATH.exists():
        return None

    detector = cv2.FaceDetectorYN.create(
        str(MODEL_PATH),
        "",
        (image_width, image_height),
        0.6,
        0.3,
        5000,
    )

    return detector


def detect_faces(image: Image.Image):
    rgb = image.convert("RGB")
    frame = np.asarray(rgb)

    height, width = frame.shape[:2]

    detector = _create_detector(width, height)

    if detector is None:
        return []

    detector.setInputSize((width, height))

    _, detections = detector.detect(frame)

    if detections is None:
        return []

    results = []

    for detection in detections:
        x, y, w, h = detection[:4]
        score = float(detection[14])

        results.append(
            {
                "x": int(x),
                "y": int(y),
                "width": int(w),
                "height": int(h),
                "score": round(score, 4),
                "landmarks": {
                    "right_eye": [
                        float(detection[4]),
                        float(detection[5]),
                    ],
                    "left_eye": [
                        float(detection[6]),
                        float(detection[7]),
                    ],
                    "nose": [
                        float(detection[8]),
                        float(detection[9]),
                    ],
                    "right_mouth": [
                        float(detection[10]),
                        float(detection[11]),
                    ],
                    "left_mouth": [
                        float(detection[12]),
                        float(detection[13]),
                    ],
                },
            }
        )

    results.sort(
        key=lambda face: face["score"],
        reverse=True,
    )

    return results


def detect_primary_face(image: Image.Image):
    faces = detect_faces(image)

    if not faces:
        return None

    return faces[0]


def face_detection_status():
    return {
        "opencv": cv2.__version__,
        "yunet_available": hasattr(cv2, "FaceDetectorYN"),
        "dnn_available": hasattr(cv2, "dnn"),
        "model_exists": MODEL_PATH.exists(),
        "model_path": str(MODEL_PATH),
    }
