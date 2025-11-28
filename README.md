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
````markdown
# CarameloDividendBot

CarameloDividendBot é um bot em Python para monitorar e analisar ativos (ações e fundos imobiliários) com foco em renda por dividendos na B3. O projeto coleta dados de mercado, aplica filtros e regras específicas (inspiradas em Bazin/Bassi), gera relatórios e pode enviar esses relatórios por e-mail.

## Tecnologias e dependências

- Python 3.11+
- yfinance (preços e dividendos via Yahoo Finance)
- pandas
- openai (apenas quando o agente IA for utilizado)
- python-dotenv (configuração via `.env`)
- fastapi + uvicorn (se desejar rodar como API)

## Configuração (Instalação)

1. Crie e ative o ambiente virtual

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Configure o `.env`

```bash
copy .env.example .env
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

### API e endpoints

- `POST /email/test` → inicia a análise e tenta enviar o relatório por e-mail (usando as configurações do `.env`). Retorna status OK ou erro de SMTP.

## Aviso legal

Este projeto é educacional/didático e não constitui recomendação de investimento. Use como ferramenta de estudo e pesquisa. Sempre confira relatórios e balanços das empresas, além de avaliar o seu perfil e objetivos.

## Envio por e-mail (opcional)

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

Ao rodar `python -m app.main`, o bot gera o relatório e, se `EMAIL_ENABLED=true`, tentará enviar por SMTP.

## Alterações importantes

- O universo de ativos é extraído automaticamente da composição do IBOV/IFIX (com fallback interno).
- Preços e dividendos via Yahoo Finance.
- Filtros inspirados em Bazin/Bassi, ajustáveis via configuração.
- Agente IA para elaborar pareceres e sumarizar análises (dependendo do token OpenAI configurado).

## Estrutura do repositório

- `app/` - Código-fonte principal
	- `ai/` - Agente de IA e integrações (OpenAI)
	- `core/` - Regras, filtros e modelos de dados
	- `data/` - Arquivos de universo (ex.: `universe_fiis.txt`)
	- `data_providers/` - Clientes e adaptadores (Yahoo, BRAPI)
	- `services/` - Lógica de negócios: análise, envio de e-mails, etc.

## Como contribuir

- Abra issues para bugs e features
- Use branches com nome descritivo: `feature/<nome>` ou `fix/<assunto>`
- Testes e linting são bem-vindos

## Segurança

- Não compartilhe o `.env`. Ele deve conter chaves e credenciais (tokens, SMTP credentials).
- Se chaves foram publicadas acidentalmente, revoque e gere novas chaves imediatamente.

## Licença

Distribuído sob a licença MIT — veja `LICENSE`.
