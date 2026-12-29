
from pydantic import BaseModel, EmailStr, Field, model_validator
from typing import List, Optional, Dict, Any
from uuid import UUID



class RegisterProfileData(BaseModel):
    nome: str
    email: EmailStr
    password: str


class PlanSelection(BaseModel):
    id: UUID


class RegisterOrganizationData(BaseModel):
    clinic_name: str = Field(min_length=1, max_length=150)
    cidade: str
    plano: "PlanSelection | None" = None

    @model_validator(mode="before")
    @classmethod
    def treat_empty_plan_as_unselected(cls, values):
        if isinstance(values, dict) and values.get("plano") == {}:
            values = {**values, "plano": None}
        return values


class RegisterPayload(BaseModel):
    profileData: RegisterProfileData
    organizacao: RegisterOrganizationData


class RegisterData(BaseModel):
    dadosCadastro: RegisterPayload


class ClinicProfileData(BaseModel):
    nome_da_clinica: str
    plano: dict[str, Any] | None = None


class RegisterResponse(BaseModel):
    status: str
    message: str
    user: dict
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    profileData: ClinicProfileData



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
