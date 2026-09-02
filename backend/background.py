import cv2
import numpy as np
from PIL import Image

from .face_detection import detect_primary_face


WHITE = (255, 255, 255)
BLUE = (30, 110, 220)


def get_background_color(background: str):
    if background.lower() == "blue":
        return BLUE
    return WHITE


def _create_subject_mask(image: Image.Image, face=None):
    rgb = np.asarray(image.convert("RGB"))
    height, width = rgb.shape[:2]

    face = detect_primary_face(image)

    if not face:
        return None

    fx = face["x"]
    fy = face["y"]
    fw = face["width"]
    fh = face["height"]

    center_x = fx + fw // 2

    body_left = max(0, int(center_x - fw * 1.9))
    body_right = min(width, int(center_x + fw * 1.9))

    body_top = max(0, int(fy - fh * 0.45))
    body_bottom = min(height, int(fy + fh * 5.0))

    mask = np.full(
        (height, width),
        cv2.GC_BGD,
        dtype=np.uint8
    )

    mask[
        body_top:body_bottom,
        body_left:body_right
    ] = cv2.GC_PR_BGD

    face_left = max(0, fx - int(fw * 0.15))
    face_right = min(width, fx + fw + int(fw * 0.15))
    face_top = max(0, fy - int(fh * 0.15))
    face_bottom = min(height, fy + fh + int(fh * 0.15))

    mask[
        face_top:face_bottom,
        face_left:face_right
    ] = cv2.GC_FGD

    # Strong foreground guide around central head/shoulder region.
    ellipse_center = (
        center_x,
        min(height - 1, fy + int(fh * 2.2))
    )

    axes = (
        max(1, int(fw * 1.55)),
        max(1, int(fh * 2.9))
    )

    cv2.ellipse(
        mask,
        ellipse_center,
        axes,
        0,
        0,
        360,
        cv2.GC_PR_FGD,
        -1
    )

    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)

    try:
        cv2.grabCut(
            bgr,
            mask,
            None,
            bgd_model,
            fgd_model,
            5,
            cv2.GC_INIT_WITH_MASK
        )
    except cv2.error:
        return None

    foreground = np.where(
        (mask == cv2.GC_FGD) |
        (mask == cv2.GC_PR_FGD),
        255,
        0
    ).astype(np.uint8)

    # Smooth edges for natural hair/shoulder transitions.
    foreground = cv2.GaussianBlur(
        foreground,
        (0, 0),
        1.4
    )

    return foreground


def replace_background(
    image: Image.Image,
    background: str = "white"
) -> Image.Image:

    image = image.convert("RGB")

    mask = _create_subject_mask(image)

    if mask is None:
        return image

    rgb = np.asarray(image).astype(np.float32)

    bg_color = np.array(
        get_background_color(background),
        dtype=np.float32
    )

    bg = np.empty_like(rgb)
    bg[:, :] = bg_color

    alpha = mask.astype(np.float32) / 255.0
    alpha = alpha[:, :, None]

    result = (
        rgb * alpha +
        bg * (1.0 - alpha)
    )

    return Image.fromarray(
        np.clip(result, 0, 255).astype(np.uint8)
    )


def clean_background(
    image: Image.Image,
    background: str = "white"
) -> Image.Image:

    return replace_background(
        image,
        background
    )
