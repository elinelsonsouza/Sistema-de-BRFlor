from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, dashboard, opportunities
from app.core.database import Base, engine
from app.models import User, Source, Opportunity  # noqa: F401  (registra os modelos)

app = FastAPI(
    title="BRFlor Intelligence Hub",
    description="Plataforma de inteligência de oportunidades para a BRFlor.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restringir em produção
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # MVP: cria as tabelas diretamente. A partir da Fase 2, migrar para Alembic.
    Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(opportunities.router)
app.include_router(dashboard.router)
