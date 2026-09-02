from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path
from PIL import Image
import uuid

from backend.processor import (
    create_passport_photo,
    save_passport_photo,
)

from backend.sheet_generator import (
    create_print_sheet,
    save_sheet,
)


BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


app = FastAPI(
    title="AKSH Passport Photo Maker API",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "app": "AKSH Passport Photo Maker",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "passport-photo-maker",
    }


@app.post("/create-photo")
async def create_photo(
    file: UploadFile = File(...),
    background: str = Form("white"),
    photo_count: int = Form(3),
):
    if background not in ("white", "blue"):
        raise HTTPException(
            status_code=400,
            detail="Background must be white or blue.",
        )

    if photo_count not in (3, 6, 9):
        raise HTTPException(
            status_code=400,
            detail="Photo count must be 3, 6 or 9.",
        )

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a valid image.",
        )

    try:
        extension = Path(file.filename or "").suffix.lower() or ".jpg"

        job_id = uuid.uuid4().hex

        input_path = UPLOAD_DIR / f"{job_id}{extension}"
        passport_path = OUTPUT_DIR / f"{job_id}_passport.jpg"
        sheet_path = OUTPUT_DIR / f"{job_id}_4x6.jpg"

        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is empty.",
            )

        input_path.write_bytes(contents)

        with Image.open(input_path) as image:
            image.load()

            passport_photo = create_passport_photo(
                image,
                background=background,
            )

        print_sheet = create_print_sheet(
            passport_photo,
            photo_count=photo_count,
        )

        save_passport_photo(
            passport_photo,
            str(passport_path),
        )

        save_sheet(
            print_sheet,
            str(sheet_path),
        )

        return {
            "success": True,
            "job_id": job_id,
            "background": background,
            "photo_count": photo_count,
            "photo": {
                "width_px": 780,
                "height_px": 1020,
                "width_in": 1.3,
                "height_in": 1.7,
                "dpi": 600,
                "border_px": 3,
            },
            "sheet": {
                "width_px": 2400,
                "height_px": 3600,
                "width_in": 4,
                "height_in": 6,
                "dpi": 600,
            },
            "passport_url": f"/download/{passport_path.name}",
            "sheet_url": f"/download/{sheet_path.name}",
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Photo processing failed: {exc}",
        )


@app.get("/download/{filename}")
def download_file(filename: str):
    safe_name = Path(filename).name

    file_path = OUTPUT_DIR / safe_name

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="File not found.",
        )

    return FileResponse(
        path=file_path,
        media_type="image/jpeg",
        filename=safe_name,
    )
