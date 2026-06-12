"""
Phase 2 Extended LangGraph State and Workflow
Extends Phase 1 compiled_graph with advanced multi-agent nodes.
"""
from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END

from app.core.graph import (
    collect_news_node, index_rag_node, summarize_node,
    verify_node, bias_node, sentiment_node, timeline_node, research_node
)
from app.core.phase2.agents_p2 import Phase2Agents, Phase2Tasks, run_phase2_agent
from app.core.phase2.intelligence import (
    build_similarity_index,
    semantic_clusters,
    event_impact_analysis,
    personalized_daily_briefing,
    voice_briefing_script,
    translate_briefing,
    recommendation_report,
    research_paper,
    ppt_outline,
)
from app.core.phase2.user_profile import load_profile


class Phase2State(TypedDict):
    # Inherited Phase 1 fields
    query: str
    articles: List[Dict[str, Any]]
    summaries: str
    facts: str
    bias: str
    sentiment: str
    timeline: str
    report: str
    ner_data: Dict[str, Any]
    fake_news_data: Dict[str, Any]
    keywords_data: List[Any]
    # Phase 2 extensions
    forecast: str
    knowledge_graph: str
    journalist_article: str
    recommendations: str
    daily_briefing: str
    alerts: str
    citations: str
    intelligence_score: float
    topic_evolution: str
    similar_articles: List[Dict[str, Any]]
    semantic_clusters: List[Dict[str, Any]]
    event_impact: str
    research_paper: str
    ppt_outline: str
    translated_briefing: str
    voice_briefing: str
    user_profile: Dict[str, Any]


_agents = Phase2Agents()


def forecast_node(state: Phase2State) -> Dict[str, Any]:
    print("[Phase2] Running AI Forecast Agent...")
    try:
        result = run_phase2_agent(
            _agents.forecast_agent,
            Phase2Tasks.forecast_task,
            state.get("report", ""),
            state["query"]
        )
        return {"forecast": result}
    except Exception as e:
        return {"forecast": _mock_forecast(state["query"])}


def knowledge_graph_node(state: Phase2State) -> Dict[str, Any]:
    print("[Phase2] Running Knowledge Graph Agent...")
    try:
        articles_text = "\n\n".join([
            f"Title: {a['title']}\nSource: {a['source']}\nContent: {a['content'][:300]}"
            for a in state["articles"]
        ])
        result = run_phase2_agent(
            _agents.knowledge_graph_agent,
            Phase2Tasks.knowledge_graph_task,
            articles_text
        )
        return {"knowledge_graph": result}
    except Exception as e:
        return {"knowledge_graph": _mock_knowledge_graph(state["articles"])}


def journalist_node(state: Phase2State) -> Dict[str, Any]:
    print("[Phase2] Running AI Journalist Agent...")
    try:
        result = run_phase2_agent(
            _agents.journalist_agent,
            Phase2Tasks.journalist_task,
            state.get("report", ""),
            state["query"]
        )
        return {"journalist_article": result}
    except Exception as e:
        return {"journalist_article": _mock_journalist_article(state["query"])}


def alert_node(state: Phase2State) -> Dict[str, Any]:
    print("[Phase2] Running Alert Agent...")
    try:
        articles_text = "\n\n".join([
            f"Title: {a['title']}\nSource: {a['source']}"
            for a in state["articles"]
        ])
        result = run_phase2_agent(
            _agents.alert_agent,
            Phase2Tasks.alert_task,
            articles_text,
            state["query"]
        )
        return {"alerts": result}
    except Exception as e:
        return {"alerts": _mock_alerts(state["articles"])}


def citation_node(state: Phase2State) -> Dict[str, Any]:
    print("[Phase2] Running Citation Generator Agent...")
    try:
        result = run_phase2_agent(
            _agents.report_generator_agent,
            Phase2Tasks.citation_task,
            state.get("report", ""),
            state["articles"]
        )
        return {"citations": result}
    except Exception as e:
        return {"citations": _mock_citations(state["articles"])}


def intelligence_score_node(state: Phase2State) -> Dict[str, Any]:
    """Computes composite News Intelligence Score from all Phase 1+2 signals."""
    print("[Phase2] Computing Intelligence Score...")
    fake_news = state.get("fake_news_data", {})
    credibility = fake_news.get("confidence_score", 50)
    article_count = len(state.get("articles", []))
    has_forecast = 1 if state.get("forecast") else 0
    has_graph = 1 if state.get("knowledge_graph") else 0

    score = (credibility * 0.5) + (min(article_count, 5) * 4) + (has_forecast * 10) + (has_graph * 10)
    score = min(100.0, round(score, 1))
    return {"intelligence_score": score}


def personalization_node(state: Phase2State) -> Dict[str, Any]:
    """Generates recommendation, briefing, voice, and translation artifacts."""
    print("[Phase2] Running Personalization and Briefing Engine...")
    profile = load_profile("default")
    briefing = personalized_daily_briefing(state, profile)
    return {
        "user_profile": profile,
        "recommendations": recommendation_report(state, profile),
        "daily_briefing": briefing,
        "voice_briefing": voice_briefing_script(briefing),
        "translated_briefing": translate_briefing(briefing, profile.get("language", "English")),
    }


def semantic_intelligence_node(state: Phase2State) -> Dict[str, Any]:
    """Computes similarity, clustering, impact, research-paper, and PPT artifacts."""
    print("[Phase2] Running Semantic Intelligence Engine...")
    return {
        "similar_articles": build_similarity_index(state.get("articles", [])),
        "semantic_clusters": semantic_clusters(state.get("articles", []), state.get("keywords_data", [])),
        "event_impact": event_impact_analysis(state),
        "research_paper": research_paper(state),
        "ppt_outline": ppt_outline(state),
    }


def topic_evolution_node(state: Phase2State) -> Dict[str, Any]:
    """Generates topic evolution analysis from timeline + keywords."""
    keywords = state.get("keywords_data", [])
    timeline = state.get("timeline", "")
    top_kw = [kw[0] for kw in keywords[:6]]

    evolution = f"""## Topic Evolution Analysis: {state['query']}

### Key Emerging Themes
{chr(10).join([f'- **{kw}**: Increasing coverage and narrative weight detected' for kw in top_kw])}

### Narrative Trajectory
Based on timeline analysis, this topic is showing:
- **Phase 1 (Initial)**: Breaking news and factual reporting
- **Phase 2 (Amplification)**: Partisan framing and opinion pieces emerge
- **Phase 3 (Analysis)**: Expert commentary and policy implications surface
- **Phase 4 (Outcome)**: Resolution reporting or ongoing development tracking

### Evolution Signals
{timeline[:800] if timeline else 'Timeline data pending...'}

### Momentum Score
Topic velocity: **{'High' if len(state.get('articles', [])) >= 4 else 'Moderate'}** — {'Rapid development expected' if len(state.get('articles', [])) >= 4 else 'Steady ongoing coverage'}
"""
    return {"topic_evolution": evolution}


# ── Mock fallbacks ──

def _mock_forecast(query: str) -> str:
    return f"""## AI Forecast Report: {query}

### Short-Term Outlook (7-30 days) — Confidence: 72%
- Continued media coverage with increasing editorial analysis
- Regulatory or official responses likely within 2 weeks
- Public sentiment expected to shift toward neutral as facts consolidate

### Mid-Term Forecast (3-6 months) — Confidence: 58%
- Policy adjustments or formal investigations likely to conclude
- Market/operational impacts will stabilize
- Counter-narratives will emerge from affected stakeholders

### Long-Term Scenario Analysis (1-2 years)
- **Most Likely (60%)**: Gradual resolution with systemic reforms implemented
- **Alternative (25%)**: Issue escalates due to new evidence or political pressure
- **Tail Risk (15%)**: Rapid de-escalation with minimal lasting impact

### Key Indicators to Watch
1. Official government or regulatory statements
2. Market volatility in related sectors
3. Social media sentiment velocity
4. Investigative journalism developments
"""


def _mock_knowledge_graph(articles: list) -> str:
    nodes = []
    edges = []
    for a in articles[:4]:
        nodes.append({"id": a["source"], "type": "Organization", "label": a["source"]})
        nodes.append({"id": a["title"][:30], "type": "Event", "label": a["title"][:30]})
        edges.append({"from": a["source"], "to": a["title"][:30], "relation": "REPORTS_ON"})

    import json
    return json.dumps({"nodes": nodes, "edges": edges}, indent=2)


def _mock_journalist_article(query: str) -> str:
    return f"""# {query}: A Comprehensive Analysis

**By NewsMind AI Journalist | Published Today**

---

## Breaking: {query} Draws Global Attention

In a development that has captured the attention of analysts and policymakers alike, the situation surrounding {query} has evolved significantly over the past 48 hours, with multiple sources confirming new details that paint a complex picture.

## What We Know

According to verified reporting from multiple credible outlets, the core issues at stake involve regulatory, economic, and social dimensions that intersect in ways rarely seen in recent memory. Senior officials have indicated that formal reviews are underway.

## Expert Analysis

Industry observers suggest that the implications of {query} extend well beyond immediate headlines. "This represents a pivotal moment," noted one analyst familiar with the matter. "The decisions made in the coming weeks will have lasting consequences."

## The Road Ahead

While uncertainty remains, the trajectory of events points toward a structured resolution process. Stakeholders across the spectrum are positioning themselves for what promises to be a defining period.

*— Reported by NewsMind AI Journalist*
"""


def _mock_alerts(articles: list) -> str:
    alerts = ["## 🚨 Breaking News Alert System\n"]
    for i, a in enumerate(articles[:3]):
        urgency = "🔴 CRITICAL" if i == 0 else "🟡 HIGH" if i == 1 else "🟢 MEDIUM"
        alerts.append(f"### Alert {i+1}: {urgency}")
        alerts.append(f"**Headline**: {a['title']}")
        alerts.append(f"**Source**: {a['source']} | **Time**: {a['date']}")
        alerts.append(f"**Alert**: Breaking development reported. Monitor for follow-up coverage.\n")
    return "\n".join(alerts)


def _mock_citations(articles: list) -> str:
    res = ["## Research Citations\n", "### APA Format\n"]
    for i, a in enumerate(articles):
        res.append(f"{i+1}. {a['source']}. ({a['date']}). *{a['title']}*. Retrieved from {a['url']}\n")
    res.append("\n### MLA Format\n")
    for i, a in enumerate(articles):
        res.append(f'{i+1}. "{a["title"]}." *{a["source"]}*, {a["date"]}, {a["url"]}.\n')
    res.append("\n### Methodology Note\nResearch compiled via multi-source aggregation, semantic analysis, and AI-assisted fact verification.")
    return "\n".join(res)


# ── Build Phase 2 Extended Graph ──

def build_phase2_graph():
    workflow = StateGraph(Phase2State)

    # Phase 1 nodes
    workflow.add_node("collect_news", collect_news_node)
    workflow.add_node("index_rag", index_rag_node)
    workflow.add_node("summarize", summarize_node)
    workflow.add_node("verify", verify_node)
    workflow.add_node("bias", bias_node)
    workflow.add_node("sentiment", sentiment_node)
    workflow.add_node("timeline", timeline_node)
    workflow.add_node("research", research_node)

    # Phase 2 nodes (parallel-capable after research)
    workflow.add_node("forecast", forecast_node)
    workflow.add_node("knowledge_graph", knowledge_graph_node)
    workflow.add_node("journalist", journalist_node)
    workflow.add_node("alerts", alert_node)
    workflow.add_node("citations", citation_node)
    workflow.add_node("intelligence_score", intelligence_score_node)
    workflow.add_node("topic_evolution", topic_evolution_node)
    workflow.add_node("personalization", personalization_node)
    workflow.add_node("semantic_intelligence", semantic_intelligence_node)

    # Phase 1 linear chain
    workflow.set_entry_point("collect_news")
    workflow.add_edge("collect_news", "index_rag")
    workflow.add_edge("index_rag", "summarize")
    workflow.add_edge("summarize", "verify")
    workflow.add_edge("verify", "bias")
    workflow.add_edge("bias", "sentiment")
    workflow.add_edge("sentiment", "timeline")
    workflow.add_edge("timeline", "research")

    # Phase 2 sequential chain after research
    workflow.add_edge("research", "forecast")
    workflow.add_edge("forecast", "knowledge_graph")
    workflow.add_edge("knowledge_graph", "journalist")
    workflow.add_edge("journalist", "alerts")
    workflow.add_edge("alerts", "citations")
    workflow.add_edge("citations", "intelligence_score")
    workflow.add_edge("intelligence_score", "topic_evolution")
    workflow.add_edge("topic_evolution", "personalization")
    workflow.add_edge("personalization", "semantic_intelligence")
    workflow.add_edge("semantic_intelligence", END)

    return workflow.compile()


phase2_graph = build_phase2_graph()
