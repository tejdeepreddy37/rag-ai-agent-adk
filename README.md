# RAG AI Agent (Google Cloud Gen AI Cohort - Track 1)

## Tech Stack

- Python 3.11
- Streamlit
- Google GenAI SDK
- Google ADK (dependency)
- Docker
- Google Cloud Run

---

## Project Structure

.
├── app.py
├── agent.py
├── config.py
├── logger.py
├── prompts.py
├── rag.py
├── knowledge_base.txt
├── requirements.txt
├── Dockerfile
├── .dockerignore
└── README.md

---

## Local Setup

Create virtual environment

python3 -m venv venv

Activate

macOS/Linux

source venv/bin/activate

Install dependencies

pip install -r requirements.txt

---

## Environment Variable (Recommended)

export GEMINI_API_KEY="YOUR_API_KEY"

or create a .env file if using local tooling.

---

## Run Locally

streamlit run app.py

Application:

http://localhost:8501

---

## Build Docker Image

docker build -t rag-ai-agent .

---

## Run Docker

docker run \
-p 8080:8080 \
-e GEMINI_API_KEY=YOUR_API_KEY \
rag-ai-agent

---

## Cloud Run Deployment

Build

gcloud builds submit --tag gcr.io/PROJECT_ID/rag-ai-agent

Deploy

gcloud run deploy rag-ai-agent \
--image gcr.io/PROJECT_ID/rag-ai-agent \
--platform managed \
--allow-unauthenticated \
--region us-central1 \
--set-env-vars GEMINI_API_KEY=YOUR_API_KEY

---

## Production Recommendations

- Store Gemini API Key in Secret Manager.
- Keep the knowledge base updated.
- Monitor logs using Cloud Logging.
- Limit prompt and history size.
- Enable IAM where required.

