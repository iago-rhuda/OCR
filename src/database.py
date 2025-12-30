# src/database.py
from sqlmodel import SQLModel, create_engine, Session

# Configuração hardcoded para seu Docker local
# Em produção, isso viria de variáveis de ambiente (.env)
DATABASE_URL = "postgresql://user:password@localhost:5432/receipt_db"

# O motor de conexão
engine = create_engine(DATABASE_URL, echo=True) # echo=True mostra o SQL no terminal (bom para debug)

def get_session():
    with Session(engine) as session:
        yield session

def init_db():
    # Cria as tabelas se elas não existirem
    SQLModel.metadata.create_all(engine)