from pathlib import Path

CELL_IMG_DIR = Path(__file__).resolve().parents[2] / "img"
_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".PNG")
TELEGRAM_CAPTION_LIMIT = 1024


def cell_image_path(cell_id: int | None) -> Path | None:
    if not cell_id or cell_id <= 0:
        return None
    names = (str(cell_id), f"{cell_id:02d}")
    for name in names:
        for ext in _EXTENSIONS:
            path = CELL_IMG_DIR / f"{name}{ext}"
            if path.is_file():
                return path
    return None


def caption_fits(text: str) -> bool:
    return len(text) <= TELEGRAM_CAPTION_LIMIT
