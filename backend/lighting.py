import cv2
import numpy as np
from PIL import Image, ImageEnhance


def enhance_lighting(image: Image.Image) -> Image.Image:
    img = image.convert("RGB")

    arr = np.asarray(img).astype(np.float32) / 255.0

    mean_luma = (
        0.2126 * arr[:, :, 0]
        + 0.7152 * arr[:, :, 1]
        + 0.0722 * arr[:, :, 2]
    )

    current = float(np.mean(mean_luma))

    target = 0.52

    if current < 0.35:
        exposure = 1.10
    elif current < 0.43:
        exposure = 1.06
    elif current > 0.72:
        exposure = 0.94
    elif current > 0.62:
        exposure = 0.97
    else:
        exposure = 1.0

    arr = np.clip(arr * exposure, 0.0, 1.0)

    rgb8 = (arr * 255.0).astype(np.uint8)

    lab = cv2.cvtColor(rgb8, cv2.COLOR_RGB2LAB)
    l, a, b = cv2.split(lab)

    mean_l = float(np.mean(l))

    if mean_l < 105:
        adjustment = 5
    elif mean_l < 125:
        adjustment = 3
    elif mean_l > 175:
        adjustment = -3
    elif mean_l > 190:
        adjustment = -5
    else:
        adjustment = 0

    if adjustment != 0:
        l = np.clip(
            l.astype(np.int16) + adjustment,
            0,
            255
        ).astype(np.uint8)

    corrected = cv2.cvtColor(
        cv2.merge((l, a, b)),
        cv2.COLOR_LAB2RGB
    )

    result = Image.fromarray(corrected)

    result = ImageEnhance.Contrast(result).enhance(1.02)
    result = ImageEnhance.Color(result).enhance(1.01)

    return result


def correct_exposure(image: Image.Image) -> Image.Image:
    return enhance_lighting(image)
