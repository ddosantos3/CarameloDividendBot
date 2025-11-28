from __future__ import annotations

import logging
import smtplib
from email.message import EmailMessage
from typing import List

from app.config import settings

logger = logging.getLogger(__name__)


def _fmt_currency(val: float) -> str:
    return f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _fmt_percent(val: float) -> str:
    return f"{val*100:.2f}%"


def _build_table(items: List[dict], title: str) -> str:
    if not items:
        return f"<p><strong>{title}:</strong> nenhum ativo elegível.</p>"

    rows = []
    for a in items:
        rows.append(
            "<tr>"
            f"<td>{a['ticker']}</td>"
            f"<td>{a['name']}</td>"
            f"<td>{a['sector'] or ''}</td>"
            f"<td>{_fmt_currency(a['price'])}</td>"
            f"<td>{_fmt_percent(a['dy'])}</td>"
            f"<td>{a['score']:.2f}</td>"
            "</tr>"
        )

    return (
        f"<h3>{title}</h3>"
        "<table style='width:100%; border-collapse:collapse; font-family:Arial, sans-serif; font-size:14px;'>"
        "<thead>"
        "<tr style='background:#0b1b2b; color:#ffffff;'>"
        "<th style='padding:8px; text-align:left;'>Ticker</th>"
        "<th style='padding:8px; text-align:left;'>Nome</th>"
        "<th style='padding:8px; text-align:left;'>Setor</th>"
        "<th style='padding:8px; text-align:left;'>Preço</th>"
        "<th style='padding:8px; text-align:left;'>DY</th>"
        "<th style='padding:8px; text-align:left;'>Score</th>"
        "</tr>"
        "</thead>"
        "<tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def build_email_html(analysis_text: str, stocks: List[dict], fiis: List[dict]) -> str:
    header = """
    <div style="background:#0b1b2b; color:#e8edf2; padding:16px; font-family:Arial, sans-serif;">
      <h2 style="margin:0;">Caramelo Dividends Bot</h2>
      <p style="margin:4px 0 0;">Radar diário de renda (Bazin/Bassi + Suno)</p>
    </div>
    """
    summary = (
        "<div style='padding:16px; font-family:Arial, sans-serif; color:#0b1b2b;'>"
        "<h3>Resumo do agente</h3>"
        f"<div style='background:#f5f7fa; padding:12px; border-radius:6px;'>{analysis_text.replace(chr(10), '<br/>')}</div>"
        "</div>"
    )
    tables = (
        "<div style='padding:0 16px 16px; font-family:Arial, sans-serif; color:#0b1b2b;'>"
        + _build_table(stocks, "Top Ações (dividendos)")
        + "<div style='height:12px;'></div>"
        + _build_table(fiis, "Top FIIs (renda imobiliária)")
        + "</div>"
    )
    footer = """
    <div style="padding:12px 16px; font-family:Arial, sans-serif; color:#6b7280; font-size:12px;">
      <p style="margin:0;">Este e-mail é gerado automaticamente. Não constitui recomendação personalizada.</p>
    </div>
    """
    return header + summary + tables + footer


def send_email(subject: str, html_content: str) -> None:
    if not settings.email_enabled:
        logger.info("Envio de e-mail desabilitado (EMAIL_ENABLED != true).")
        return
    if not (settings.smtp_server and settings.smtp_username and settings.smtp_password):
        logger.warning("SMTP não configurado; pulando envio de e-mail.")
        return
    if not (settings.email_from and settings.email_to):
        logger.warning("Campos de remetente/destinatário não configurados; pulando envio de e-mail.")
        return

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.email_from
    msg["To"] = settings.email_to
    msg.set_content("Seu cliente não suporta HTML. Veja em modo HTML.")
    msg.add_alternative(html_content, subtype="html")

    try:
        if settings.smtp_use_ssl:
            with smtplib.SMTP_SSL(settings.smtp_server, settings.smtp_port, timeout=30) as smtp:
                smtp.login(settings.smtp_username, settings.smtp_password)
                smtp.send_message(msg)
        else:
            with smtplib.SMTP(settings.smtp_server, settings.smtp_port, timeout=30) as smtp:
                smtp.starttls()
                smtp.login(settings.smtp_username, settings.smtp_password)
                smtp.send_message(msg)
        logger.info("E-mail enviado para %s", settings.email_to)
    except Exception as e:
        logger.error("Falha ao enviar e-mail: %s", e)
