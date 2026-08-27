# Selected Assignment Scope

## Project Title
**Real-Time Customer Feedback Intelligence & Generative AI Assistant on Microsoft Azure**

## Problem
Customer feedback is unstructured, arrives continuously, and is expensive to analyse manually.
Managers need timely identification of complaints and a reliable way to ask questions over actual
feedback without receiving unsupported LLM answers.

## Selected AI Use Case
Generative AI + Natural Language Processing + AI-powered Question Answering.

## End-to-End Functional Scope
1. Read a public customer-review dataset or accept live feedback from the Streamlit UI.
2. Publish each feedback record to Azure Event Hubs.
3. Trigger an Azure Function for each incoming event.
4. Persist the original JSON to an Azure Blob raw container.
5. Use an Azure-hosted LLM to classify sentiment, topic, and create a short summary.
6. Persist enriched JSON to a processed Blob container.
7. Generate a vector embedding for the review.
8. Upsert the review + embedding into Azure AI Search.
9. Let users ask natural-language business questions in Streamlit.
10. Retrieve relevant reviews using hybrid keyword + vector search.
11. Generate an evidence-grounded answer using RAG.
12. Display the retrieved evidence for verification.
13. Allow users to submit new live feedback from the web interface.
14. Evaluate relevance, groundedness, retrieval quality, and latency.
15. Deploy the application to Azure App Service.
16. Deploy the event processor to Azure Functions.
17. Maintain source and CI/CD in public GitHub.
18. Monitor execution through Application Insights.

## Cloud Platform
Microsoft Azure.

## Version Control and CI/CD
GitHub + GitHub Actions.

## User Interface
Streamlit web application.

## Azure Resources
Required/core:
- Resource Group
- Event Hubs Namespace
- Event Hub
- Storage Account / Blob Storage
- Azure Function App
- Azure OpenAI / Microsoft Foundry model deployments
- Azure AI Search
- App Service Plan
- Azure App Service

Recommended supporting resources:
- Application Insights
- Log Analytics Workspace
- Key Vault

## Dataset
Recommended: McAuley-Lab/Amazon-Reviews-2023, `raw_review_All_Beauty`.
Use a small streamed subset (for example 500-5,000 reviews) for the assignment.

## AI Methods
- Generative AI
- Prompt-based sentiment/topic extraction
- Text embeddings
- Vector similarity search
- Hybrid retrieval
- Retrieval-Augmented Generation
- Evidence citation / abstention prompting
- LLM-as-judge evaluation plus manual error analysis

## MSc-Level Evaluation
Recommended research-style comparisons:
- RAG vs non-RAG baseline
- Top-K = 3 vs 5 vs 10
- Groundedness
- Answer relevance
- Retrieval Precision@K on a manually labelled question set
- End-to-end latency
- Event-to-searchable processing delay
- Error analysis for sparse/contradictory feedback
