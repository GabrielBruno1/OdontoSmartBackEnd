from fastapi import APIRouter, Depends
from app.core.security import get_current_user

from typing import Any

from app.core.security import get_current_user


router = APIRouter(prefix="/users", tags=["Users"])





from app.modules.users.repositories import adicionarProfile, atualizarDadosProfile
@router.get("/me")
def me(current_user = Depends(get_current_user)):
    return {
        "email": current_user["user"],
    }


@router.get("/")
async def list_users():
    pass






@router.post("/dadosProfile")
def dadosProfile(dados: Any):
    return adicionarProfile(dados)

'''return new_profile.id'''




from app.modules.imagens.service import (save_image, get_image_path)
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException

import json

from typing import Optional



############


import uuid
import logging


from app.infrastructure.external.storage.upload import upload_fileobj


logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp"
}



@router.put("/dadosProfile")
async def dadosProfile(
    dados: str = Form(...),
    file: Optional[UploadFile] = File(None),
    current_user=Depends(get_current_user)
):

    '''
    
Content-Type: multipart/form-data

Campo 1: dados (JSON)

{
    "nome": "Ana Silva",
    "matricula": "12345",
    "orgao": "Secretaria Municipal de Saúde",
    "cargo": "Fiscal Sanitária",
    "fotoPerfil": "/uploads/imagens/abc123.jpg"
}


Campo 2: file (UploadFile) - OPCIONAL

{
    "filename": "nova_foto.jpg",
    "content_type": "image/jpeg",
    "file": "<conteúdo binário da imagem>"
}

    
    '''
    # Converte o JSON recebido em dicionário Python
    try:
        dados = json.loads(dados)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Dados do perfil inválidos"
        )












    try:

        if file:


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
                f"dadosProfile/fotos_de_perfil/{uuid.uuid4().hex}.{extension}"
            )



            # 4. Enviar para Railway Storage
            resultado = upload_fileobj(
                file_obj=file.file,
                object_key=object_key, #caminho onde será salvo a imagem ou qualquer outro arquivo
                content_type=file.content_type
            )




            image_url = resultado["object_key"]

        else:

            image_url = dados.get("fotoPerfil")






        dados["fotoPerfil"] = image_url

        #atuakizando o banco dre dados
        atualizarDadosProfile(
            dados,
            image_url,
            current_user
        )

        # 5. Retornar referência do arquivo
        return {
                "message": "Imagem salva com sucesso!",
                "filename": file.filename,
                "image_url": image_url, # para imagem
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











####################







'''
from app.modules.imagens.service import (save_image, get_image_path)
from fastapi import APIRouter, UploadFile, File








@router.post("/fotoPerfil/upload")
async def upload_image(file: UploadFile = File(...)):

    filename = save_image(file)

    return {
        "message": "Imagem salva com sucesso!",
        "filename": filename,
        "image_url": f"{filename}"
    }
'''

from app.modules.imagens.service import (save_image, get_image_path)
from fastapi import APIRouter, UploadFile, File


@router.post("/fotoPerfil/upload")
async def upload_image(file: UploadFile = File(...)):
    '''
    
    '''

    filename = save_image(file)

    return {
        "message": "Imagem salva com sucesso!",
        "filename": filename,
        "image_url": f"{filename}"
    }




