from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from .face_detection import detect_primary_face
from .lighting import enhance_lighting
from .background import get_background_color
from .removebg import remove_background


PHOTO_WIDTH_PX = 780
PHOTO_HEIGHT_PX = 1020
DPI = 600
BORDER_PX = 3


def face_aware_crop(image: Image.Image, face=None) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGB")

    if face is None:
        face = detect_primary_face(image)

    width, height = image.size
    target_ratio = PHOTO_WIDTH_PX / PHOTO_HEIGHT_PX

    if face:
        fx = float(face["x"])
        fy = float(face["y"])
        fw = float(face["width"])
        fh = float(face["height"])

        face_left = fx
        face_right = fx + fw
        face_top = fy
        face_bottom = fy + fh

        face_center_x = (face_left + face_right) / 2.0
        face_center_y = (face_top + face_bottom) / 2.0

        # Use a generous portrait crop so the face is never tightly framed.
        crop_height = int(height * 0.72)
        crop_height = min(crop_height, height)

        crop_width = int(crop_height * target_ratio)

        if crop_width > width:
            crop_width = width
            crop_height = int(crop_width / target_ratio)

        # Keep a safety margin around the detected face.
        horizontal_margin = max(fw * 0.20, crop_width * 0.03)
        vertical_margin = max(fh * 0.20, crop_height * 0.03)

        # Start with the desired passport composition.
        target_face_center_x = crop_width * 0.50
        target_face_center_y = crop_height * 0.38

        crop_x = int(face_center_x - target_face_center_x)
        crop_y = int(face_center_y - target_face_center_y)

        # Correct horizontal position so the complete face plus margin
        # remains inside the crop.
        min_crop_x = int(face_right + horizontal_margin - crop_width)
        max_crop_x = int(face_left - horizontal_margin)

        if min_crop_x <= max_crop_x:
            crop_x = max(min_crop_x, min(crop_x, max_crop_x))

        # Correct vertical position so the complete face plus margin
        # remains inside the crop.
        min_crop_y = int(face_bottom + vertical_margin - crop_height)
        max_crop_y = int(face_top - vertical_margin)

        if min_crop_y <= max_crop_y:
            crop_y = max(min_crop_y, min(crop_y, max_crop_y))

        # Final source-image boundaries.
        crop_x = max(0, min(crop_x, width - crop_width))
        crop_y = max(0, min(crop_y, height - crop_height))

        return image.crop(
            (
                crop_x,
                crop_y,
                crop_x + crop_width,
                crop_y + crop_height,
            )
        )

    # Safe center crop when no face is detected.
    source_ratio = width / height

    if source_ratio > target_ratio:
        new_width = int(height * target_ratio)
        left = (width - new_width) // 2
        return image.crop(
            (left, 0, left + new_width, height)
        )

    new_height = int(width / target_ratio)
    top = (height - new_height) // 2

    return image.crop(
        (0, top, width, top + new_height)
    )


def create_passport_photo(
    image: Image.Image,
    background: str = "white"
) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGB")

    max_dimension = 2000

    if max(image.size) > max_dimension:
        scale = max_dimension / max(image.size)
        new_size = (
            max(1, int(image.width * scale)),
            max(1, int(image.height * scale))
        )
        image = image.resize(
            new_size,
            Image.Resampling.LANCZOS
        )

    image = enhance_lighting(image)

    face = detect_primary_face(image)

    image = remove_background(image, background)

    image = face_aware_crop(image, face=face)

    inner_width = PHOTO_WIDTH_PX - BORDER_PX * 2
    inner_height = PHOTO_HEIGHT_PX - BORDER_PX * 2

    image = image.resize(
        (inner_width, inner_height),
        Image.Resampling.LANCZOS
    )

    bg = Image.new(
        "RGB",
        (PHOTO_WIDTH_PX, PHOTO_HEIGHT_PX),
        get_background_color(background)
    )

    bg.paste(image, (BORDER_PX, BORDER_PX))

    draw = ImageDraw.Draw(bg)

    for offset in range(BORDER_PX):
        draw.rectangle(
            [
                offset,
                offset,
                PHOTO_WIDTH_PX - 1 - offset,
                PHOTO_HEIGHT_PX - 1 - offset,
            ],
            outline=(0, 0, 0)
        )

    return bg

def save_passport_photo(
    image: Image.Image,
    output_path
):
    Path(output_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    image.save(
        output_path,
        "JPEG",
        quality=98,
        dpi=(DPI, DPI)
    )
