# ChatGPT API — LinkedIn Content Orchestrator

> **Goal**: FastAPI service that receives a **prompt**, generates **PT/EN content + image_prompt** via OpenAI, and automatically publishes through the **LinkedIn Poster API**.

---

## 📦 Overview

This project exposes an HTTP endpoint that:

1. Receives a `user_prompt` (post idea).
2. Generates **two text versions** (PT-BR and EN-US) and an `image_prompt` using OpenAI.
3. Sends the generated text(s) to the **LinkedIn Poster API** to publish (one PT post and one EN post).

Summary flow:

```
Client → (POST /generate) → ChatGPT API → OpenAI (generation)
                                  ↘  LinkedIn Poster API (publishing)
```

---

## 🧭 Architecture & Folders

Directory structure (simplified):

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

**Main layers**:

* `src/app/main.py`: FastAPI app instance and route mounting.
* `src/app/infra/routes/chatgpt.py`: public routes (e.g., `POST /generate`).
* `src/app/application/services/`: use-case orchestration (generate content, trigger publishing).
* `src/app/infra/client/`: external clients (OpenAI and LinkedIn Poster).
* `src/app/config/settings.py`: environment-based config (Pydantic Settings).
* `src/app/utils/`: utilities (prompts, dependency providers, etc.).

---

## 🔐 Environment variables

Create a `.env` file at the project root (next to `src/`) with:

```env
# OpenAI
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.openai.com/v1

# LinkedIn Poster API
LINKEDIN_POSTER_BASE_URL=http://localhost:9000   # adjust to your real endpoint
LINKEDIN_POSTER_TOKEN=your_access_token          # if applicable
```

> **Tips**:
>
> * The OpenAI API **requires billing** at the project level; keys look like `sk-proj-...`.
> * ChatGPT subscriptions **do not** cover the API — billing is separate.
> * For local environments, also provide a `.env.example` without secrets to share with the team.

---

## 🚀 Running locally

### 1) Prerequisites

* Python 3.11+ (recommended)
* `uvicorn`, `fastapi`, `httpx`, `pydantic-settings`, `openai` (new SDK)

### 2) Install

```bash
# inside chatgpt-api/
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install --upgrade pip
pip install fastapi uvicorn httpx pydantic-settings openai python-dotenv
```

### 3) Run

```bash
uvicorn app.main:app --reload --port 8000
```

API: `http://localhost:8000`
Swagger (docs): `http://localhost:8000/docs`

---

## 🧪 Endpoints

### `POST /generate`

Generates content (PT/EN) and triggers publishing in the LinkedIn Poster API.

**Query/Form**:

* `user_prompt` (string) — base text/topic of the post.

**Example (cURL)**:

```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "user_prompt=Topic: AWS Lambda for APIs"
```

**Response (200/201)**:

```json
{
  "status": 201,
  "message": "Posts created!"
}
```

> Internally, the service:
>
> 1. calls **ChatGPTService** → **ChatGPTClient** (OpenAI) to generate `text_pt`, `text_en`, and `image_prompt`;
> 2. calls **LinkedInService** → **LinkedInClient** (Poster API) to publish each language.

---

## 🧠 Content Generation (OpenAI)

`ChatGPTClient` uses the **OpenAI SDK (Responses API)**.

* `instructions` receives a **SYSTEM_PROMPT** with the PT/EN template, engagement, bullets for technologies (what it is / why / what for / who for), CTA, and hashtags at the end.
* `input` receives the `user_prompt` (specific topic).
* The service expects **JSON** with keys: `text_pt`, `text_en`, `image_prompt` (enforced via prompt engineering).

### Common error handling

* **429 insufficient_quota**: enable **billing** on the OpenAI project and use an `sk-proj-...` key.
* **Rate limit**: implement **backoff**/retries in the HTTP client (the Poster already retries; tune as needed).

---

## 📨 Publishing (LinkedIn Poster API)

`LinkedInClient` talks to the **LinkedIn Poster API** (sibling project) to create the post.
Typical Poster payload:

```json
{
  "commentary": "...post text...",
  "visibility": "PUBLIC",
  "content": {
    "media": { "id": "urn:li:digitalmediaAsset:..." }
  }
}
```

> **Note**: this project sends **one PT post** and **one EN post** (two calls).
> If you want to publish only one language, adapt `ChatGPTService` and `LinkedInService` (request flag).

---

## 🔧 Configuration (Settings)

File: `src/app/config/settings.py`

* Loads `.env` automatically (via Pydantic Settings).
* Main variables: `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `LINKEDIN_POSTER_BASE_URL`, `LINKEDIN_POSTER_TOKEN` (when used).
* Export them in your environment (CI/CD) or keep them in local `.env` (never commit secrets).

---

## 📁 Code Organization

* **Domain/Application**: `application/services/*`
  Orchestrates business logic (generate content, publish).
* **Infra**: `infra/client/*` and `infra/routes/*`
  HTTP integrations and public endpoints.
* **Config/Utils**: `config/*`, `utils/*`
  Settings, prompts, dependency providers.

This separation helps keep the **code testable** and **framework-agnostic**.

---

## ✅ Best Practices

* **Multipart for uploads** (if/when sending images to the Poster).
* **Text sanitization** before publishing (remove control chars that may break LinkedIn’s API).
* **Idempotency**: consider an `Idempotency-Key` to avoid duplicate posts.
* **Structured logging**: include a `request_id` (useful for debugging).
* **Character limit**: LinkedIn accepts ~3000 chars; truncate and move hashtags to the end.

---

## 🧷 Usage Examples

### Generate & publish

```bash
curl -X POST "http://localhost:8000/generate" -d "user_prompt=Explain SQS for beginners"
```

### Integrate with your orchestrator

Async snippet using the Responses API:

```python
from openai import AsyncOpenAI

client = AsyncOpenAI()

resp = await client.responses.create(
    model="gpt-5-nano",
    instructions=SYSTEM_PROMPT,
    input="Topic: Big-O Notation in interviews",
)
text = resp.output_text  # string; parse to JSON per your prompt contract
```

---

## 🧪 Tests

Suggested (to create):

* **Unit** tests for `ChatGPTService` and `LinkedInService` (mock HTTP clients).
* **Integration** for `/generate` (with httpx AsyncClient and FastAPI app).

---

## 🛠️ Useful scripts (suggestion)

**Makefile** (optional):

```makefile
run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -q
```

---

## 📦 Deploy

* **Docker** (minimal suggestion):

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY ./src /app/src
COPY ./.env /app/.env
RUN pip install --no-cache-dir fastapi uvicorn httpx pydantic-settings openai
CMD [ "uvicorn", "app.main:app", "--port", "8000" ]
```

* Configure env vars via your cloud provider’s secret manager (AWS/GCP/Azure).
* **Healthcheck**: serve `GET /docs` or add `GET /healthz` (recommended).

---

## 🔒 Security

* Never commit **secrets** (`OPENAI_API_KEY`, Poster tokens).
* Revoke and rotate secrets if leaked.
* Validate input (`user_prompt`) to avoid sensitive logs.

---

## 🗺️ Roadmap

* [ ] Template presets (Tutorial, Reflection, Announcement, Case).
* [ ] Publish one language only (request flag).
* [ ] Native idempotency (header + cache).
* [ ] Retries with exponential backoff and jitter.
* [ ] Structured Outputs (JSON Schema) with validation.

---

## 📄 License

See `LICENSE`.
