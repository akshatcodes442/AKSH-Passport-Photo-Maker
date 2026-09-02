import os
from io import BytesIO

import requests
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

REMOVE_BG_API_URL = "https://api.remove.bg/v1.0/removebg"


def remove_background(
    image: Image.Image,
    background: str = "white"
) -> Image.Image:
    api_key = os.getenv("REMOVE_BG_API_KEY")

    if not api_key:
        raise RuntimeError(
            "REMOVE_BG_API_KEY is not configured in .env"
        )

    background = background.lower().strip()

    if background == "blue":
        background_color = "1e6edc"
    else:
        background_color = "ffffff"

    image_buffer = BytesIO()

    image.convert("RGB").save(
        image_buffer,
        format="JPEG",
        quality=95
    )

    image_buffer.seek(0)

    response = requests.post(
        REMOVE_BG_API_URL,
        headers={
            "X-Api-Key": api_key
        },
        files={
            "image_file": (
                "input.jpg",
                image_buffer,
                "image/jpeg"
            )
        },
        data={
            "size": "auto",
            "format": "png",
            "bg_color": background_color
        },
        timeout=60
    )

    if not response.ok:
        raise RuntimeError(
            f"remove.bg API error {response.status_code}: "
            f"{response.text}"
        )

    return Image.open(
        BytesIO(response.content)
    ).convert("RGB")
