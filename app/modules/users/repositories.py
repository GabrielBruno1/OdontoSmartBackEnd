from datetime import datetime, timezone
import logging
from fastapi import HTTPException

from app.infrastructure.database.session import SessionLocal
from app.modules.users.schemas import LoginData, Token_payload


logger = logging.getLogger(__name__)



from app.modules.users.models import Accounts, EmailVerifications
from app.modules.clinics.models import Clinics
from app.modules.plans.models import Plano


class PlanNotFoundError(Exception):
    pass

def consultar_usuario(user: LoginData):
    session = SessionLocal()
    try:
        logger.info("Consultando conta pelo e-mail informado no login.")
        return (
            session.query(Accounts)
            .filter(Accounts.email == user.email)
            .first()
        )
    except Exception:
        logger.exception("Erro ao consultar conta durante o login.")
        raise
    finally:
        session.close()


        

def create_user(profile_data, organizacao_data, hashed_password: str):
    session = SessionLocal()
    try:
        selected_plan = None
        if organizacao_data.plano is not None:
            selected_plan = (
                session.query(Plano)
                .filter(Plano.id == organizacao_data.plano.id)
                .first()
            )
            if selected_plan is None:
                raise PlanNotFoundError

        clinic = Clinics(
            name=organizacao_data.clinic_name,
            email=profile_data.email,
        )
        session.add(clinic)
        session.flush()
        new_account = Accounts(
            clinic_id=clinic.id,
            name=profile_data.nome,
            email=profile_data.email,
            hashed_password=hashed_password,
            email_verified=False,
            is_active=True,
            plan=None,
            plano_id=selected_plan.id if selected_plan is not None else None,
            role="owner",
            status="active",
        )
        session.add(new_account)
        session.flush()

        session.commit()

        return {
            "id": str(new_account.id),
            "email": new_account.email,
            "name": new_account.name,
            "account_id": str(new_account.id),
            "clinic_id": str(clinic.id),
            "clinic_name": clinic.name,
            "plano": (
                {
                    "id": str(selected_plan.id),
                    "name": selected_plan.name,
                    "description": selected_plan.description,
                    "monthlyPrice": selected_plan.monthlyPrice,
                    "annualMonthlyPrice": selected_plan.annualMonthlyPrice,
                    "features": [feature.feature for feature in selected_plan.features],
                }
                if selected_plan is not None
                else None
            ),
        }


    except Exception:
        session.rollback()
        raise


    finally:
        session.close()



def  atualizar_verificacao_email_do_usuario(user_id: int, verified: bool):
    session = SessionLocal()
    try:
        account = session.query(Accounts).filter(Accounts.id == user_id).first()
        if account:
            account.email_verified = verified
            session.commit()
            return True
        return False
    finally:
        session.close()


def retornar_id_do_usuario_atual(user: Token_payload):
    session = SessionLocal()
    try:
        account_id = (
            session
            .query(Accounts.id)
            .filter(
                Accounts.email == user["user"],
            )
            .scalar()  # retorna só o valor da coluna ou None
        )

        return account_id  # int | None

    finally:
        session.close()




def user_get_by_id(user_id: int):
    session = SessionLocal()
    try:
        user = (
            session
            .query(Accounts)
            .filter(Accounts.id == user_id)
            .first()
        )
        return user if user else None
    finally:
        session.close()



from app.modules.users.models import EmailVerifications

def create_email_verification(
    user_id: int,
    token_hash: str,
    expires_at,
    codigo_de_verificacao: str = None,
):
    session = SessionLocal()
    try:
        email_verification = EmailVerifications(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            codigo_de_verificacao=codigo_de_verificacao,
        )
        session.add(email_verification)
        session.commit()
    finally:
        session.close()


def consultar_email_verification(token_hash: str):
    session = SessionLocal()
    try:
        email_verification = (
            session
            .query(EmailVerifications)
            .filter(EmailVerifications.token_hash == token_hash)
            .first()
        )
        return email_verification if email_verification else None
    finally:
        session.close()



def atualizar_used_at_do_verification(verification_id: int, used_at):
    session = SessionLocal()
    try:
        verification = session.query(EmailVerifications).filter(EmailVerifications.id == verification_id).first()
        if verification:
            verification.used_at = used_at
            session.commit()
            return True
        return False
    finally:
        session.close()


def atualizar_token_verificacao_email(user_id: int, token_hash: str, expires_at):
    session = SessionLocal()
    try:
        verification = (
            session
            .query(EmailVerifications)
            .filter(EmailVerifications.user_id == user_id)
            .first()
        )
        if verification:
            verification.token_hash = token_hash
            verification.expires_at = expires_at
            session.commit()
            return True
        return False
    finally:
        session.close()


from sqlalchemy.orm import selectinload

def consultar_codigo_verificacao(email: str):
    session = SessionLocal()  # cria uma nova sessão
    try:
        accounts = (
                session.query(Accounts)
                .options(
                    selectinload(Accounts.email_verifications)
                )
                .filter(
                    Accounts.email == email
                )
                .all()
            )

        return accounts.email_verifications.codigo_de_verificacao if accounts else None  # Retorna o ID se encontrou, caso contrário, None
    finally:
        session.close()  # Garante que a sessão seja fechada depois da consulta



def  atualizar_email_do_usuario(user_id: int, email_verified: bool, verification_id: int, used_at):
    session = SessionLocal()
    try:
        account = session.query(Accounts).filter(Accounts.id == user_id).first()
        if account:
            account.email_verified = email_verified
            # Atualiza o used_at do EmailVerification
            verification = session.query(EmailVerifications).filter(EmailVerifications.id == verification_id).first()
            if verification:
                verification.used_at = used_at
            session.commit()
            return True
        return False
    finally:
        session.close()


def atualizar_atualizar_senha_do_usuario(user_id: int, new_hashed_password: str):
    session = SessionLocal()
    try:
        account = session.query(Accounts).filter(Accounts.id == user_id).first()
        if account:
            account.hashed_password = new_hashed_password
            session.commit()
            return True
        return False
    finally:
        session.close()


def validar_codigo_verificacao(email: str, codigo_verificacao: str):
    """Consome um código válido e confirma o email em uma única transação."""
    session = SessionLocal()
    try:
        agora = datetime.now(timezone.utc).replace(tzinfo=None)
        verification = (
            session.query(EmailVerifications)
            .join(Accounts, Accounts.id == EmailVerifications.user_id)
            .filter(
                Accounts.email == email,
                EmailVerifications.codigo_de_verificacao == codigo_verificacao,
                EmailVerifications.used_at.is_(None),
                EmailVerifications.expires_at > agora,
            )
            .order_by(EmailVerifications.created_at.desc())
            .first()
        )
        if verification is None:
            return None

        account = session.query(Accounts).filter(Accounts.id == verification.user_id).first()
        if account is None:
            return None

        account.email_verified = True
        verification.used_at = agora
        result = {
            "id": str(account.id),
            "email": account.email,
            "name": account.name,
            "account_id": str(account.id),
            "clinic_id": str(account.clinic_id),
        }
        session.commit()
        return result
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()











