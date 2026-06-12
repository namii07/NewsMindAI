"""
Deterministic Phase 2 intelligence services.

These helpers keep enterprise features available when external LLM, speech,
translation, or forecasting providers are offline.
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from typing import Any

from app.core.processors import get_source_credibility


TRANSLATION_TARGETS = {
    "English": {
        "title": "Personalized Daily Briefing",
        "summary": "This English briefing is generated from the current intelligence report.",
        "note": "For production multilingual output, connect Azure Translator, Google Translate, DeepL, or an OpenAI translation model.",
    },
    "Hindi": {
        "title": "व्यक्तिगत दैनिक समाचार ब्रीफिंग",
        "summary": "यह हिंदी ब्रीफिंग वर्तमान इंटेलिजेंस रिपोर्ट के आधार पर तैयार की गई है।",
        "note": "Production translation ke liye Azure Translator, Google Translate, DeepL, ya OpenAI model jodiye.",
    },
    "Spanish": {
        "title": "Informe diario personalizado",
        "summary": "Este informe en espanol se genera a partir del reporte de inteligencia actual.",
        "note": "Para traduccion de produccion, conecte Azure Translator, Google Translate, DeepL u OpenAI.",
    },
    "French": {
        "title": "Briefing quotidien personnalise",
        "summary": "Ce briefing francais est genere a partir du rapport de renseignement actuel.",
        "note": "Pour la traduction en production, connectez Azure Translator, Google Translate, DeepL ou OpenAI.",
    },
}


def _tokens(text: str) -> set[str]:
    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9_-]{2,}\b", text.lower())
    stop = {"the", "and", "for", "with", "that", "this", "from", "are", "was", "were", "has", "have"}
    return {w for w in words if w not in stop}


def build_similarity_index(articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return pairwise Jaccard similarity between collected articles."""
    rows = []
    tokenized = [(_tokens(f"{a.get('title', '')} {a.get('content', '')}"), a) for a in articles]
    for i, (left_tokens, left) in enumerate(tokenized):
        for right_tokens, right in tokenized[i + 1:]:
            union = left_tokens | right_tokens
            score = len(left_tokens & right_tokens) / len(union) if union else 0.0
            rows.append({
                "article_a": left.get("title", "Untitled")[:90],
                "article_b": right.get("title", "Untitled")[:90],
                "similarity": round(score * 100, 1),
                "relationship": "Near-duplicate" if score >= 0.55 else "Related" if score >= 0.22 else "Distinct angle",
            })
    return sorted(rows, key=lambda row: row["similarity"], reverse=True)


def semantic_clusters(articles: list[dict[str, Any]], keywords: list[tuple[str, int]]) -> list[dict[str, Any]]:
    """Create lightweight semantic clusters from source/title/content cues."""
    cluster_terms = {
        "Policy and Regulation": {"policy", "regulation", "government", "federal", "official", "senate", "law"},
        "Markets and Economy": {"market", "economy", "business", "growth", "jobs", "cost", "trade", "financial"},
        "Social Impact": {"public", "community", "safety", "welfare", "activists", "social", "environmental"},
        "Technology and Operations": {"data", "technical", "infrastructure", "protocols", "system", "ai", "technology"},
    }
    clusters: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for article in articles:
        text_tokens = _tokens(f"{article.get('title', '')} {article.get('content', '')}")
        scored = [(name, len(text_tokens & terms)) for name, terms in cluster_terms.items()]
        best_name, best_score = max(scored, key=lambda item: item[1])
        clusters[best_name if best_score else "General Coverage"].append(article)

    keyword_map = [kw for kw, _ in keywords[:10]]
    return [
        {
            "cluster": name,
            "article_count": len(items),
            "sources": sorted({item.get("source", "Unknown") for item in items}),
            "representative_terms": keyword_map[:5],
        }
        for name, items in sorted(clusters.items())
    ]


def event_impact_analysis(state: dict[str, Any]) -> str:
    articles = state.get("articles", [])
    fake_news = state.get("fake_news_data", {})
    avg_source_score = 0.0
    if articles:
        avg_source_score = sum(get_source_credibility(a.get("source", ""))["score"] for a in articles) / len(articles)
    conflict_count = len(fake_news.get("conflicts", []))
    reach = min(100, 35 + len(articles) * 10)
    volatility = min(100, 20 + conflict_count * 18 + (100 - avg_source_score) * 0.25)
    policy = min(100, 30 + sum(1 for kw, _ in state.get("keywords_data", []) if kw in {"policy", "regulation", "government"}) * 20)
    market = min(100, 25 + sum(1 for kw, _ in state.get("keywords_data", []) if kw in {"market", "economy", "business"}) * 20)
    overall = round((reach * 0.25) + (volatility * 0.25) + (policy * 0.25) + (market * 0.25), 1)
    return f"""## Event Impact Analysis

| Dimension | Score | Interpretation |
| :--- | ---: | :--- |
| Public Reach | {reach:.1f}/100 | Based on article volume and source breadth |
| Narrative Volatility | {volatility:.1f}/100 | Based on contradictions and credibility spread |
| Policy Sensitivity | {policy:.1f}/100 | Based on regulatory and institutional language |
| Market Sensitivity | {market:.1f}/100 | Based on business and economic language |

**Overall Event Impact Score:** {overall}/100

**Operational readout:** The topic should be monitored for follow-up reporting, stakeholder responses, and new primary-source documentation."""


def personalized_daily_briefing(state: dict[str, Any], profile: dict[str, Any]) -> str:
    name = profile.get("name", "User")
    articles = state.get("articles", [])
    headlines = "\n".join([f"- {a.get('title', 'Untitled')} ({a.get('source', 'Unknown')})" for a in articles[:5]])
    return f"""## Personalized Daily Briefing

Good morning, {name}. Here is your NewsMind briefing for {datetime.now().strftime('%B %d, %Y')}.

### Top Headlines
{headlines or '- No headlines loaded yet.'}

### Intelligence Focus
Your current research topic is **{state.get('query', 'N/A')}** with an intelligence score of **{state.get('intelligence_score', 0):.1f}/100**.

### What Changed
{state.get('topic_evolution', 'Topic evolution will appear after analysis.')[:900]}

### Recommended Next Step
Review the forecast indicators and set alerts for the top entities in the Knowledge Graph Center."""


def voice_briefing_script(briefing: str) -> str:
    clean = re.sub(r"[#*_`>|-]", "", briefing)
    clean = re.sub(r"\n{2,}", "\n", clean).strip()
    return f"""## Voice Assistant Script

{clean[:1800]}

That concludes your NewsMind briefing. Ask a follow-up question in the assistant to explore any item in more detail."""


def translate_briefing(briefing: str, target_language: str = "English") -> str:
    target = TRANSLATION_TARGETS.get(target_language, TRANSLATION_TARGETS["English"])
    excerpt = re.sub(r"[#*_`>|]", "", briefing).strip()[:900]
    return f"""## {target['title']}

{target['summary']}

### Source Briefing Excerpt
{excerpt}

### Translation Integration Note
{target['note']}"""


def recommendation_report(state: dict[str, Any], profile: dict[str, Any]) -> str:
    interests = [item.lower() for item in profile.get("interests", [])]
    keywords = [kw for kw, _ in state.get("keywords_data", [])]
    recs = []
    for kw in keywords[:6]:
        relevance = 72 + (18 if kw.lower() in interests else 0)
        recs.append((kw, min(98, relevance)))
    if not recs:
        recs = [(state.get("query", "Current topic"), 80)]
    lines = [f"- **{topic.title()}** - relevance {score}%: follow this topic for related coverage and alerts." for topic, score in recs]
    return "## Recommendation Engine\n\n" + "\n".join(lines)


def research_paper(state: dict[str, Any]) -> str:
    return f"""# Research Paper: {state.get('query', 'Untitled Topic')}

## Abstract
This paper synthesizes multi-source news coverage, fact verification, sentiment analysis, bias analysis, and forecasting signals for the selected topic.

## Methodology
NewsMind collected articles, indexed article text into a semantic vector store, extracted entities and keywords, analyzed credibility, and generated multi-agent research outputs.

## Findings
{state.get('report', 'No report generated yet.')[:1800]}

## Forecasting and Impact
{state.get('forecast', 'No forecast generated yet.')[:900]}

## Citations
{state.get('citations', 'Citations will appear after analysis.')}"""


def ppt_outline(state: dict[str, Any]) -> str:
    slides = [
        ("Executive Snapshot", state.get("report", "")[:180]),
        ("Source Landscape", f"{len(state.get('articles', []))} articles analyzed across source credibility bands."),
        ("Fact Verification", state.get("facts", "")[:180]),
        ("Forecast", state.get("forecast", "")[:180]),
        ("Knowledge Graph", "Entities and relationships are visualized in the Knowledge Graph Center."),
        ("Alerts and Actions", state.get("alerts", "")[:180]),
    ]
    return "## Auto PPT Generator Outline\n\n" + "\n".join([f"{i+1}. **{title}** - {body}" for i, (title, body) in enumerate(slides)])
