
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any



class RegisterProfileData(BaseModel):
    nome: str
    matricula: str
    email: EmailStr
    password: str


class RegisterOrganizationData(BaseModel):
    cidade: str
    setor: str


class RegisterPayload(BaseModel):
    profileData: RegisterProfileData
    organizacao: RegisterOrganizationData


class RegisterData(BaseModel):
    dadosCadastro: RegisterPayload


class RegisterResponse(BaseModel):
    status: str
    message: str
    user: dict



class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class VerifyCodeRequest(BaseModel):
    email: EmailStr
    code: str


class ResetPasswordData(BaseModel):
    senhaAtual: str
    novaSenha: str
    confirmarSenha: str


class ResetPasswordRequest(BaseModel):
    dados: ResetPasswordData


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class payload(BaseModel):
    payload: Dict[str, Any]
