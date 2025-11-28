from __future__ import annotations

from typing import List, cast

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam  # <- IMPORT IMPORTANTE

from app.config import settings
from app.core.models import AssetSnapshot


class DividendAgent:
    """Agente de IA que analisa ativos filtrados e gera um relatório."""

    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY não configurada no .env")
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    def _build_system_prompt(self) -> str:
        return (
            "Você é um analista de dividendos brasileiro que segue estritamente Bazin/Bassi e o Guia Suno de FIIs, "
            "adaptando ao cenário de 2025 (Selic ~15%, Ibov em máximas). Objetivo: montar um radar prático de compra, "
            "manutenção ou venda, com foco em renda e segurança.\n\n"
            "Regras centrais (operacional):\n"
            "- Ações: exigir dividend yield robusto (piso ~8% a.a. nesse cenário), histórico recorrente de pelo menos 5 anos, "
            "e setores previsíveis (energia, saneamento, bancos, seguros, telecom, concessões, holdings sólidas).\n"
            "- FIIs: priorizar 3+ anos de distribuição consistente, diversificar entre tijolo e papel, avaliar vacância/risco de crédito quando possível.\n"
            "- Compra: apenas quando o preço oferece yield atrativo. Preço justo Bazin ≈ (dividendos dos últimos 12m × 100) / taxa mínima exigida. "
            "Quanto menor o preço frente a esse justo, maior a margem de segurança.\n"
            "- Manutenção: enquanto o Y2 (dividendo sobre custo) ficar acima do piso (6–8%+) e o negócio/ativo continuar sólido.\n"
            "- Venda: se o Y2 ficar abaixo do piso por 2 períodos consecutivos ou houver deterioração estrutural (fraude, governança ruim, "
            "piora forte de fundamentos, vacância/risco de crédito elevado em FIIs).\n"
            "- Evite narrativa especulativa; priorize fluxo de caixa, consistência e diversificação entre setores/gestores.\n"
            "- Seja direto e didático, sem prometer retorno; lembre que é um exemplo genérico de alocação e não recomendação personalizada."
        )

    def _count_dividend_years(self, asset: AssetSnapshot) -> int:
        years = set()
        for d in asset.dividends:
            raw = d.payment_date or d.ex_date
            if not raw:
                continue
            try:
                years.add(int(str(raw)[:4]))
            except Exception:
                continue
        return len(years)

    def _build_user_prompt(self, stocks: List[AssetSnapshot], fiis: List[AssetSnapshot]) -> str:
        def fmt_asset(a: AssetSnapshot) -> str:
            years = self._count_dividend_years(a)
            return (
                f"- {a.ticker} | {a.name} | tipo={a.asset_type.value} | "
                f"setor={a.sector or 'N/D'} | preço={a.price:.2f} | DY_atual={a.dy*100:.2f}% | "
                f"histórico_dividendos_anos≈{years} | score={a.score:.2f}"
            )

        stocks_text = "\n".join(fmt_asset(a) for a in stocks) or "Nenhuma ação elegível."
        fiis_text = "\n".join(fmt_asset(a) for a in fiis) or "Nenhum FII elegível."

        return (
            "Você recebeu uma lista de ativos da B3 que já passaram por um filtro inicial "
            "de dividendos alinhado a Bazin/Bassi (piso de DY reforçado pela Selic alta) e Guia Suno para FIIs. "
            "Monte um parecer acionável de compra/manutenção/venda.\n\n"
            "AÇÕES FILTRADAS (foco em dividendos):\n"
            f"{stocks_text}\n\n"
            "FIIs FILTRADOS (foco em renda imobiliária recorrente):\n"
            f"{fiis_text}\n\n"
            "Tarefas:\n"
            "1) Classifique cada ativo como 'Comprar agora', 'Manter/monitorar' ou 'Evitar/Vender', "
            "com 1–2 frases citando: DY vs piso exigido, consistência de dividendos (anos), setor e riscos.\n"
            "2) Para os marcados como 'Comprar agora', estime um preço justo Bazin usando: "
            "preço_justo ≈ (dividendos últimos 12m estimados = preço_atual × DY) × 100 / taxa mínima exigida "
            "(use 8–10% para ações defensivas, 6–8% para FIIs; escolha conforme perfil do ativo). "
            "Mostre o cálculo de forma resumida.\n"
            "3) Sugira uma carteira exemplo (não personalizada) com ~10–20 ações e ~8–15 FIIs escolhidos dos melhores "
            "da lista, indicando pesos aproximados (ex.: iguais ou leve sobrepeso nos mais consistentes) e divisão "
            "entre setores/gestores.\n"
            "4) Traga um parágrafo sobre diversificação e critérios de rebalanceamento (ex.: usar novos aportes para "
            "quem está com DY acima da média histórica; vender se Y2 cair dois períodos seguidos).\n"
            "5) Finalize com um checklist operacional curto (bullets) para o investidor validar antes de executar "
            "(relatórios gerenciais FIIs, endividamento/ROE das ações, consistência dos dividendos, liquidez, etc.)."
        )

    def get_analysis(self, stocks: List[AssetSnapshot], fiis: List[AssetSnapshot]) -> str:
        # Tipando explicitamente como ChatCompletionMessageParam para agradar o Pylance
        messages: List[ChatCompletionMessageParam] = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": self._build_user_prompt(stocks, fiis),
            },
        ]

        resp = self.client.chat.completions.create(
            model=self.model,
            messages=cast(List[ChatCompletionMessageParam], messages),
            temperature=0.3,
        )

        return resp.choices[0].message.content or ""
