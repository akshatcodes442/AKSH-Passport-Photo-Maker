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
        fx = face["x"]
        fy = face["y"]
        fw = face["width"]
        fh = face["height"]

        face_center_x = fx + fw / 2

        # Target face height: approximately 30% of final photo.
        desired_face_ratio = 0.30

        crop_height = int(fh / desired_face_ratio)
        crop_height = max(crop_height, int(height * 0.62))
        crop_height = min(crop_height, height)

        crop_width = int(crop_height * target_ratio)

        if crop_width > width:
            crop_width = width
            crop_height = int(crop_width / target_ratio)

        # Position face around upper-middle area.
        desired_face_top = int(crop_height * 0.18)

        crop_x = int(face_center_x - crop_width / 2)
        crop_y = int(fy - desired_face_top)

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

    # Safe fallback when no face is detected.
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

    # Natural lighting correction.
    image = enhance_lighting(image)

    # Detect the face before background removal.
    # remove.bg preserves the original image dimensions,
    # so these coordinates remain suitable for framing.
    face = detect_primary_face(image)

    # AI-powered background removal.
    image = remove_background(image, background)

    # Face-aware professional framing.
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

    # 3px black passport-photo border.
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
