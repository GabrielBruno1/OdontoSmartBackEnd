
import boto3

from functools import lru_cache
from botocore.config import Config

from app.core.config import settings


@lru_cache(maxsize=1)
def get_s3_client():

    """
    Cria e reutiliza uma conexão com o Railway Object Storage.

    O cliente utiliza o protocolo S3 para comunicação
    com o serviço de armazenamento.
    """

    return boto3.client(
        service_name="s3",

        endpoint_url=settings.AWS_ENDPOINT_URL,

        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,

        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,

        region_name=settings.AWS_DEFAULT_REGION,

        config=Config(
            signature_version="s3v4",
            retries={
                "max_attempts": 3,
                "mode": "standard"
            }
        )
    )


def get_bucket_name() -> str:
    """
    Retorna o nome do Bucket configurado.
    """
    return settings.AWS_S3_BUCKET_NAME
