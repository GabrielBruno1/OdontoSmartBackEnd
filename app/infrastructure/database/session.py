# app/db/session.py



import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

# =========================
# CONFIGURAÇÃO DO BANCO
# =========================

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL não configurada. "
        "Configure a variável de ambiente no Railway."
    )

# Compatibilidade com URLs PostgreSQL
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql://",
        1
    )

# =========================
# ENGINE (CONEXÃO)
# =========================
"""
O engine:
- gerencia conexões com o Postgres
- mantém pool de conexões
- é compartilhado por toda a aplicação
"""


engine = create_engine(
    DATABASE_URL,


    # Pool de conexões (importante para performance)
    poolclass=QueuePool,
    pool_size=10,          # conexões mantidas abertas
    max_overflow=20,       # conexões extras temporárias
    pool_timeout=30,       # espera máxima por conexão
    pool_recycle=1800,     # recicla conexão (evita timeout do Postgres)


    # Logs SQL (use True só em dev)
    echo=False,
)


# =========================
# SESSION FACTORY
# =========================
"""
SessionLocal:
- cria sessões sob demanda
- cada request / job usa uma sessão
- NÃO é uma sessão global
"""


SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,  # evita objetos "expirados"
)


# =========================
# DEPENDÊNCIA (FASTAPI)
# =========================
"""
Usado no FastAPI com Depends().
Garante:
- abertura da sessão
- commit/rollback seguro
- fechamento correto
"""


def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
