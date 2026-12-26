from datetime import datetime, timezone
import logging
from fastapi import HTTPException

from app.infrastructure.database.session import SessionLocal
from app.modules.users.models import Accounts, EmailVerifications, Profile
from app.modules.users.schemas import LoginData, Token_payload
from app.modules.organizacao.models import Organizacao

from app.core.security import hash_password

logger = logging.getLogger(__name__)



def consultarProfileData(email):
    session = SessionLocal()
    try:
        account = (
            session.query(Accounts)
            .options(
                selectinload(Accounts.profile),
                selectinload(Accounts.organizacao),
            )
            .filter(Accounts.email == email)
            .first()
        )
        if account is None or account.profile is None or account.organizacao is None:
            logger.warning("Dados de perfil ausentes para a conta consultada.")
            return None

        '''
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
        '''
        return {
            "profileData": {
                "nome": account.profile.nome,
                "matricula": account.profile.matricula,
                "orgao": account.organizacao.setor,
                'cargo': '',
                "fotoPerfil": {
                                'image_url': account.profile.fotoPerfil, #image_url='/uploads/imagens/abc123.jpg'
                                'file': {
                                                    'uri': '',
                                                    'name': '',
                                                    'type': '',

                                            },
                                    },

            },
            "organizacao": {
                "cidade": account.organizacao.nome,
                "setor": account.organizacao.setor,
            },
        }
    except Exception:
        logger.exception("Erro ao consultar os dados de perfil do usuario.")
        raise
    finally:
        session.close()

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


        

def create_user(profile_data, organizacao_data):
    session = SessionLocal()
    try:
        organizacao = (
            session.query(Organizacao)
            .filter(
                Organizacao.nome == organizacao_data.cidade,
                Organizacao.setor == organizacao_data.setor,
            )
            .first()
        )
        if organizacao is None:
            raise HTTPException(
                status_code=404,
                detail="Não existe organização cadastrada para essa cidade e setor.",
            )

        new_account = Accounts(
            organizacao_id=organizacao.id,
            name=profile_data.nome,
            matricula=profile_data.matricula,
            email=profile_data.email,
            hashed_password=hash_password(profile_data.password),
            cidade=organizacao_data.cidade,
            setor=organizacao_data.setor,
            email_verified=False,
            is_active=True,
        )
        session.add(new_account)
        session.flush()

        profile = Profile(
            account_id=new_account.id,
            organizacao_id=organizacao.id,
            nome=profile_data.nome,
            matricula=profile_data.matricula,
        )
        session.add(profile)
        session.commit()

        return {
            "id": str(new_account.id),
            "email": new_account.email,
            "name": new_account.name,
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
        result = {"id": str(account.id), "email": account.email, "name": account.name}
        session.commit()
        return result
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()











