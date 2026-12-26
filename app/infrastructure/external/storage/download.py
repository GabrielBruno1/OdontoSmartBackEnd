
import logging

from botocore.exceptions import ClientError, BotoCoreError

from app.infrastructure.external.storage.s3_client import (
    get_s3_client,
    get_bucket_name
)

logger = logging.getLogger(__name__)


def download_file(object_key: str):

    s3 = get_s3_client()
    bucket = get_bucket_name()

    try:
        response = s3.get_object(
            Bucket=bucket,
            Key=object_key
        )

        return response

    except ClientError:
        logger.exception(
            "Erro ao recuperar arquivo: %s",
            object_key
        )
        raise

    except BotoCoreError:
        logger.exception(
            "Erro de comunicação com Storage"
        )
        raise
