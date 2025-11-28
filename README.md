# Caramelo Dividends Bot

Bot em Python para montar um radar automático de ações de dividendos e FIIs na B3,
aplicar filtros no estilo Bazin + renda, e pedir para um agente de IA (OpenAI)
produzir um parecer estratégico.

## Stack

- Python 3.11+
- yfinance (preços/dividendos via Yahoo Finance)
- pandas (raspa composição do IBOV/IFIX na Wikipedia)
- openai (agente de IA)
- python-dotenv (config via .env)
- fastapi + uvicorn (API)

## Setup

1. Crie e ative o ambiente virtual

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Configure o `.env`

```bash
cp .env.example .env
# edite .env e coloque:
# - OPENAI_API_KEY
# - opcionais: ajustes de DY, limites de universo, etc.
```

3. Rodar em modo CLI

```bash
python -m app.main
```

4. Rodar servidor FastAPI

```bash
uvicorn app.server:app --reload
```

Endpoint para testar envio de e-mail:

- `POST /email/test` → roda a análise e tenta enviar o relatório por e-mail (usa as configs do `.env`). Retorna status OK ou erro de SMTP.

## Aviso importante

Este projeto é educacional/didático e não constitui recomendação de investimento.
Use como ferramenta de estudo e pesquisa. Sempre confira:

- Relatórios gerenciais dos FIIs
- Balanços das empresas
- Seu perfil de risco e objetivos pessoais

## Envio diário por e-mail (opcional)

Preencha no `.env`:

```
EMAIL_ENABLED=true
EMAIL_FROM="seu_email@dominio.com"
EMAIL_TO="ddosantosmkt@gmail.com"   # ou outro destinatário
SMTP_SERVER="smtp.seudominio.com"
SMTP_PORT=587
SMTP_USE_SSL=false                  # true para porta 465 ou servidores que exigem SSL direto
SMTP_USERNAME="seu_usuario_smtp"
SMTP_PASSWORD="sua_senha_smtp"
```

Ao rodar `python -m app.main`, o bot gera o relatório HTML e tenta enviar usando SMTP (STARTTLS).
## O que mudou

- Universo de ações/FIIs vem automaticamente da composição do IBOV/IFIX na Wikipedia (fallback interno curto caso a página mude), eliminando necessidade de token pago.
- Dados de preço/dividendos vêm via Yahoo Finance (gratuito). Os filtros seguem Bazin/Bassi ajustados para Selic alta (~15% em 2025): piso de DY mais rígido, histórico (5 anos para ações, 3 para FIIs) e foco em setores previsíveis.
- O agente de IA gera relatório com compra/manutenção/venda, calcula preço justo aproximado (Bazin) e sugere alocação entre ações e FIIs.
