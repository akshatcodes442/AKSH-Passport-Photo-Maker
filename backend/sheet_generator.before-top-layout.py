from PIL import Image


SHEET_WIDTH_PX = 2400
SHEET_HEIGHT_PX = 3600
DPI = 600


def create_print_sheet(
    passport_photo: Image.Image,
    photo_count: int = 3
) -> Image.Image:

    if photo_count not in (3, 6, 9):
        raise ValueError("Photo count must be 3, 6 or 9")

    sheet = Image.new(
        "RGB",
        (SHEET_WIDTH_PX, SHEET_HEIGHT_PX),
        "white"
    )

    photo = passport_photo.convert("RGB")

    if photo_count == 3:
        columns = 3
        rows = 1
    elif photo_count == 6:
        columns = 3
        rows = 2
    else:
        columns = 3
        rows = 3

    gap_x = 20
    gap_y = 20

    total_width = columns * photo.width + (columns - 1) * gap_x
    total_height = rows * photo.height + (rows - 1) * gap_y

    start_x = (SHEET_WIDTH_PX - total_width) // 2
    start_y = (SHEET_HEIGHT_PX - total_height) // 2

    for i in range(photo_count):
        row = i // columns
        column = i % columns

        x = start_x + column * (photo.width + gap_x)
        y = start_y + row * (photo.height + gap_y)

        sheet.paste(photo, (x, y))

    return sheet


def save_sheet(image: Image.Image, path: str):
    image.save(
        path,
        "JPEG",
        quality=98,
        dpi=(DPI, DPI)
    )
