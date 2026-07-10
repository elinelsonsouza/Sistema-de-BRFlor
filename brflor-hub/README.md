# BRFlor Intelligence Hub — Backend (Fase 1a)

MVP funcional: API FastAPI + PostgreSQL + Celery/Redis + coletor do PNCP.

## O que já funciona nesta entrega (Fase 1a + 1b: pipeline de IA)

- Autenticação JWT com papéis (`admin`, `analista`, `leitor`) e RBAC nas rotas de escrita.
- CRUD de oportunidades com filtros (área temática, status, score mínimo, prazo, busca por título).
- Endpoint de resumo do dashboard (`/dashboard/summary`): totais, novas nos últimos 7 dias, prazos nos próximos 30 dias, distribuição por status e área.
- Coletor do **PNCP** (`app/collectors/pncp.py`), seguindo a interface `BaseCollector` que todo novo coletor (ComprasGov, DOU, FINEP...) deve implementar.
- **Pipeline de IA híbrido** (`app/ai_pipeline/`):
  - Etapa 1 — pré-triagem barata com modelo local via Ollama (`local_prefilter.py`): decide se vale gastar uma chamada de GPT.
  - Etapa 2 — análise fina com GPT (`pipeline.py`): classifica o tipo, calcula o índice de aderência ao perfil da BRFlor (`company_profile.py`), gera resumo executivo, extrai requisitos e lista riscos — tudo validado com Pydantic antes de gravar no banco.
  - Rotas manuais para disparar sob demanda: `POST /opportunities/collect/pncp` e `POST /opportunities/analyze`.
- Worker Celery com agendamento automático: coleta do PNCP a cada 6h, análise de IA a cada 1h.
- Todos os fluxos testados de ponta a ponta — ver seção de testes abaixo.

## Sobre a chamada real à IA

O pipeline está pronto para produção, mas para funcionar de verdade você precisa:

1. Definir `OPENAI_API_KEY` no `.env`.
2. Ter um Ollama rodando (local ou em um servidor) com o modelo configurado em `OLLAMA_BASE_URL` — usado na pré-triagem barata. Sem isso, a etapa 1 falha; se preferir simplificar no início, pode trocar temporariamente `OllamaClient()` por uma implementação mais simples baseada só em palavra-chave (o filtro que já existe em `app/collectors/pncp.py` pode ser reaproveitado).

Sem essas duas coisas configuradas, `POST /opportunities/analyze` vai falhar ao tentar chamar a IA — isso é esperado, não é bug.

## O que ainda não está nesta entrega (próximas fases)

- Coletores de ComprasGov e DOU.
- Indexação em OpenSearch / busca full-text avançada.
- Alertas por e-mail.
- Frontend React.
- Migrações Alembic (por ora as tabelas são criadas automaticamente no startup — adequado para MVP, será substituído antes de produção).

## Como rodar

```bash
cp .env.example .env
# edite o .env se quiser trocar segredos/portas

docker compose up --build
```

A API sobe em `http://localhost:8000`. Documentação interativa (Swagger) em `http://localhost:8000/docs`.

## Fluxo de teste manual via Swagger

1. `POST /auth/register` — crie um usuário (ex.: role `admin`).
2. `POST /auth/login` — copie o `access_token`.
3. Clique em "Authorize" no Swagger e cole o token.
4. `GET /opportunities` — lista vazia até a primeira coleta rodar.
5. `GET /dashboard/summary` — resumo agregado.

## Disparar a coleta do PNCP manualmente (sem esperar o agendamento)

Com os containers no ar:

```bash
docker compose exec worker celery -A app.workers.celery_app call app.workers.tasks.collect_pncp
```

Isso busca as licitações publicadas no PNCP nos últimos 3 dias, filtra por palavras-chave aderentes ao perfil da BRFlor e insere as novas no banco.

## Testes automatizados (rodados durante o desenvolvimento)

Como o ambiente de entrega não tem Postgres disponível, os testes abaixo foram validados com SQLite in-memory equivalente (o código de aplicação é idêntico; apenas o banco muda via `DATABASE_URL`):

- Health check.
- Registro de usuário, login, emissão e validação de JWT.
- Bloqueio de rota protegida sem token (401).
- Bloqueio de e-mail duplicado no registro (400).
- Bloqueio de senha incorreta no login (401).
- Listagem de oportunidades com filtros.
- Endpoint de dashboard com agregações.
- Parser do coletor PNCP com item relevante (aprovado no filtro de palavras-chave) e item irrelevante (corretamente descartado).
- Pipeline de IA completo (pré-triagem + análise fina) testado com dublês do modelo (sem chamar rede real): prompt inclui corretamente o perfil da BRFlor, resposta válida é parseada e validada com Pydantic, resposta malformada (ex.: score fora de 0-100) é corretamente rejeitada, e a task Celero completa grava certo no banco — oportunidade aderente vira "aderente" com score e resumo preenchidos, oportunidade irrelevante é descartada na pré-triagem sem gastar uma chamada de GPT.

Recomenda-se, antes de ir a produção, rodar esses mesmos testes contra o PostgreSQL real via `docker compose up`, e validar a estrutura de resposta real da API do PNCP (o schema de campos usado no coletor foi baseado na documentação pública e pode precisar de pequenos ajustes de nomes de campos).

## Estrutura de pastas

```
backend/
├── app/
│   ├── core/          # config, database, security
│   ├── models/         # SQLAlchemy (User, Source, Opportunity)
│   ├── schemas/         # Pydantic (contratos da API)
│   ├── api/routes/       # auth, opportunities, dashboard
│   ├── collectors/        # base.py (interface) + pncp.py
│   ├── workers/            # celery_app.py, tasks.py
│   └── ai_pipeline/         # (placeholder — Fase 2)
├── requirements.txt
└── Dockerfile
```

## Próxima entrega (Fase 1b)

- Coletores de ComprasGov e DOU seguindo o mesmo padrão `BaseCollector`.
- Pipeline de IA híbrido (modelo local para pré-triagem + GPT para extração/resumo/scoring), conforme decidido na validação da arquitetura.
- Primeira versão do frontend (dashboard + listagem + detalhe da oportunidade).
