from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END

from app.core.search import collect_news_articles
from app.core.rag import RAGPipeline
from app.core.processors import extract_keywords, extract_named_entities, run_fake_news_analyzer
from app.core.agents import NewsMindAgents, NewsMindTasks
from crewai import Crew

# Define the Graph State
class NewsMindState(TypedDict):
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

# Initialize Agents and Tasks helper
agents_helper = NewsMindAgents()

# ── Graph Node Functions ──

def collect_news_node(state: NewsMindState) -> Dict[str, Any]:
    query = state["query"]
    print(f"[Graph] Starting News Collection for query: '{query}'")
    articles = collect_news_articles(query, max_articles=5)
    return {"articles": articles}

def index_rag_node(state: NewsMindState) -> Dict[str, Any]:
    articles = state["articles"]
    print(f"[Graph] Indexing {len(articles)} articles in FAISS...")
    
    # 1. Run RAG Indexing
    rag = RAGPipeline()
    rag.index_articles(articles)
    
    # 2. Extract heuristics and run analytics
    full_text = "\n\n".join([a["content"] for a in articles])
    keywords = extract_keywords(full_text, top_n=12)
    entities = extract_named_entities(full_text, top_n=8)
    fake_news = run_fake_news_analyzer(articles)
    
    return {
        "keywords_data": keywords,
        "ner_data": entities,
        "fake_news_data": fake_news
    }

def summarize_node(state: NewsMindState) -> Dict[str, Any]:
    print("[Graph] Running Summarization Agent...")
    try:
        articles = state["articles"]
        articles_text = "\n\n".join([f"Source: {a['source']}\nTitle: {a['title']}\nContent: {a['content']}" for a in articles])
        
        summarizer = agents_helper.summarizer_agent()
        task = NewsMindTasks.summarization_task(summarizer, articles_text)
        
        crew = Crew(agents=[summarizer], tasks=[task], verbose=True)
        result = crew.kickoff()
        return {"summaries": str(result)}
    except Exception as e:
        print(f"[Graph Warning] Summarization Agent failed: {e}. Falling back to Smart Mock.")
        from app.core.processors import get_mock_summaries
        return {"summaries": get_mock_summaries(state["articles"])}

def verify_node(state: NewsMindState) -> Dict[str, Any]:
    print("[Graph] Running Fact Verification Agent...")
    try:
        articles = state["articles"]
        articles_text = "\n\n".join([f"Source: {a['source']}\nTitle: {a['title']}\nContent: {a['content']}" for a in articles])
        
        verifier = agents_helper.fact_verification_agent()
        task = NewsMindTasks.verification_task(verifier, articles_text)
        
        crew = Crew(agents=[verifier], tasks=[task], verbose=True)
        result = crew.kickoff()
        return {"facts": str(result)}
    except Exception as e:
        print(f"[Graph Warning] Fact Verification Agent failed: {e}. Falling back to Smart Mock.")
        from app.core.processors import get_mock_facts
        return {"facts": get_mock_facts(state["articles"])}

def bias_node(state: NewsMindState) -> Dict[str, Any]:
    print("[Graph] Running Bias Detection Agent...")
    try:
        articles = state["articles"]
        articles_text = "\n\n".join([f"Source: {a['source']}\nTitle: {a['title']}\nContent: {a['content']}" for a in articles])
        
        bias_agent = agents_helper.bias_detection_agent()
        task = NewsMindTasks.bias_task(bias_agent, articles_text)
        
        crew = Crew(agents=[bias_agent], tasks=[task], verbose=True)
        result = crew.kickoff()
        return {"bias": str(result)}
    except Exception as e:
        print(f"[Graph Warning] Bias Detection Agent failed: {e}. Falling back to Smart Mock.")
        from app.core.processors import get_mock_bias
        return {"bias": get_mock_bias(state["articles"])}

def sentiment_node(state: NewsMindState) -> Dict[str, Any]:
    print("[Graph] Running Sentiment Analysis Agent...")
    try:
        articles = state["articles"]
        articles_text = "\n\n".join([f"Source: {a['source']}\nTitle: {a['title']}\nContent: {a['content']}" for a in articles])
        
        sentiment_agent = agents_helper.sentiment_analysis_agent()
        task = NewsMindTasks.sentiment_task(sentiment_agent, articles_text)
        
        crew = Crew(agents=[sentiment_agent], tasks=[task], verbose=True)
        result = crew.kickoff()
        return {"sentiment": str(result)}
    except Exception as e:
        print(f"[Graph Warning] Sentiment Analysis Agent failed: {e}. Falling back to Smart Mock.")
        from app.core.processors import get_mock_sentiment
        return {"sentiment": get_mock_sentiment(state["articles"])}

def timeline_node(state: NewsMindState) -> Dict[str, Any]:
    print("[Graph] Running Trend and Timeline Agent...")
    try:
        articles = state["articles"]
        articles_text = "\n\n".join([f"Source: {a['source']}\nTitle: {a['title']}\nContent: {a['content']}" for a in articles])
        
        trend_agent = agents_helper.trend_analysis_agent()
        task = NewsMindTasks.trend_and_timeline_task(trend_agent, articles_text)
        
        crew = Crew(agents=[trend_agent], tasks=[task], verbose=True)
        result = crew.kickoff()
        return {"timeline": str(result)}
    except Exception as e:
        print(f"[Graph Warning] Trend and Timeline Agent failed: {e}. Falling back to Smart Mock.")
        from app.core.processors import get_mock_timeline
        return {"timeline": get_mock_timeline(state["articles"])}

def research_node(state: NewsMindState) -> Dict[str, Any]:
    print("[Graph] Running Research Agent (Consolidating Report)...")
    try:
        query = state["query"]
        
        researcher = agents_helper.research_agent()
        task = NewsMindTasks.research_task(
            researcher,
            summaries=state["summaries"],
            facts=state["facts"],
            bias=state["bias"],
            sentiment=state["sentiment"],
            timeline=state["timeline"],
            query=query
        )
        
        crew = Crew(agents=[researcher], tasks=[task], verbose=True)
        result = crew.kickoff()
        return {"report": str(result)}
    except Exception as e:
        print(f"[Graph Warning] Research Agent failed: {e}. Falling back to Smart Mock.")
        from app.core.processors import get_mock_report
        report = get_mock_report(
            state["query"],
            state["summaries"],
            state["facts"],
            state["bias"],
            state["sentiment"],
            state["timeline"]
        )
        return {"report": report}

# ── Build LangGraph Workflow ──

workflow = StateGraph(NewsMindState)

# 1. Register Nodes
workflow.add_node("collect_news", collect_news_node)
workflow.add_node("index_rag", index_rag_node)
workflow.add_node("summarize", summarize_node)
workflow.add_node("verify", verify_node)
workflow.add_node("bias", bias_node)
workflow.add_node("sentiment", sentiment_node)
workflow.add_node("timeline", timeline_node)
workflow.add_node("research", research_node)

# 2. Set Entry Point
workflow.set_entry_point("collect_news")

# 3. Add Linear Edges
workflow.add_edge("collect_news", "index_rag")
workflow.add_edge("index_rag", "summarize")
workflow.add_edge("summarize", "verify")
workflow.add_edge("verify", "bias")
workflow.add_edge("bias", "sentiment")
workflow.add_edge("sentiment", "timeline")
workflow.add_edge("timeline", "research")
workflow.add_edge("research", END)

# 4. Compile Graph
compiled_graph = workflow.compile()
