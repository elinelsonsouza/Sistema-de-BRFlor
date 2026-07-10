"""
Coletor do PNCP (Portal Nacional de Contratações Públicas).

API pública, documentada em https://pncp.gov.br/api/consulta/swagger-ui/index.html
Endpoint usado: /v1/contratacoes/publicacao — contratações publicadas em um
intervalo de datas.

Observação: os nomes exatos de alguns campos podem mudar conforme a versão
da API; validar contra o swagger oficial ao rodar em produção pela primeira vez.
"""
import datetime
from decimal import Decimal, InvalidOperation

import httpx

from app.collectors.base import BaseCollector, RawOpportunity
from app.core.config import settings


class PNCPCollector(BaseCollector):
    source_code = "pncp"

    # Palavras-chave usadas como primeiro filtro grosso (a IA refina depois)
    KEYWORDS = [
        "rastreabilidade", "cadeia de custódia", "bioeconomia",
        "economia circular", "meio ambiente", "geoprocessamento",
        "internet das coisas", "iot", "automação", "software",
        "sistema", "plataforma", "inteligência artificial", "govtech",
        "tecnologia da informação", "monitoramento",
    ]

    def __init__(self, days_back: int = 3):
        self.days_back = days_back

    def fetch_new(self) -> list[RawOpportunity]:
        data_final = datetime.date.today()
        data_inicial = data_final - datetime.timedelta(days=self.days_back)

        results: list[RawOpportunity] = []
        pagina = 1

        with httpx.Client(base_url=settings.PNCP_BASE_URL, timeout=30.0) as client:
            while True:
                resp = client.get(
                    "/v1/contratacoes/publicacao",
                    params={
                        "dataInicial": data_inicial.strftime("%Y%m%d"),
                        "dataFinal": data_final.strftime("%Y%m%d"),
                        "codigoModalidadeContratacao": 6,  # Pregão Eletrônico
                        "pagina": pagina,
                    },
                )
                if resp.status_code != 200:
                    break

                payload = resp.json()
                items = payload.get("data", [])
                if not items:
                    break

                for item in items:
                    raw = self._to_raw_opportunity(item)
                    if raw and self._is_potentially_relevant(raw.title + " " + raw.raw_text):
                        results.append(raw)

                total_paginas = payload.get("totalPaginas", 1)
                if pagina >= total_paginas:
                    break
                pagina += 1

        return results

    def _is_potentially_relevant(self, text: str) -> bool:
        """Filtro grosso por palavra-chave. A classificação fina fica a
        cargo do pipeline de IA (fase 2)."""
        lowered = text.lower()
        return any(keyword in lowered for keyword in self.KEYWORDS)

    def _to_raw_opportunity(self, item: dict) -> RawOpportunity | None:
        try:
            external_id = str(
                item.get("numeroControlePNCP") or item.get("id") or ""
            )
            if not external_id:
                return None

            title = item.get("objetoCompra") or item.get("objeto") or "(sem título)"
            organ = (item.get("orgaoEntidade") or {}).get("razaoSocial")

            valor_raw = item.get("valorTotalEstimado")
            estimated_value = None
            if valor_raw is not None:
                try:
                    estimated_value = Decimal(str(valor_raw))
                except InvalidOperation:
                    estimated_value = None

            deadline = None
            data_encerramento = item.get("dataEncerramentoProposta")
            if data_encerramento:
                try:
                    deadline = datetime.datetime.fromisoformat(
                        data_encerramento.replace("Z", "+00:00")
                    ).date()
                except ValueError:
                    deadline = None

            source_url = item.get("linkSistemaOrigem") or None

            return RawOpportunity(
                external_id=external_id,
                title=title,
                organ=organ,
                source_url=source_url,
                raw_text=title,
                estimated_value=estimated_value,
                deadline=deadline,
                opportunity_type="licitacao",
            )
        except Exception:
            # Um item malformado não deve derrubar a coleta inteira
            return None
