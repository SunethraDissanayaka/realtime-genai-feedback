# Detailed Execution Guide

## Phase 0 — Prerequisites
Install:
- Python 3.12
- Git
- VS Code
- Azure CLI
- Azure Functions Core Tools (for local Function testing, optional)
- Docker Desktop (optional but recommended)
- An Azure subscription
- A GitHub account

## Phase 1 — Create the GitHub Repository
1. Create a **public** GitHub repository named `realtime-genai-feedback-azure`.
2. Extract this starter repository.
3. Run:

```bash
git init
git add .
git commit -m "Initial MSc cloud AI application"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/realtime-genai-feedback-azure.git
git push -u origin main
```

Do not commit `.env`.

## Phase 2 — Local Python Environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-data.txt
Copy-Item .env.example .env
```

## Phase 3 — Azure Resource Group
In Azure Portal:
1. Search **Resource groups**.
2. Create.
3. Name: `rg-msc-genai-feedback-dev`.
4. Choose a region where your required Azure OpenAI/Foundry model deployments are available.
5. Put assignment resources in this group whenever possible.

Suggested naming:
- Storage: `stmscfeedback<unique>`
- Event Hubs namespace: `evhns-msc-feedback-<unique>`
- Event hub: `feedback-events`
- Search: `srch-msc-feedback-<unique>`
- OpenAI/Foundry: `aoai-msc-feedback-<unique>`
- Function: `func-msc-feedback-<unique>`
- App Service Plan: `asp-msc-feedback`
- Web App: `app-msc-feedback-<unique>`
- Key Vault: `kv-msc-feedback-<unique>`

## Phase 4 — Blob Storage
1. Create a **Storage account** in the resource group.
2. Use a general-purpose v2 account.
3. Create Blob containers:
   - `raw-feedback`
   - `processed-feedback`
4. For the first working prototype, copy the storage connection string.
5. Add it to `.env` locally as `AZURE_STORAGE_CONNECTION_STRING`.

Do not put the connection string in GitHub.

## Phase 5 — Azure Event Hubs
1. Create an **Event Hubs Namespace**.
2. Inside it create event hub `feedback-events`.
3. Create a shared access policy with Send/Listen for the prototype, or separate least-privilege
   sender and listener policies.
4. Copy the Event Hub connection string.
5. Add:
   - `EVENT_HUB_CONNECTION`
   - `EVENT_HUB_NAME=feedback-events`

Test publishing later with `scripts/replay_events.py`.

## Phase 6 — Azure OpenAI / Microsoft Foundry
1. Create a supported Azure OpenAI / Foundry resource.
2. Deploy:
   - one chat-capable model (example deployment name `gpt-4.1-mini`)
   - one embedding model (example `text-embedding-3-small`)
3. Record the resource endpoint and API key.
4. Add to `.env`:
   - `AZURE_OPENAI_ENDPOINT`
   - `AZURE_OPENAI_API_KEY`
   - `AZURE_OPENAI_CHAT_DEPLOYMENT`
   - `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`
   - `EMBEDDING_DIMENSIONS=1536`

The deployment name is what your code sends as the `model` value.

## Phase 7 — Azure AI Search
1. Create an **Azure AI Search** service.
2. For a small assignment dataset, select a low-cost tier that supports your intended index.
3. Copy:
   - Search endpoint
   - Admin key
4. Add to `.env`:
   - `AZURE_SEARCH_ENDPOINT`
   - `AZURE_SEARCH_KEY`
   - `AZURE_SEARCH_INDEX=feedback-index`

Create the vector index:

```bash
python scripts/create_search_index.py
```

Expected output:

```text
Search index ready: feedback-index
```

## Phase 8 — Create the Azure Function App
1. Create **Function App**.
2. Runtime: Python.
3. Use a supported serverless/consumption-style plan available in your region.
4. Enable Application Insights.
5. In Function App > Settings > Environment variables / Configuration, add:

```text
EVENT_HUB_CONNECTION
EVENT_HUB_NAME
AZURE_STORAGE_CONNECTION_STRING
RAW_CONTAINER
PROCESSED_CONTAINER
AZURE_OPENAI_ENDPOINT
AZURE_OPENAI_API_KEY
AZURE_OPENAI_CHAT_DEPLOYMENT
AZURE_OPENAI_EMBEDDING_DEPLOYMENT
EMBEDDING_DIMENSIONS
AZURE_SEARCH_ENDPOINT
AZURE_SEARCH_KEY
AZURE_SEARCH_INDEX
```

6. Set:
   - `RAW_CONTAINER=raw-feedback`
   - `PROCESSED_CONTAINER=processed-feedback`
   - `AZURE_SEARCH_INDEX=feedback-index`
   - `EMBEDDING_DIMENSIONS=1536`

The Function implementation is `functions/function_app.py`.

## Phase 9 — First End-to-End Test
Use the included small CSV first:

```bash
python scripts/replay_events.py --file sample_data/sample_reviews.csv --limit 8 --delay 0.5
```

Then verify in Azure:
1. Function invocation appears.
2. `raw-feedback` contains JSON.
3. `processed-feedback` contains enriched JSON.
4. Azure AI Search index contains documents.

Only after this works, move to the public dataset.

## Phase 10 — Public Dataset
Download a manageable subset:

```bash
python scripts/download_sample.py
```

Default size: 500 usable reviews.

Replay:

```bash
python scripts/replay_events.py \
  --file sample_data/amazon_reviews_sample.csv \
  --limit 500 \
  --delay 0.1
```

If you are on Windows PowerShell, put the command on one line or use PowerShell continuation.

## Phase 11 — Run Streamlit Locally

```bash
streamlit run app.py
```

Test all three tabs:
1. Ask the feedback
2. Explore indexed feedback
3. Send live feedback

Important acceptance test:
- Submit a new feedback event.
- Confirm the Function executes.
- Confirm the JSON appears in Blob.
- Confirm the same feedback becomes searchable.
- Ask a question for which the new feedback is relevant.

## Phase 12 — Evaluate the AI
Create a larger `evaluation/questions.csv` with around 20-30 business questions.

Run:

```bash
python evaluation/evaluate_rag.py
```

Record:
- mean relevance
- mean groundedness
- mean latency
- retrieved document count

For stronger MSc analysis:
1. Manually label which reviews are relevant for each question.
2. Compute Precision@K.
3. Compare Top-K 3, 5, and 10.
4. Compare RAG with a non-RAG LLM baseline.
5. Discuss failure cases.

## Phase 13 — Create Azure App Service
1. Create **App Service Plan**.
2. Create **Web App**:
   - Publish: Code
   - Runtime: Python
   - OS: Linux
3. Enable Application Insights if available.
4. Add the application settings from `.env.example`.
5. Configure Startup Command as:

```bash
python -m streamlit run app.py --server.port 8000 --server.address 0.0.0.0
```

The repository also includes `startup.sh` with this command.

## Phase 14 — GitHub Actions Deployment
### Web App
1. Download the App Service publish profile.
2. In GitHub:
   Settings > Secrets and variables > Actions > New repository secret.
3. Add:
   `AZURE_WEBAPP_PUBLISH_PROFILE`
4. Edit `.github/workflows/deploy-webapp.yml`.
5. Replace `YOUR_APP_SERVICE_NAME`.

### Function
1. Download the Function App publish profile.
2. Add GitHub secret:
   `AZURE_FUNCTIONAPP_PUBLISH_PROFILE`
3. Edit `.github/workflows/deploy-function.yml`.
4. Replace `YOUR_FUNCTION_APP_NAME`.

Push:

```bash
git add .
git commit -m "Configure Azure deployment"
git push
```

Check the GitHub **Actions** tab.

## Phase 15 — Security Hardening
After the basic system works:
1. Create Azure Key Vault.
2. Put sensitive keys/connection strings in Key Vault.
3. Enable Managed Identity on App Service and Function App.
4. Grant least-privilege access.
5. Use Key Vault references in App Service/Function configuration.
6. Do not store secrets in GitHub or code.
7. If time permits, replace publish-profile authentication with GitHub OIDC.

Clearly document which hardening items you implemented and which remain future work.

## Phase 16 — Monitoring
Capture evidence from:
- Event Hubs metrics
- Function executions
- Blob files
- Search index document count
- App Service log stream
- Application Insights failures and latency

This proves the cloud architecture is actually functioning.

## Phase 17 — Docker Test

```bash
docker build -t realtime-genai-feedback .
docker run --env-file .env -p 8000:8000 realtime-genai-feedback
```

Open `http://localhost:8000`.

Docker is a portability/fallback deliverable; App Service is still the primary cloud deployment.

## Phase 18 — Final Demonstration
Recommended 8-10 minute demo:
1. Problem and architecture.
2. Azure Resource Group.
3. GitHub repository and Actions.
4. Streamlit deployed URL.
5. Publish a live review.
6. Event Hubs metric.
7. Function invocation.
8. Raw and processed Blob.
9. Searchable indexed record.
10. RAG question + evidence.
11. Evaluation metrics.
12. Application Insights.
13. Responsible AI/security controls.

## Final Submission Checklist
- [ ] Public GitHub repository
- [ ] Complete source code
- [ ] `requirements.txt`
- [ ] `.env.example`
- [ ] GitHub Actions workflows
- [ ] Comprehensive `README.md`
- [ ] Dockerfile
- [ ] Working Azure App Service URL
- [ ] Working Function App
- [ ] Event Hubs demonstrated
- [ ] Raw and processed Blob data demonstrated
- [ ] Azure AI Search index demonstrated
- [ ] RAG answer with evidence demonstrated
- [ ] Evaluation results included
- [ ] Architecture diagram included
- [ ] Screenshots/log evidence included
- [ ] Secrets not committed
