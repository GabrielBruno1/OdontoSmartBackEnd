
from datetime import timedelta, datetime, timezone
import logging


from app.modules.auth.schemas import (
    LoginRequest,
    RegisterData,
    RegisterResponse,
    TokenResponse,
    payload,
)
from app.modules.users.schemas import LoginData


from app.modules.users.repositories import (consultar_usuario, consultar_email_verification,
                                          atualizar_verificacao_email_do_usuario, atualizar_used_at_do_verification,
                                          atualizar_token_verificacao_email, user_get_by_id, atualizar_atualizar_senha_do_usuario,
                                          atualizar_email_do_usuario,
                                          consultar_codigo_verificacao,
                                          validar_codigo_verificacao)
from app.modules.users.services import create_user




from app.core.security import decode_refresh_token, generate_access_token, generate_refresh_token  # Funções fictícias para gerar tokens




from fastapi import HTTPException, Response
from uuid import UUID

from pydantic import EmailStr

from app.core.security import (
    verify_password,
    generate_access_token
)

logger = logging.getLogger(__name__)

class Payload:
    user_email: str
    user_name: str



def authenticate_user(data: LoginRequest) -> Payload:
    logger.info("Iniciando autenticacao de usuario.")
    user = consultar_usuario(data)
    if not user:
        logger.warning("Falha no login: nenhuma conta encontrada para o e-mail informado.")
        return None

    senha_valida = verify_password(
        data.password,
        user.hashed_password
    )
    if not senha_valida:
        logger.warning("Falha no login: senha nao corresponde ao hash armazenado.")
        return None

    logger.info("Senha validada com sucesso para a conta encontrada.")

    if not user.is_active or user.status != "active":
        return None

    payload = {
        "user_email": user.email,
        "user_name": user.name,
        "account_id": str(user.id),
        "clinic_id": str(user.clinic_id),
    }

    return payload







from app.infrastructure.external.email.client import email_client
from app.core.security import hash_password, hash_token, generate_secure_token



from app.modules.users.repositories import atualizar_token_verificacao_email, create_email_verification, user_get_by_id

import random

class AuthService:

    @staticmethod
    async def register(data: RegisterData) -> RegisterResponse:
        
        #<alterar se necessário>
        cadastro = data.dadosCadastro
        user = create_user(cadastro.profileData, cadastro.organizacao)
        #</alterar se necessário>


        '''token_hash = hash_token(generate_secure_token())


        codigo_de_verificacao = ''.join(str(random.randint(0, 9)) for _ in range(6))
       
        create_email_verification(
            user_id=user["id"],
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
            codigo_de_verificacao=codigo_de_verificacao,
        )

        email_client.enviar_email_codigo_de_verificacao(
            email_destino=user["email"],
            nome_cliente=user["name"],
            codigo_de_verificacao=codigo_de_verificacao,
        )'''


        #<Sem etapa de verificação>

        if user is None:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "invalid_verification_code",
                    "message": "Código de verificação inválido ou expirado."
                }
            )


        ##atualizo as colunas is_active e  email_verified da tabela accounts
        token_payload = {
            "user_email": user["email"],
            "user_name": user["name"],
            "account_id": user["account_id"],
            "clinic_id": user["clinic_id"],
        }
        access_token = generate_access_token(token_payload)
        refresh_token = generate_refresh_token(token_payload)


        #mensagens de Boas vindas vie Email

        email_client.enviar_email_boas_vindas(
            email_destino=user["email"],
            nome_cliente=user["name"],
            )

        profileData = {
            "nome_da_clinica": user["clinic_name"],
            "plano": user["plano"],
        }

        return {
            "status": "success",
            "message": "Código válido",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {"id": user["id"], "email": user["email"]},






            "profileData": profileData

        }


        #</Sem etapa de verificação>

        '''return {
            "status": "pending_verification",
            "message": "Código de verificação enviado para o email informado.",
            "user": {"id": user["id"], "email": user["email"]},
        }'''


    @staticmethod
    async def login(data: LoginRequest) -> TokenResponse:
            payload = authenticate_user(data)
            if not payload:
                logger.warning("Login recusado: credenciais invalidas.")
                raise HTTPException(
                    status_code=401,
                    detail={
                        "error": "invalid_credentials",
                        "message": "Usuário ou senha incorretos"
                    },
                    headers={"WWW-Authenticate": "Bearer"}
                )


            
            


            payload_access_token = {
                "user_email": payload["user_email"],
                "user_name": payload["user_name"],
                "account_id": payload["account_id"],
                "clinic_id": payload["clinic_id"],
                "type": "access",
            }
            access_token = generate_access_token(payload_access_token)


            payload_refresh_token = {
                "user_email": payload["user_email"],
                "user_name": payload["user_name"],
                "account_id": payload["account_id"],
                "clinic_id": payload["clinic_id"],
                "type": "refresh",
            }
            refresh_token = generate_refresh_token(payload_refresh_token)
            
            
            #<alterar se necessário>
            '''     

                        profile_data = consultarProfileData(email=data.email)
           
                    profile_data = {
                        "profileData": {
                                    {
                                    "nome": 'João Silva',
                                    "matricula": '123456',
                                    "orgao": 'Vigilância Sanitária',
                                    "cargo": '',
                                    "fotoPerfil": {
                                            'image_url': '',
                                            'file': {
                                                    'uri':'' ,
                                                    'name': '',
                                                    'type': '',

                                            },
                                    },
                                },
    
                        },

                        "organizacao": {
                            "cidade": accounts.organizacao.cidade,
                            "setor": accounts.organizacao.setor,
                        }
                    }
                                
            '''
        #</alterar se necessário>


            tokenData = {"access_token": access_token, 
                         "refresh_token": refresh_token, 
                         "token_type": "bearer", 
                         "user":payload,
                       }
            
            logger.info("Login concluido com sucesso; tokens gerados.")
            return tokenData




    @staticmethod
    def refresh_access_token(refresh_token: str) -> str:
        if not refresh_token:
            raise HTTPException(
                status_code=401,
                detail={
                    "error": "missing_refresh_token",
                    "message": "Refresh token ausente"
                }
            )

        decoded_payload = decode_refresh_token(refresh_token)

        novo_access = generate_access_token(
            {
                "user_email": decoded_payload["user_email"],
                "user_name": decoded_payload["user_name"],
                "account_id": decoded_payload["account_id"],
                "clinic_id": decoded_payload["clinic_id"],
                "type": "access",
            }
        )
            
        return novo_access

    @staticmethod
    def verify_email(token: str):
        # Aqui você implementaria a lógica para verificar o email usando o token fornecido
        # Por exemplo, buscar o token no banco de dados, verificar se é válido, etc.
        # Se o token for válido, você pode marcar o email como verificado no banco de dados
        # Caso contrário, você pode retornar uma mensagem de erro ou lançar uma exceção

        # 1. Gerar o hash do token recebido
        token_hash = hash_token(token)



        # 2. Procurar o token no banco de dados
        # Exemplo fictício:
        verification = consultar_email_verification(token_hash)  


        if verification is None or verification.expires_at < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "invalid_token",
                    "message": "Token de verificação inválido ou expirado"
                }
            )



        # 3. Verificar se já foi utilizado
        if verification.used_at is not None:
            raise HTTPException(
                status_code=400,
                detail="Este token já foi utilizado."
            )


        # 5. Buscar o usuário
        user = user_get_by_id(
            verification.user_id
        )


        if user is None:
            raise HTTPException(
                status_code=404,
                detail="Usuário não encontrado."
            )




        # 8. Persistir as alterações
        atualizar_verificacao_email_do_usuario(user_id=verification.user_id, email_verified=True)

        # 7. Marcar o token como utilizado
        atualizar_used_at_do_verification(verification_id=verification.id, used_at=datetime.now(timezone.utc))


        return {
            "message": "E-mail confirmado com sucesso!"
        }




    @staticmethod
    async def forgot_password(email: EmailStr):

        verification_token = generate_secure_token()
        token_hash = hash_token(verification_token)




        user = consultar_usuario(email=email)


        #verificando se o usuário existe
        if not user:
            raise HTTPException(
                status_code=404,
                detail="Usuário não encontrado."
            )
        

        #atualizando o token de verificação de email para redefinição de senha
        atualizar_token_verificacao_email(user_id=user.id, token_hash=token_hash, expires_at=datetime.now(timezone.utc) + timedelta(hours=1))



        #gerando um código de 8 dígitos
        codigo_de_verificacao = ''.join(str(random.randint(0, 9)) for _ in range(8))

        create_email_verification(
            user_id=user.id,
            token_hash=token_hash,
            expires_at= datetime.now(timezone.utc) + timedelta(minutes=30),
            codigo_de_verificacao=codigo_de_verificacao
        )






      
        await email_client.enviar_email_recuperacao_senha(
            email_destino=user.email,
            nome_cliente=user.name,
            token=verification_token,
            codigo_de_verificacao=codigo_de_verificacao
        )

        return {
            "message": "E-mail de recuperação de senha enviado com sucesso!" }




    @staticmethod
    def verify_code(codigo_verificacao: str, email: EmailStr):
        user = validar_codigo_verificacao(
            email=str(email),
            codigo_verificacao=codigo_verificacao,
        )

        if user is None:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "invalid_verification_code",
                    "message": "Código de verificação inválido ou expirado."
                }
            )


        ##atualizo as colunas is_active e  email_verified da tabela accounts
        token_payload = {
            "user_email": user["email"],
            "user_name": user["name"],
            "account_id": user["account_id"],
            "clinic_id": user["clinic_id"],
        }
        access_token = generate_access_token(token_payload)
        refresh_token = generate_refresh_token(token_payload)
        return {
            "status": "success",
            "message": "Código válido",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {"id": user["id"], "email": user["email"]},
        }



    @staticmethod
    async def reset_password(data, current_user: dict):
        email = current_user.get("user_email")
        user = consultar_usuario(LoginData(email=email, password="")) if email else None
       
        if user is None:
            raise HTTPException(status_code=404, detail="Usu�rio n�o encontrado.")
        if not verify_password(data.senhaAtual, user.hashed_password):
            raise HTTPException(status_code=400, detail="Senha atual incorreta.")
        if data.novaSenha != data.confirmarSenha:
            raise HTTPException(status_code=400, detail="A nova senha e a confirma��o n�o correspondem.")
        if data.novaSenha == data.senhaAtual:
            raise HTTPException(status_code=400, detail="A nova senha deve ser diferente da senha atual.")

        updated = atualizar_atualizar_senha_do_usuario(
            user_id=user.id,
            new_hashed_password=hash_password(data.novaSenha),
        )
        logger.info(f"reset_password -> reset_password")

        
        if not updated:
            raise HTTPException(status_code=500, detail="N�o foi poss�vel atualizar a senha.")
        return {"message": "Senha alterada com sucesso."}

