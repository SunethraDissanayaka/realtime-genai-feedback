# Real-Time Customer Feedback Intelligence & Generative AI Assistant

## 1. Problem Statement

Organizations receive large volumes of unstructured customer feedback through reviews,
support channels, surveys, and digital platforms. Manual analysis is slow and managers
can miss emerging product/service issues. A standard chatbot can also hallucinate if it
answers without grounding in actual feedback.

This project implements a real-time feedback intelligence platform that ingests feedback
as events, processes and stores it in Azure, enriches it using Generative AI, indexes it
for hybrid/vector retrieval, and lets decision makers ask natural-language questions whose
answers are grounded in retrieved evidence.

## 2. Use Case

Primary users:
- Customer experience teams
- Product managers
- Service operations teams
- Business analysts

Main scenarios:
1. Stream or replay incoming customer reviews.
2. Automatically identify sentiment and issue topic.
3. Persist raw and processed evidence for auditability.
4. Retrieve semantically relevant feedback.
5. Generate grounded analytical answers using RAG.
6. Draft a safe customer-service response.
7. Inspect retrieved evidence and recent feedback in a Streamlit web application.

## 3. Solution Overview

Pipeline:

```mermaid
flowchart LR
    A[Amazon Reviews 2023 / Live Feedback] --> B[Azure Event Hubs]
    B --> C[Azure Function Event Trigger]
    C --> D[Raw Blob Container]
    C --> E[Azure OpenAI Enrichment]
    E --> F[Processed Blob Container]
    E --> G[Azure OpenAI Embeddings]
    G --> H[Azure AI Search Vector Index]
    I[Streamlit on Azure App Service] --> H
    I --> J[Azure OpenAI Chat Model]
    H --> J
    J --> I
    I --> B
    K[Application Insights] -. telemetry .-> C
    K -. telemetry .-> I
```

**Solution Overview**

The proposed Real-Time Customer Feedback Intelligence & Generative AI Assistant addresses the challenges of manually analyzing large volumes of unstructured customer feedback by providing an automated, real-time, AI-powered solution.

Real-Time Feedback Collection**
    -Customers can submit feedback through the Streamlit web application.
    -New feedback is sent to Azure Event Hubs for real-time event ingestion.
Automated Feedback Processing
    -Azure Functions automatically processes each incoming feedback event.
    -This removes the need for manual processing and supports an event-driven architecture.
Raw Data Storage
    -Original customer feedback is stored in the raw-feedback Azure Blob Storage container.
    -This preserves the original data for traceability and future analysis.
AI-Based Feedback Enrichment
    -GPT-4.1-mini analyzes the customer feedback.
    -The system automatically identifies:
    -Customer sentiment
        -Main topic
        -Feedback summary
    -Enriched feedback is stored in the processed-feedback Blob Storage container.
Embedding Generation
    -The text-embedding-3-small model converts customer feedback into numerical vector embeddings.
    -These embeddings capture the semantic meaning of the feedback.
Intelligent Search
    -Processed feedback and embeddings are indexed in Azure AI Search.
    -The system uses hybrid search, combining keyword search and vector similarity search.
    -This enables the application to retrieve feedback based on meaning and context rather than only exact keywords.
Retrieval-Augmented Generation (RAG)
    -When a user asks a question, the system retrieves the most relevant customer feedback from Azure AI Search.
    -Retrieved feedback is provided to GPT-4.1-mini as supporting context.
    -The model generates an answer based on the retrieved evidence.
    -This helps reduce unsupported or hallucinated answers.
Interactive User Interface
    -The Streamlit application provides three main functions:
    -Ask the Feedback – Ask natural-language questions and receive grounded AI-generated answers.
    -Explore Indexed Feedback – Search and inspect feedback stored in the AI Search index.
    -Send Live Feedback – Submit new feedback into the real-time processing pipeline.
Cloud Deployment
    -The Streamlit application is hosted using Azure App Service.
    -The event-processing component runs using Azure Functions.
    -Other Azure services, including Event Hubs, Blob Storage, Azure AI Search, and Azure OpenAI, are integrated into the solution.
Monitoring
    -Azure Application Insights is used to monitor application execution, failures, and other operational information.
CI/CD and Version Control
    -Source code is maintained in GitHub.
    -GitHub Actions supports automated deployment to Azure, providing a CI/CD workflow for the application.

## 4. Dataset

Recommended dataset: **McAuley-Lab/Amazon-Reviews-2023**, using a small streamed sample
from the `raw_review_All_Beauty` configuration. The repository also includes a tiny synthetic
CSV so the system can be tested without downloading public data.

The academic experiment should use only a manageable sample, such as 500-5,000 records,
rather than the complete dataset.

## 5. AI/ML Approach

### 5.1 LLM enrichment
Each new review is classified into:
- sentiment: positive / neutral / negative
- topic: quality / delivery / price / packaging / service / usability / other
- short summary

### 5.2 Vector embeddings
The review text is converted into an embedding using an Azure OpenAI embedding deployment.

### 5.3 Retrieval-Augmented Generation
At question time:
1. Embed the user's question.
2. Run hybrid retrieval in Azure AI Search using keyword text + vector similarity.
3. Select top-K feedback records.
4. Construct a context block with evidence labels.
5. Ask the chat model to answer only from the supplied evidence.
6. Show the evidence beside the generated answer.

This reduces unsupported generation and provides traceability.

## 5.4 Models, Techniques, Libraries and Frameworks used
1. Generative AI Model - GPT-4.1-mini - Generates feedback enrichment such as sentiment, topic and summary, and produces grounded answers to user questions
2. Embedding Model - text-embedding-3-small - Converts customer feedback and user questions into vector embeddings for semantic similarity search. 
3. Generative AI Technique - Retrieval-Augmented Generation (RAG) - Retrieves relevant customer feedback from Azure AI Search and provides it as evidence to the LLM before generating an answer
4. Search Technique - Hybrid Search - Combines keyword search and vector similarity search to retrieve relevant feedback
5. NLP Techniques - Sentiment Analysis, Topic Identification, Summarization - Converts unstructured customer reviews into structured and useful insights.
5. Vector Search - HNSW Vector Index - Enables efficient similarity search over feedback embeddings in Azure AI Search.
6. Event-Driven Processing - Event-based / asynchronous architecture - Customer feedback is sent through Azure Event Hubs and automatically processed by an Event Hub-triggered Azure Function
7. Framework - Streamlit - Provides the interactive web interface for submitting feedback and asking natural-language questions.
8. Serverless Framework - Azure Functions – Python v2 programming model - Processes incoming feedback events and performs enrichment, storage, embedding generation, and indexing
9. LLM SDK - OpenAI Python SDK - Communicates with the GPT-4.1-mini and text-embedding-3-small deployments hosted on Azure.
10. Search Library - azure-search-documents - Connects the Python application to Azure AI Search for indexing and hybrid/vector retrieval
11. Event Streaming Library - `azure-eventhub` - Publishes customer feedback from the application to Azure Event Hubs.
12. Storage Library - azure-storage-blob`- Stores raw and AI-processed customer feedback as JSON in Azure Blob Storage.
13. Configuration - `python-dotenv`- Loads environment variables during local development.                     
14. Data Processing - Pandas - Handles tabular customer review data and sample datasets.        
15. Dataset Library - Hugging Face `datasets`- Used during dataset preparation to obtain sample customer-review data
16. Cloud Platform - Microsoft Azure - Provides the cloud infrastructure for the complete solution.
17. Monitoring - Azure Application Insights - Supports application monitoring, request tracking, failures, and diagnostics.

## 6. Application Architecture

Azure resources:
- Resource Group
- Azure Event Hubs namespace + event hub
- Azure Storage Account
  - `raw-feedback`
  - `processed-feedback`
- Azure Function App
- Azure OpenAI / Microsoft Foundry model deployments
  - chat model, e.g. `gpt-4.1-mini`
  - embedding model, e.g. `text-embedding-3-small`
- Azure AI Search
- Azure App Service (Linux/Python)
- Application Insights / Log Analytics
- Azure Key Vault (recommended)
- GitHub repository + GitHub Actions

## 7. Technology Stack

- Python 3.12
- Streamlit
- Azure Event Hubs
- Azure Functions
- Azure Blob Storage
- Azure AI Search
- Azure OpenAI
- Azure App Service
- Application Insights
- GitHub + GitHub Actions


## 8. Repository Structure

```text
.
├── app.py
├── src/
│   ├── clients.py
│   ├── eventhub.py
│   ├── rag.py
│   └── settings.py
├── functions/
│   ├── function_app.py
│   ├── host.json
│   └── requirements.txt
├── scripts/
│   ├── create_search_index.py
│   ├── download_sample.py
│   └── replay_events.py
├── evaluation/
│   ├── evaluate_rag.py
│   └── questions.csv
├── sample_data/
│   └── sample_reviews.csv
├── .github/workflows/
│   ├── deploy-webapp.yml
│   └── deploy-function.yml
├── .env.example
├── requirements.txt
├── startup.sh
└── Dockerfile
```

## 9. Local Setup Instructions

### 9.1 Clone and create environment

```bash
git clone https://github.com/SunethraDissanayaka/realtime-genai-feedback
cd realtime-genai-feedback

python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```


Install:

```bash
pip install -r requirements.txt
pip install datasets
```

Copy configuration:

```bash
copy .env.example .env
```

Fill in Azure settings in `.env`.

### 9.2 Create Azure AI Search index

```bash
python scripts/create_search_index.py
```

### 9.3 Prepare data

Option A: use included test data:

```bash
python scripts/replay_events.py --file sample_data/sample_reviews.csv --limit 8
```

Option B: create an academic sample from Amazon Reviews 2023:

```bash
python scripts/download_sample.py
python scripts/replay_events.py --file sample_data/amazon_reviews_sample.csv --limit 500
```

### 9.4 Run web application

```bash
streamlit run app.py
```

## 10. Cloud Deployment

### 10.1 Resource group
Create one dedicated resource group, for example:

`rg-msc-genai-feedback-dev`

Keep all assignment resources inside it for clear governance and easy cleanup.

### 10.2 Event Hubs
Create:
- namespace: `evhns-feedbackai-<unique>`
- event hub: `feedback-events`

Create a consumer group for the Function App if you want to isolate the processor.

### 10.3 Storage
Create a General Purpose v2 storage account and Blob containers:
- `raw-feedback`
- `processed-feedback`

### 10.4 Azure OpenAI
Deploy one supported chat model and one embedding model. Record:
- endpoint
- chat deployment name
- embedding deployment name

### 10.5 Azure AI Search
Create a small Search service. Then execute:

```bash
python scripts/create_search_index.py
```

### 10.6 Azure Function
Create a Python Function App and add its application settings:
- `EVENT_HUB_CONNECTION`
- `EVENT_HUB_NAME`
- `AZURE_STORAGE_CONNECTION_STRING`
- `RAW_CONTAINER`
- `PROCESSED_CONTAINER`
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_CHAT_DEPLOYMENT`
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`
- `EMBEDDING_DIMENSIONS`
- `AZURE_SEARCH_ENDPOINT`
- `AZURE_SEARCH_KEY`
- `AZURE_SEARCH_INDEX`

Deploy the `functions/` folder using the supplied GitHub Actions workflow.

### 10.7 Azure App Service
Create a Linux Python App Service and set the startup command to:

```bash
startup.sh
```

Add application settings corresponding to `.env.example`.

The startup script runs:

```bash
python -m streamlit run app.py --server.port 8000 --server.address 0.0.0.0
```

### 10.8 GitHub Actions
In GitHub repository settings, add:
- `AZURE_WEBAPP_PUBLISH_PROFILE`
- `AZURE_FUNCTIONAPP_PUBLISH_PROFILE`

Then replace:
- `YOUR_APP_SERVICE_NAME`
- `YOUR_FUNCTION_APP_NAME`

inside the two workflow files.

Pushing to `main` deploys changed components.

## 11. Web Application Usage

The deployed Streamlit application provides three views:

1. **Ask the feedback**
   - Enter a business question.
   - The app retrieves top-K evidence and generates a grounded answer.
   - Retrieved records are visible for verification.

2. **Explore indexed feedback**
   - View recently indexed records.
   - Inspect sentiment distribution.

3. **Send live feedback**
   - Submit a review from the UI.
   - The event is published to Azure Event Hubs.
   - The Azure Function processes it asynchronously.
   - Refresh/search after processing to see it in the index.

## 12. Evaluation

Run:

```bash
python evaluation/evaluate_rag.py
```

Report:
- mean answer relevance
- mean groundedness
- mean end-to-end latency
- retrieval evidence count
- manual error analysis

For a stronger dissertation-style analysis, create 20-30 questions and manually annotate
whether retrieved reviews are relevant. Report Precision@K in addition to the automated
LLM-as-judge scores.

## 13. Security and Responsible AI

Recommended controls:
- Do not commit keys or connection strings.
- Use `.env` only for local development.
- Store production secrets in Azure Key Vault or App Service Key Vault references.
- Prefer Managed Identity/RBAC where supported.
- Grant least-privilege roles.
- Treat generated answers as decision support.
- Display retrieved evidence.
- Instruct the model to abstain when evidence is insufficient.
- Avoid sending direct personal identifiers from public datasets into prompts.
- Log operational failures and latency, not sensitive prompt content unless explicitly required.

## 14. Monitoring

Use Application Insights to capture:
- Function executions/failures
- dependency failures
- request latency
- exception traces
- App Service health

## 15. Docker Instructions

Build:

```bash
docker build -t realtime-genai-feedback .
```

Run:

```bash
docker run --env-file .env -p 8000:8000 realtime-genai-feedback
```

Open:

`http://localhost:8000`

Docker is included for reproducibility and as a deployment fallback.

