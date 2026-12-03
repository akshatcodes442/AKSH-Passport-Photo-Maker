
import os
from io import BytesIO

import requests
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

POOF_API_URL = "https://api.poof.bg/v1/remove"


def remove_background(
    image: Image.Image,
    background: str = "white"
) -> Image.Image:

    # Read API key from Render Environment Variables
    api_key = (
        os.getenv("PROOF_API_KEY")
        or os.getenv("REMOVE_BG_API_KEY")
    )

    if not api_key:
        raise RuntimeError(
            "PROOF_API_KEY is not configured in Render Environment Variables."
        )

    background = background.lower().strip()

    if background == "blue":
        background_color = "#1e6edc"
    else:
        background_color = "#ffffff"

    image_buffer = BytesIO()

    image.convert("RGB").save(
        image_buffer,
        format="JPEG",
        quality=95
    )

    image_buffer.seek(0)

    try:
        response = requests.post(
            POOF_API_URL,
            headers={
                "x-api-key": api_key
            },
            files={
                "file": (
                    "input.jpg",
                    image_buffer,
                    "image/jpeg"
                )
            },
            data={
                "format": "png",
                "channels": "rgb",
                "bg_color": background_color,
                "size": "full"
            },
            timeout=90
        )

        if not response.ok:
            raise RuntimeError(
                f"Poof API error {response.status_code}: "
                f"{response.text[:1000]}"
            )

        result = Image.open(
            BytesIO(response.content)
        )

        result.load()

        return result.convert("RGB")

    except requests.RequestException as exc:
        raise RuntimeError(
            f"Poof API connection failed: {exc}"
        ) from exc
