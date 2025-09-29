# ChatGPT API — Orquestrador de Conteúdo para LinkedIn

> **Objetivo**: Serviço FastAPI que recebe um **prompt**, gera **conteúdo PT/EN + image_prompt** via OpenAI e publica automaticamente por meio do **LinkedIn Poster API**.

---

## 📦 Visão geral

Este projeto expõe um endpoint HTTP que:
1. Recebe um `user_prompt` (ideia do post).
2. Gera **duas versões do texto** (PT-BR e EN-US) e um `image_prompt` usando a OpenAI.
3. Envia o(s) texto(s) gerado(s) para a **LinkedIn Poster API** publicar (um post em PT e um em EN).

Fluxo resumido:

```
Cliente → (POST /generate) → ChatGPT API → OpenAI (geração)
                                      ↘  LinkedIn Poster API (publicação)
```

---

## 🧭 Arquitetura & Pastas

Estrutura de diretórios (simplificada):

```
chatgpt-api/
├─ .env
├─ .gitignore
├─ 25-09-2025_en-us.txt
├─ 25-09-2025_pt-br.txt
├─ LICENSE
└─ src/
   └─ app/
      ├─ main.py
      ├─ config/
      │  └─ settings.py
      ├─ utils/
      │  ├─ prompt.py
      │  └─ provider.py
      ├─ application/
      │  └─ services/
      │     ├─ chatgpt_service.py
      │     └─ linkedin_service.py
      └─ infra/
         ├─ routes/
         │  └─ chatgpt.py
         └─ client/
            ├─ chatgpt_client.py
            └─ linkedin_client.py
```

**Principais camadas**:
- `src/app/main.py`: instância FastAPI e montagem das rotas.
- `src/app/infra/routes/chatgpt.py`: rotas públicas (ex.: `POST /generate`).  
- `src/app/application/services/`: orquestração de caso de uso (gera conteúdo, chama publicação).
- `src/app/infra/client/`: clientes externos (OpenAI e LinkedIn Poster).
- `src/app/config/settings.py`: configuração via variáveis de ambiente (Pydantic Settings).
- `src/app/utils/`: utilitários (prompts, provedores de dependências, etc).

---

## 🔐 Variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto (ao lado de `src/`) com as chaves abaixo:

```env
# OpenAI
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.openai.com/v1

# LinkedIn Poster API
LINKEDIN_POSTER_BASE_URL=http://localhost:9000   # ajuste para seu endpoint real
LINKEDIN_POSTER_TOKEN=seu_token_de_acesso        # se aplicável
```

> **Dicas**:  
> - A API da OpenAI **exige billing** no projeto; chaves do tipo `sk-proj-...`.  
> - Assinatura do ChatGPT **não** cobre a API — o faturamento é separado.  
> - Para ambientes locais, crie também uma versão `.env.example` sem segredos para compartilhar com o time.

---

## 🚀 Execução local

### 1) Pré‑requisitos
- Python 3.11+ (recomendado)
- `uvicorn`, `fastapi`, `httpx`, `pydantic-settings`, `openai` (SDK novo)

### 2) Instalação
```bash
# dentro de chatgpt-api/
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install --upgrade pip
pip install fastapi uvicorn httpx pydantic-settings openai python-dotenv
```

### 3) Rodando
```bash
uvicorn app.main:app --reload --port 8000
```

A API estará disponível em: `http://localhost:8000`  
Swagger (docs): `http://localhost:8000/docs`

---

## 🧪 Endpoints

### `POST /generate`

Gera conteúdo (PT/EN) e dispara a publicação no LinkedIn Poster API.

**Query/Form**:
- `user_prompt` (string) — texto-base/tema do post.

**Exemplo (cURL)**:
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "user_prompt=Tema: AWS Lambda para APIs"
```

**Resposta (200/201)**:
```json
{
  "status": 201,
  "message": "Posts created!"
}
```

> Internamente, o serviço:
> 1) chama o **ChatGPTService** → **ChatGPTClient** (OpenAI) para gerar `text_pt`, `text_en` e `image_prompt`;  
> 2) chama o **LinkedInService** → **LinkedInClient** (Poster API) para publicar cada idioma.

---

## 🧠 Geração de conteúdo (OpenAI)

O `ChatGPTClient` usa o SDK **OpenAI (Responses API)**.  
- `instructions` recebe um **SYSTEM_PROMPT** com o template PT/EN, engajamento, bullets para tecnologias (o que é / por que / para que / para quem), CTA e hashtags no final.  
- `input` recebe o `user_prompt` (o tema específico).  
- O serviço espera um **JSON** com chaves: `text_pt`, `text_en`, `image_prompt` (montado via prompt engineering).

### Tratamento de erros comuns
- **429 insufficient_quota**: configure **billing** no projeto da OpenAI e uso de chave `sk-proj-...`.  
- **Rate limit**: implemente **backoff**/retries no cliente HTTP (o Poster já tem tentativa; ajuste se necessário).

---

## 📨 Publicação (LinkedIn Poster API)

O `LinkedInClient` conversa com o **LinkedIn Poster API** (projeto irmão) para criar o post.  
Padrão de payload típico do Poster:
```json
{
  "commentary": "...texto do post...",
  "visibility": "PUBLIC",
  "content": {
    "media": { "id": "urn:li:digitalmediaAsset:..." }
  }
}
```
> **Obs.**: este projeto envia **um post PT** e **um post EN** (duas chamadas).  
> Se desejar publicar só um idioma, adapte o `ChatGPTService` e o `LinkedInService` (flag no request).

---

## 🔧 Configuração (Settings)

Arquivo: `src/app/config/settings.py`  
- Carrega `.env` automaticamente (via Pydantic Settings).  
- Variáveis principais: `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `LINKEDIN_POSTER_BASE_URL`, `LINKEDIN_POSTER_TOKEN` (quando usado).
- Exporte-as no ambiente (CI/CD) ou mantenha no `.env` local (não commitar segredos).

---

## 📁 Organização de código

- **Domain/Application**: `application/services/*`  
  Orquestra regra de negócio (gerar conteúdo, publicar).  
- **Infra**: `infra/client/*` e `infra/routes/*`  
  Adaptações para HTTP externos e endpoints públicos.  
- **Config/Utils**: `config/*`, `utils/*`  
  Settings, prompts, providers de dependência.

Essa separação ajuda a manter o **código testável** e **independente de framework**.

---

## ✅ Boas práticas

- **Multipart para uploads** (se/quando enviar imagem para o Poster).  
- **Sanitização de texto** antes de publicar (remover caracteres de controle que podem quebrar a API do LinkedIn).  
- **Idempotência**: considere um `Idempotency-Key` para evitar posts duplicados.  
- **Logs estruturados**: inclua `request_id` (útil para depurar).  
- **Limite de caracteres**: o LinkedIn aceita ~3000 chars; trunque e mova hashtags para o final.

---

## 🧷 Exemplos de uso

### Gerar & publicar
```bash
curl -X POST "http://localhost:8000/generate" -d "user_prompt=Explique SQS para iniciantes"
```

### Integrar com seu orquestrador
Trecho de código (assíncrono) usando Responses API:
```python
from openai import AsyncOpenAI

client = AsyncOpenAI()

resp = await client.responses.create(
    model="gpt-5-nano",
    instructions=SYSTEM_PROMPT,
    input="Tema: Big-O Notation nas entrevistas",
)
text = resp.output_text  # string; parse para JSON conforme seu prompt
```

---

## 🧪 Testes

Sugerido (exemplos a criar):
- **Unitários** para `ChatGPTService` e `LinkedInService` (mock dos clients HTTP).
- **Integração** do endpoint `/generate` (com httpx AsyncClient e app FastAPI).

---

## 🛠️ Scripts úteis (sugestão)

**Makefile** (opcional):
```makefile
run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -q
```

---

## 📦 Deploy

- **Docker** (sugestão mínima):
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY ./src /app/src
COPY ./.env /app/.env
RUN pip install --no-cache-dir fastapi uvicorn httpx pydantic-settings openai
CMD [ "uvicorn", "app.main:app", "--port", "8000" ]
```

- **Env vars** configuradas via secret manager do provedor (AWS/GCP/Azure).  
- **Healthcheck**: responda `GET /docs` ou adicione `GET /healthz` (recomendado).

---

## 🔒 Segurança

- Nunca commitar **chaves** (`OPENAI_API_KEY`, tokens do Poster).  
- Revogar e girar secrets em caso de vazamento.  
- Validar input (`user_prompt`) para evitar logs sensíveis.

---

## 🗺️ Roadmap

- [ ] Template presets (Tutorial, Reflexão, Anúncio, Case).  
- [ ] Publicar apenas um idioma (flag no request).  
- [ ] Idempotência nativa (header + cache).  
- [ ] Retries com backoff exponencial e jitter.  
- [ ] Structured Outputs (JSON Schema) com validação.

---

## 📄 Licença

Veja `LICENSE`.
