from app.infrastructure.external.storage.s3_client import (
    get_s3_client,
    get_bucket_name
)


def test_storage_connection():

    s3 = get_s3_client()
    bucket = get_bucket_name()

    try:
        response = s3.head_bucket(Bucket=bucket)

        print("Conexão com Railway Storage estabelecida!")
        print("Bucket:", bucket)
        print("Status:", response["ResponseMetadata"]["HTTPStatusCode"])

    except Exception as error:
        print("Erro ao conectar ao Railway Storage:")
        print(error)


if __name__ == "__main__":
    test_storage_connection()