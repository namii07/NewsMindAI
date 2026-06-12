# NewsMind AI Pro Phase 2 Enterprise Architecture

## Platform Scope

NewsMind AI Pro Phase 2 extends the Phase 1 news research, RAG, fact verification, bias analysis, sentiment analysis, and dashboard workflow into an enterprise news intelligence and research platform.

Phase 2 adds:

- Knowledge Graph Generation and Visualization
- Deep Research Mode
- AI Forecasting Agent
- News Recommendation Engine
- Personalized Daily Briefing
- Voice-Based News Assistant script generation
- News Similarity Search
- Breaking News Alert Engine
- AI Journalist Agent
- Research Paper Generator
- Auto PPT Generator
- Advanced Analytics Dashboard
- Multilingual Translation integration layer
- Event Impact Analysis
- News Intelligence Score
- Topic Evolution Tracking
- Historical Event Linking-ready data model
- Semantic News Clustering
- User Profile Personalization
- Research Citation Generator

## Folder Structure

```text
NewsMind/
|-- main.py
|-- requirements.txt
|-- app/
|   |-- config.py
|   |-- core/
|   |   |-- agents.py
|   |   |-- graph.py
|   |   |-- processors.py
|   |   |-- rag.py
|   |   |-- search.py
|   |   |-- phase2/
|   |   |   |-- agents_p2.py
|   |   |   |-- analytics.py
|   |   |   |-- graph_p2.py
|   |   |   |-- intelligence.py
|   |   |   |-- knowledge_graph.py
|   |   |   |-- user_profile.py
|   |-- exports/
|   |   |-- exporter.py
|   |-- ui/
|   |   |-- dashboard.py
|   |   |-- dashboard_p2.py
|   |   |-- theme.py
|   |   |-- theme_p2.py
|-- docs/
|   |-- PHASE2_ENTERPRISE_ARCHITECTURE.md
|-- faiss_db/
|-- exports/
```

## Runtime Architecture

```mermaid
flowchart LR
    UI[Gradio Enterprise UI] --> LG[LangGraph Phase 2 Workflow]
    LG --> Search[News Collection]
    Search --> RAG[FAISS RAG Index]
    RAG --> P1[Phase 1 Agents]
    P1 --> Report[Unified Intelligence Report]
    Report --> Forecast[Forecast Agent]
    Forecast --> KG[Knowledge Graph Agent]
    KG --> Journalist[AI Journalist Agent]
    Journalist --> Alerts[Alert Agent]
    Alerts --> Citations[Report/Citation Agent]
    Citations --> Score[Intelligence Score]
    Score --> Personalization[Recommendation and Briefing Engine]
    Personalization --> Semantic[Similarity, Clustering, Impact, Paper, PPT]
    Semantic --> UI
    UI --> Export[PDF/DOCX/PPTX/CSV Export Engine]
```

## Agent Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant LangGraph
    participant CrewAI
    participant RAG
    participant Export

    User->>UI: Submit research query
    UI->>LangGraph: Invoke phase2_graph
    LangGraph->>RAG: Index collected article corpus
    LangGraph->>CrewAI: Summarizer, verifier, bias, sentiment, timeline agents
    CrewAI-->>LangGraph: Phase 1 intelligence outputs
    LangGraph->>CrewAI: Forecast, KG, journalist, alert, citation agents
    CrewAI-->>LangGraph: Phase 2 agent outputs
    LangGraph->>LangGraph: Score, cluster, similar-news, impact, briefing, paper, PPT
    LangGraph-->>UI: Complete enterprise state
    User->>UI: Export report
    UI->>Export: Generate PDF/DOCX/PPTX/CSV
```

## Database Design

The current implementation stores vectors in FAISS and user profiles as JSON. For enterprise deployment, use PostgreSQL plus a graph database such as Neo4j or PostgreSQL Apache AGE.

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    display_name TEXT NOT NULL,
    language TEXT DEFAULT 'English',
    briefing_time TIME DEFAULT '08:00',
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE user_preferences (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    preference_type TEXT NOT NULL,
    preference_value TEXT NOT NULL,
    weight NUMERIC DEFAULT 1.0
);

CREATE TABLE articles (
    id UUID PRIMARY KEY,
    title TEXT NOT NULL,
    source TEXT NOT NULL,
    url TEXT UNIQUE,
    published_at TIMESTAMPTZ,
    content TEXT,
    credibility_score NUMERIC,
    collected_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE research_runs (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    query TEXT NOT NULL,
    report_markdown TEXT,
    intelligence_score NUMERIC,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE research_run_articles (
    research_run_id UUID REFERENCES research_runs(id),
    article_id UUID REFERENCES articles(id),
    relevance_score NUMERIC,
    PRIMARY KEY (research_run_id, article_id)
);

CREATE TABLE entities (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    canonical_name TEXT,
    UNIQUE (name, entity_type)
);

CREATE TABLE entity_relationships (
    id UUID PRIMARY KEY,
    from_entity_id UUID REFERENCES entities(id),
    to_entity_id UUID REFERENCES entities(id),
    relationship_type TEXT NOT NULL,
    confidence NUMERIC DEFAULT 0.75,
    evidence_article_id UUID REFERENCES articles(id),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE alerts (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    query TEXT,
    severity TEXT CHECK (severity IN ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW')),
    message TEXT NOT NULL,
    acknowledged BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE exports (
    id UUID PRIMARY KEY,
    research_run_id UUID REFERENCES research_runs(id),
    export_type TEXT CHECK (export_type IN ('PDF', 'DOCX', 'PPTX', 'CSV')),
    file_path TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);
```

## API Integrations

Recommended production integrations:

- News: Google News RSS, GDELT, NewsAPI, MediaStack, RSS feeds from trusted publishers
- LLM: OpenAI, Azure OpenAI, local Ollama fallback
- Embeddings: OpenAI text-embedding models or local sentence-transformers
- Translation: Azure Translator, Google Cloud Translation, DeepL, or OpenAI translation prompts
- Voice: Azure Speech, Google Cloud Text-to-Speech, ElevenLabs, or OpenAI speech APIs
- Graph: Neo4j, Memgraph, ArangoDB, or PostgreSQL Apache AGE
- Storage: S3/Azure Blob/GCS for exports and report artifacts
- Monitoring: Prometheus, Grafana, OpenTelemetry, Sentry

## Deployment

Local:

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Environment variables:

```text
OPENAI_API_KEY=...
OPENAI_MODEL_NAME=gpt-4o-mini
USE_LOCAL_EMBEDDINGS=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL_NAME=llama3
HOST=127.0.0.1
PORT=7860
```

Container deployment:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 7860
CMD ["python", "main.py"]
```

Enterprise production path:

1. Put Gradio behind Nginx or an internal API gateway.
2. Store profiles, runs, articles, alerts, and exports in PostgreSQL.
3. Move FAISS to a managed vector database or persistent volume.
4. Add scheduled collectors for monitored topics.
5. Use a queue such as Celery/RQ for long research jobs and report exports.
6. Add RBAC, audit logs, encryption at rest, and secret management.
7. Add observability around collection failures, LLM latency, export generation, and alert delivery.

## Current Implementation Notes

- `main.py` launches the Phase 2 enterprise dashboard.
- `app/core/phase2/graph_p2.py` extends the Phase 1 LangGraph workflow.
- `app/core/phase2/agents_p2.py` defines the new CrewAI agents.
- `app/core/phase2/intelligence.py` provides deterministic enterprise intelligence functions for offline resilience.
- `app/ui/dashboard_p2.py` exposes enterprise centers and export actions.
- `app/exports/exporter.py` generates PDF, DOCX, PPTX, and CSV artifacts.
