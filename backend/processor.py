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

    width, height = image.size
    target_ratio = PHOTO_WIDTH_PX / PHOTO_HEIGHT_PX

    # No face detected: use a normal center crop.
    if face is None:
        source_ratio = width / height

        if abs(source_ratio - target_ratio) < 0.01:
            return image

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

    face_x = max(0, int(face["x"]))
    face_y = max(0, int(face["y"]))
    face_w = max(1, int(face["width"]))
    face_h = max(1, int(face["height"]))

    face_cx = face_x + face_w / 2
    face_cy = face_y + face_h / 2

    # IMPORTANT:
    # Do not create a tight face-based crop.
    # Preserve a large portion of the original portrait so
    # shoulders and upper torso remain visible.

    crop_height = height

    # Calculate the passport-ratio crop width while keeping
    # the complete available vertical frame.
    crop_width = int(crop_height * target_ratio)

    if crop_width <= width:
        # Keep the complete vertical image and crop only the sides.
        crop_top = 0

        # Horizontally center on the detected face.
        crop_left = int(face_cx - crop_width / 2)
        crop_left = max(
            0,
            min(crop_left, width - crop_width)
        )

        return image.crop(
            (
                crop_left,
                crop_top,
                crop_left + crop_width,
                crop_top + crop_height,
            )
        )

    # If the source is already narrower than passport ratio,
    # use the maximum possible width and crop vertically.
    crop_width = width
    crop_height = int(crop_width / target_ratio)

    # Put the face in the upper-middle portion while retaining
    # as much shoulder/torso area as possible.
    desired_face_center = crop_height * 0.36

    crop_top = int(face_cy - desired_face_center)

    crop_top = max(
        0,
        min(crop_top, height - crop_height)
    )

    crop_left = 0

    return image.crop(
        (
            crop_left,
            crop_top,
            crop_left + crop_width,
            crop_top + crop_height,
        )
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

    # Remove background before final face detection.
    # This keeps the face coordinates aligned with the
    # actual processed image used for framing.
    image = remove_background(image, background)

    # Detect the face again after background processing.
    face = detect_primary_face(image)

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
