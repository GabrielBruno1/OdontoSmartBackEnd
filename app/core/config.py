from pydantic_settings import BaseSettings
from pydantic import ConfigDict


from pydantic_settings import BaseSettings

'''
    AWS_ENDPOINT_URL: str
    AWS_S3_BUCKET_NAME: str
    AWS_DEFAULT_REGION: str
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str

    RESEND_API_KEY: str = ""
    RESEND_FROM_EMAIL: str = ""
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
'''

class Settings(BaseSettings):
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # Tempo de expiração do token de acesso em minutos
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    SECRET_KEY: str = "u9ewhf8ureufhrwuigu"  # Chave secreta para assinar o token JWT
    ALGORITHM: str = "HS256"  # Algoritmo de assinatura do token JWT

    RESEND_API_KEY: str = ""
    RESEND_FROM_EMAIL: str = ""
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    #Bucket para servidor de arquivos
    # Railway Object Storage




    model_config = ConfigDict(
        env_file=".env",
        extra="ignore",  # 🔥 ISSO RESOLVE 90% DOS ERROS
    )


settings = Settings()




from pydantic_settings import BaseSettings, SettingsConfigDict


