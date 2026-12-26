from fastapi import APIRouter, UploadFile, File

from app.modules.imagens.service import (save_image, get_image_path)


#GET /api/v1/uploads/imagens/380847209fe948c382ba0626da42b184.jpeg HTTP/1.1" 404 Not Found

router = APIRouter(prefix="/imagens", tags=["Imagens"])



############<para upload do arquivo para um servidor de arquivos>########

import uuid
import logging

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.infrastructure.external.storage.upload import upload_fileobj

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp"
}




# para upload de imagens
@router.post("/upload")
def upload_image(file: UploadFile = File(...)):

    try:
        # 1. Validar formato
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=415,
                detail="Formato de imagem não permitido."
            )

        # 2. Validar tamanho
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Arquivo excede o limite de 10 MB."
            )

        # 3. Gerar identificador único
        extension = {
            "image/jpeg": "jpg",
            "image/png": "png",
            "image/webp": "webp"
        }[file.content_type]

        object_key = (
            f"inspecoes/imagens/{uuid.uuid4().hex}.{extension}"
        )

        # 4. Enviar para Railway Storage
        resultado = upload_fileobj(
            file_obj=file.file,
            object_key=object_key, #caminho onde será salvo a imagem ou qualquer outro arquivo
            content_type=file.content_type
        )

        # 5. Retornar referência do arquivo
        return {
            "message": "Imagem salva com sucesso!",
            "filename": file.filename,
            "image_url": f"{file.filename}", # para imagem
            "object_key": resultado["object_key"],
            "content_type": resultado["content_type"],
            "size": file_size
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Falha ao realizar upload da imagem")

        raise HTTPException(
            status_code=500,
            detail="Não foi possível armazenar a imagem."
        )

    finally:
        file.file.close()



############</para upload do arquivo para um servidor de arquivos>########






'''@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):

    filename = save_image(file)



    return {
        "message": "Imagem salva com sucesso!",
        "filename": filename,
        "image_url": f"{filename}"
    }
'''


#######################<Para retornar o arquivo salvo no bucket>##########

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from botocore.exceptions import ClientError, BotoCoreError

from app.infrastructure.external.storage.download import download_file


logger = logging.getLogger(__name__)




'''
Para aceitar a chave completa e manter a URL que o front está chamando, 
a rota deve ficar assim, no router que tenha o prefixo /imagens
'''
#buisca a foto fr perfil
@router.get("/{image_url:path}")
def get_image(image_url: str):
    try:
        logger.info("Buscando imagem no storage: %s", image_url)
        arquivo = download_file(image_url)

        return StreamingResponse(
            arquivo["Body"].iter_chunks(chunk_size=1024 * 1024),
            media_type=arquivo.get(
                "ContentType",
                "application/octet-stream"
            ),
            headers={
                "Content-Disposition": "inline"
            }
        )

    except ClientError as error:

        status = error.response.get(
            "ResponseMetadata", {}
        ).get("HTTPStatusCode")

        if status == 404:
            raise HTTPException(
                status_code=404,
                detail="Arquivo não encontrado."
            )

        logger.exception("Erro ao recuperar imagem")

        raise HTTPException(
            status_code=502,
            detail="Erro ao acessar armazenamento."
        )

    except BotoCoreError:

        logger.exception("Falha na comunicação com Storage")

        raise HTTPException(
            status_code=502,
            detail="Erro ao acessar armazenamento."
        )



#######################</Para retornar o arquivo salvo no bucket>##########



'''from fastapi.responses import FileResponse

@router.get("/{filename}")
async def get_image(filename: str):


    file_path = get_image_path(filename)


    return FileResponse(file_path)
'''
