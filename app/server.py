from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.services import run_full_analysis
from app.services.emailer import build_email_html, send_email

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Caramelo Dividends Bot API",
    description="API para análise automática de ações de dividendos e FIIs na B3.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> Dict[str, Any]:
    return {"status": "ok", "message": "Caramelo Dividends Bot API está no ar."}


@app.post("/analise")
def analise() -> Dict[str, Any]:
    logger.info("Chamada ao endpoint /analise")
    result = run_full_analysis()
    return result


@app.post("/email/test")
def email_test() -> Dict[str, Any]:
    """
    Roda a análise completa e tenta enviar o relatório por e-mail.
    Útil para validar a configuração SMTP/credenciais.
    """
    logger.info("Chamada ao endpoint /email/test (reenvio de relatório por e-mail)")
    result = run_full_analysis()

    if result.get("status") != "ok":
        return {"status": "error", "message": "Análise falhou, e-mail não enviado", "result": result}

    try:
        html = build_email_html(result["analysis_text"], result["stocks"], result["fiis"])
        send_email(subject="Teste de envio - Caramelo Dividends Bot", html_content=html)
    except Exception as e:
        logger.error("Erro ao enviar e-mail no /email/test: %s", e)
        return {"status": "error", "message": f"Falha ao enviar e-mail: {e}"}

    return {"status": "ok", "message": "Relatório enviado por e-mail (teste)"}
