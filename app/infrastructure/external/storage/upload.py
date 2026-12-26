
import logging

from typing import BinaryIO, Optional

from botocore.exceptions import ClientError, BotoCoreError

from app.infrastructure.external.storage.s3_client import (
    get_s3_client,
    get_bucket_name
)

logger = logging.getLogger(__name__)


def upload_fileobj(
    file_obj: BinaryIO,
    object_key: str,
    content_type: Optional[str] = None
) -> dict:
    """
    Envia um arquivo recebido em memória/stream
    diretamente para o Railway Object Storage.
    """

    if not object_key or not object_key.strip():
        raise ValueError("A chave do arquivo não pode ser vazia.")

    s3 = get_s3_client()
    bucket = get_bucket_name()

    try:
        file_obj.seek(0)

        s3.upload_fileobj(
            Fileobj=file_obj,
            Bucket=bucket,
            Key=object_key,
            ExtraArgs={
                "ContentType": content_type or
                "application/octet-stream"
            }
        )

        logger.info("Upload concluído: %s", object_key)

        return {
            "bucket": bucket,
            "object_key": object_key,
            "content_type": content_type
        }

    except (ClientError, BotoCoreError):
        logger.exception("Erro no upload: %s", object_key)
        raise
