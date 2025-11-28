from __future__ import annotations

import logging

from app.services import run_full_analysis
from app.services.emailer import build_email_html, send_email

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)


def main() -> None:
    logger = logging.getLogger("main")
    logger.info("Iniciando Caramelo Dividends Bot (modo CLI)...")

    result = run_full_analysis()

    if result["status"] != "ok":
        logger.warning("Fluxo retornou status=%s | msg=%s", result["status"], result.get("message"))
        print(result)
        return

    print("\n" + "=" * 80)
    print("RELATÓRIO DO AGENTE DE DIVIDENDOS / FIIs")
    print("=" * 80 + "\n")
    print(result["analysis_text"])
    print("\n" + "=" * 80)
    print("TOP AÇÕES SELECIONADAS")
    print("=" * 80)

    for a in result["stocks"]:
        print(
            f"{a['ticker']}: preço={a['price']:.2f} | DY={a['dy']*100:.2f}% | "
            f"score={a['score']:.2f} | setor={a['sector']}"
        )

    print("\n" + "=" * 80)
    print("TOP FIIs SELECIONADOS")
    print("=" * 80)

    for a in result["fiis"]:
        print(
            f"{a['ticker']}: preço={a['price']:.2f} | DY={a['dy']*100:.2f}% | "
            f"score={a['score']:.2f} | setor={a['sector']}"
        )

    print("\n" + "=" * 80)
    print("FIM DO RELATÓRIO")
    print("=" * 80 + "\n")

    # Envio opcional por e-mail (configurado via .env)
    try:
        email_html = build_email_html(result["analysis_text"], result["stocks"], result["fiis"])
        send_email(subject="Radar diário - Caramelo Dividends Bot", html_content=email_html)
    except Exception as e:
        logger.warning("Falha ao preparar/enviar e-mail: %s", e)


if __name__ == "__main__":
    main()
