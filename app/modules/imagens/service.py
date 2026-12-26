from pathlib import Path
from uuid import uuid4
import shutil

from fastapi import UploadFile, HTTPException

UPLOAD_DIR = Path("storage/imagens")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def save_image(file: UploadFile) -> str:

    '''
    {
    "filename": "nova_foto.jpg",
    "content_type": "image/jpeg",
    "file": "<conteúdo binário da imagem>"
}
    '''
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Formato de imagem não permitido"
        )

    filename = f"{uuid4().hex}{extension}"

    file_path = UPLOAD_DIR / filename

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return filename




def get_image_path(filename: str) -> Path:


    # Evita caminhos maliciosos
    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Nome de arquivo inválido"
        )


    file_path = UPLOAD_DIR / filename


    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Imagem não encontrada"
        )


    return file_path
