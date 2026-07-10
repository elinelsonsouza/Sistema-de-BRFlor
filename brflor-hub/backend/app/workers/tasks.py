import datetime
import logging

from app.ai_pipeline.local_prefilter import is_potentially_relevant
from app.ai_pipeline.ollama_client import OllamaClient
from app.ai_pipeline.openai_client import OpenAIClient
from app.ai_pipeline.pipeline import analyze_opportunity
from app.collectors.pncp import PNCPCollector
from app.core.database import SessionLocal
from app.models.opportunity import AnalysisStatus, Opportunity
from app.models.source import Source
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


def _get_or_create_source(db, code: str, name: str, type_: str) -> Source:
    source = db.query(Source).filter(Source.code == code).first()
    if not source:
        source = Source(code=code, name=name, type=type_)
        db.add(source)
        db.commit()
        db.refresh(source)
    return source


@celery_app.task(name="app.workers.tasks.collect_pncp")
def collect_pncp():
    """Coleta oportunidades do PNCP e persiste as novas (deduplicadas por
    external_id). Retorna quantas foram inseridas."""
    db = SessionLocal()
    inserted = 0
    try:
        source = _get_or_create_source(db, "pncp", "PNCP", "licitacao")

        collector = PNCPCollector()
        raw_opportunities = collector.fetch_new()

        for raw in raw_opportunities:
            exists = (
                db.query(Opportunity)
                .filter(
                    Opportunity.source_id == source.id,
                    Opportunity.external_id == raw.external_id,
                )
                .first()
            )
            if exists:
                continue

            opportunity = Opportunity(
                source_id=source.id,
                external_id=raw.external_id,
                title=raw.title,
                organ=raw.organ,
                opportunity_type=raw.opportunity_type,
                raw_text=raw.raw_text,
                source_url=raw.source_url,
                estimated_value=raw.estimated_value,
                deadline=raw.deadline,
                # summary/adherence_score/thematic_area são preenchidos
                # pelo pipeline de IA na Fase 2
            )
            db.add(opportunity)
            inserted += 1

        db.commit()

        source.last_collected_at = datetime.datetime.now(datetime.timezone.utc)
        db.commit()

        logger.info("PNCP: %s novas oportunidades inseridas", inserted)
        return inserted
    except Exception:
        db.rollback()
        logger.exception("Falha na coleta do PNCP")
        raise
    finally:
        db.close()


# Score mínimo para marcar automaticamente como "aderente" após a análise
# (abaixo disso, fica "não_aderente" mas continua consultável)
AUTO_ADHERENCE_THRESHOLD = 60


@celery_app.task(name="app.workers.tasks.analyze_pending_opportunities")
def analyze_pending_opportunities(limit: int = 20):
    """Roda o pipeline de IA híbrido sobre oportunidades ainda não
    analisadas (status 'novo'). Pré-triagem local decide se vale a pena
    gastar uma chamada de GPT; a análise fina classifica, extrai,
    pontua a aderência, resume e lista riscos.

    Retorna um dicionário com contagem de processadas/descartadas/erros.
    """
    db = SessionLocal()
    stats = {"processadas": 0, "descartadas_no_prefiltro": 0, "erros": 0}
    try:
        pending = (
            db.query(Opportunity)
            .filter(Opportunity.analysis_status == AnalysisStatus.novo)
            .limit(limit)
            .all()
        )

        local_client = OllamaClient()
        gpt_client = None  # instanciado sob demanda (falha cedo se faltar API key)

        for opp in pending:
            try:
                if not is_potentially_relevant(local_client, opp.title, opp.raw_text or opp.title):
                    opp.analysis_status = AnalysisStatus.nao_aderente
                    opp.adherence_score = 0
                    stats["descartadas_no_prefiltro"] += 1
                    continue

                if gpt_client is None:
                    gpt_client = OpenAIClient()

                result = analyze_opportunity(
                    gpt_client, opp.title, opp.organ, opp.raw_text or opp.title
                )

                opp.opportunity_type = result.opportunity_type
                opp.thematic_area = result.thematic_area
                opp.adherence_score = result.adherence_score
                opp.summary = result.summary
                opp.requirements = result.requirements
                opp.risks = result.risks
                opp.analysis_status = (
                    AnalysisStatus.aderente
                    if result.adherence_score >= AUTO_ADHERENCE_THRESHOLD
                    else AnalysisStatus.nao_aderente
                )
                stats["processadas"] += 1

            except Exception:
                logger.exception("Falha ao analisar oportunidade %s", opp.id)
                stats["erros"] += 1
                continue

        db.commit()
        logger.info("Análise de IA concluída: %s", stats)
        return stats
    finally:
        db.close()
