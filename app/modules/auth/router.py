from fastapi import APIRouter, Depends, Response, Cookie, Request
from .schemas import (
    LoginRequest,
    RegisterData,
    RegisterResponse,
    TokenResponse,
    VerifyCodeRequest,
    ResetPasswordRequest,
)
from .service import AuthService
from pydantic import EmailStr

from app.core.security import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


import logging
logger = logging.getLogger(__name__)

@router.post("/register", response_model=RegisterResponse)
async def register(data: RegisterData):

    '''
    ex: da entrada data: 

O corpo deve seguir este formato. Sem plano, omita plano:

{
  "dadosCadastro": {
    "profileData": {
      "nome": "Ana Silva",
      "email": "ana@example.com",
      "password": "SenhaForte123!"
    },
    "organizacao": {
      "clinic_name": "Clínica Sorriso",
      "cidade": "São Paulo"
    }
  }
}

Se a pessoa selecionou um plano, inclua o ID dele em organizacao.plano:

{
  "dadosCadastro": {
    "profileData": {
      "nome": "Ana Silva",
      "email": "ana@example.com",
      "password": "SenhaForte123!"
    },
    "organizacao": {
      "clinic_name": "Clínica Sorriso",
      "cidade": "São Paulo",
      "plano": {
        "id": "UUID_DE_UM_PLANO_EXISTENTE"
      }
    }
  }
}
    '''

    registration = data.dadosCadastro
    organization = registration.organizacao
    logger.info(
        "Cadastro recebido: profile_fields=%s organization_fields=%s plan_selected=%s",
        sorted(registration.profileData.model_fields_set),
        sorted(organization.model_fields_set),
        organization.plano is not None,
    )

    try:
        result = await AuthService.register(data)
    except Exception:
        logger.exception("Falha ao processar cadastro da clínica.")
        raise

    logger.info("Cadastro processado com sucesso.")
    return result


'''   saída     token_payload = {
            "user_email": user["email"],
            "user_name": user["name"],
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
            "profileData": { profileData: { nome: '...', email: emailCadastro } }
        }
'''


# router.py

@router.post("/login") #response_model=TokenResponse
async def login(
    data: LoginRequest,
    response: Response
):

    result = await AuthService.login(data)
    logger.info(f"result {result}")

    response.set_cookie(
        key="refresh_token",
        value=result["refresh_token"],
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 30,
        path="/"
    )
 

    return result


@router.post("/refresh")
def refresh(refresh_token: str = Cookie(None)):
    acess_token = AuthService.refresh_access_token(refresh_token)
    return {"access_token": acess_token}




@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("refresh_token")
    return {"message": "Logout realizado"}






#executa após clicar em "avançar" após definir o email de envio de verificação
@router.post("/forgot-password")
async def forgot_password(email: EmailStr):    
    # Lógica para lidar com a solicitação de redefinição de senha
    return await AuthService.forgot_password(email)



#executa após clicar em "verificar" na tela da qual foi digitada o codigo
@router.post("/verify-code")
async def verify_code(data: VerifyCodeRequest):
    resposta = AuthService.verify_code(
        codigo_verificacao=data.code,
        email=data.email,
    )
    print("resposta: ", resposta)


'''Resposta: {"status":"success", "message":"Código válido",
"access_token":"..", "refresh_token":"..", "token_type":"bearer",
"user":{"id":"..", "email":".."}}'''



#executa após clicar em "redefinir" na tela de alteração de senha
@router.put("/reset-password")
async def reset_password(data: ResetPasswordRequest, current_user = Depends(get_current_user)):
    

    logger.info(f"data: {data}")
    dados_recebidos = data.dados

    '''
      dados_recebido = {
    senhaAtual: 'SenhaAtual123',
    novaSenha: 'NovaSenha456',
    confirmarSenha: 'NovaSenha456',
  };
    '''
    # Lógica para redefinir a senha usando o token
    return await AuthService.reset_password(dados_recebidos, current_user)




@router.post("/verify-email")
async def verify_email(token: str):
    # Lógica para verificar o email
    return await AuthService.verify_email(token)






