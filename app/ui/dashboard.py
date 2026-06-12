import os
import gradio as gr
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO
from PIL import Image

from app.core.graph import compiled_graph
from app.core.rag import RAGPipeline
from app.config import get_llm
from app.core.processors import get_source_credibility
from app.ui.theme import CSS_THEME

# Set matplotlib style to dark
plt.style.use('dark_background')

def generate_trend_charts(keywords, articles):
    """
    Generates a dark-themed matplotlib chart for keywords and source credibility distribution.
    """
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    fig.patch.set_facecolor('#0d1017')
    
    # 1. Keywords Bar Chart
    if keywords:
        words, counts = zip(*keywords[:8])
        y_pos = np.arange(len(words))
        axes[0].barh(y_pos, counts, align='center', color=['#00f2fe', '#4facfe', '#7f00ff', '#10b981', '#f59e0b', '#38bdf8', '#818cf8', '#ef4444'])
        axes[0].set_yticks(y_pos)
        axes[0].set_yticklabels(words, fontsize=10, fontweight='bold')
        axes[0].invert_yaxis()  # top-down
        axes[0].set_xlabel('Frequency', fontsize=10, fontweight='bold', color='#94a3b8')
        axes[0].set_title('Top Keywords Frequency', fontsize=12, fontweight='bold', color='#00f2fe')
        axes[0].set_facecolor('#08090c')
        axes[0].grid(axis='x', linestyle='--', alpha=0.3)
    else:
        axes[0].text(0.5, 0.5, 'No Keyword Data Available', ha='center', va='center')
        
    # 2. Source Credibility Chart
    if articles:
        sources = [art["source"] for art in articles]
        scores = [get_source_credibility(src)["score"] for src in sources]
        
        y_pos = np.arange(len(sources))
        axes[1].bar(y_pos, scores, align='center', color='#7f00ff', width=0.5, edgecolor='#00f2fe', linewidth=1.5)
        axes[1].set_xticks(y_pos)
        axes[1].set_xticklabels(sources, rotation=25, ha='right', fontsize=9, fontweight='bold')
        axes[1].set_ylabel('Credibility Score', fontsize=10, fontweight='bold', color='#94a3b8')
        axes[1].set_ylim(0, 110)
        axes[1].set_title('Source Credibility Scores', fontsize=12, fontweight='bold', color='#00f2fe')
        axes[1].set_facecolor('#08090c')
        axes[1].grid(axis='y', linestyle='--', alpha=0.3)
    else:
        axes[1].text(0.5, 0.5, 'No Source Data Available', ha='center', va='center')
        
    plt.tight_layout()
    
    # Save fig to PIL Image
    buf = BytesIO()
    fig.savefig(buf, format='png', facecolor=fig.get_facecolor(), edgecolor='none')
    buf.seek(0)
    img = Image.open(buf)
    plt.close(fig)
    return img

def format_latest_news_html(articles):
    """
    Formats the articles list into premium HTML cards.
    """
    html = '<div style="display: flex; flex-direction: column; gap: 12px;">'
    for a in articles:
        cred = get_source_credibility(a["source"])
        html += f"""
        <div class="article-card">
            <div class="article-card-title">{a['title']}</div>
            <div class="article-card-meta">
                <span class="source">📰 {a['source']}</span>
                <span>📅 {a['date']}</span>
                <span style="color: {'#10b981' if cred['score'] >= 80 else '#f59e0b' if cred['score'] >= 50 else '#ef4444'}; font-weight: bold;">
                    ⭐ Credibility: {cred['score']}/100 ({cred['rating']})
                </span>
            </div>
            <div style="font-size: 14px; color: #cbd5e1; margin-top: 8px; line-height: 1.5;">
                {a['content'][:250]}...
            </div>
            <div style="margin-top: 8px;">
                <a href="{a['url']}" target="_blank" style="color: #00f2fe; text-decoration: none; font-size: 13px; font-weight: 600;">Read Original Article →</a>
            </div>
        </div>
        """
    html += '</div>'
    return html

def format_ner_html(ner_data):
    """
    Formats Named Entities data into high-quality dashboard columns.
    """
    html = '<div style="display: flex; gap: 16px; flex-wrap: wrap;">'
    for category in ["People", "Organizations", "Locations"]:
        items = ner_data.get(category, [])
        items_html = "".join([f'<li style="padding: 6px 12px; background: rgba(255,255,255,0.05); margin-bottom: 6px; border-radius: 6px; border-left: 3px solid #7f00ff;">👤 {item}</li>' if category == "People" else f'<li style="padding: 6px 12px; background: rgba(255,255,255,0.05); margin-bottom: 6px; border-radius: 6px; border-left: 3px solid #00f2fe;">🏢 {item}</li>' if category == "Organizations" else f'<li style="padding: 6px 12px; background: rgba(255,255,255,0.05); margin-bottom: 6px; border-radius: 6px; border-left: 3px solid #10b981;">📍 {item}</li>' for item in items])
        if not items_html:
            items_html = '<li style="color: #94a3b8; font-style: italic;">No entities detected</li>'
            
        html += f"""
        <div style="flex: 1; min-width: 200px; background: rgba(15,23,42,0.3); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 16px;">
            <h4 style="color: #00f2fe; margin-top: 0; font-weight: bold; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 8px;">{category}</h4>
            <ul style="list-style: none; padding-left: 0; margin: 0;">
                {items_html}
            </ul>
        </div>
        """
    html += '</div>'
    return html

def format_warning_system_html(fake_news):
    """
    Formats the Fake News warning indicators and conflicts list.
    """
    level = fake_news.get("warning_level", "Green")
    badge_class = f"warning-badge-{level.lower()}"
    
    conflicts_html = "".join([f'<li style="margin-bottom: 6px; color: #ef4444; font-weight: 500;">⚠️ {conflict}</li>' for conflict in fake_news.get("conflicts", [])])
    if not conflicts_html:
        conflicts_html = '<li style="color: #10b981;">✔️ No conflicting claims or contradictions detected.</li>'
        
    html = f"""
    <div style="display: flex; flex-direction: column; gap: 16px;">
        <div class="{badge_class}">
            <div style="font-size: 18px; font-weight: bold; margin-bottom: 4px;">{fake_news.get('indicator')}</div>
            <div style="font-size: 14px; opacity: 0.9;">{fake_news.get('description')}</div>
        </div>
        <div style="background: rgba(15,23,42,0.3); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 16px;">
            <div style="font-weight: bold; color: #38bdf8; font-size: 15px; margin-bottom: 10px;">Factual Consistency & Contradictions Check:</div>
            <ul style="list-style: none; padding-left: 0; margin: 0;">
                {conflicts_html}
            </ul>
        </div>
        <div style="background: rgba(15,23,42,0.3); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 16px; display: flex; justify-content: space-between; align-items: center;">
            <span style="font-weight: bold; color: #cbd5e1;">Factual Integrity Score:</span>
            <span style="font-size: 24px; font-weight: 800; color: {'#10b981' if fake_news['confidence_score'] >= 80 else '#f59e0b' if fake_news['confidence_score'] >= 50 else '#ef4444'};">
                {fake_news['confidence_score']}%
            </span>
        </div>
    </div>
    """
    return html

def format_news_comparison_html(articles):
    """
    Creates side-by-side news comparison matrices.
    """
    html = '<div style="display: flex; gap: 12px; overflow-x: auto; padding-bottom: 10px;">'
    for a in articles:
        cred = get_source_credibility(a["source"])
        html += f"""
        <div style="flex: 0 0 280px; background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 16px;">
            <div style="color: #38bdf8; font-weight: bold; font-size: 13px; text-transform: uppercase; margin-bottom: 4px;">{a['source']}</div>
            <div style="font-weight: bold; color: #f8fafc; font-size: 15px; margin-bottom: 10px; line-height: 1.3; min-height: 40px;">{a['title']}</div>
            <div style="font-size: 13px; color: #94a3b8; margin-bottom: 8px;">Date: {a['date']}</div>
            <div style="font-size: 13px; color: #cbd5e1; line-height: 1.5; height: 160px; overflow-y: auto; background: rgba(10,12,18,0.5); padding: 8px; border-radius: 6px;">
                {a['content']}
            </div>
            <div style="margin-top: 10px; font-size: 12px; font-weight: bold; color: {'#10b981' if cred['score'] >= 80 else '#f59e0b' if cred['score'] >= 50 else '#ef4444'};">
                Credibility Level: {cred['rating']} ({cred['score']}/100)
            </div>
        </div>
        """
    html += '</div>'
    return html

def run_research_pipeline(query):
    """
    Core function called when research triggers.
    Runs the compiled LangGraph workflow.
    """
    if not query.strip():
        return (
            "Please enter a valid search query.", "", "", "", "", "",
            gr.update(value="<h3>Please enter a query</h3>"),
            gr.update(value="<h3>Please enter a query</h3>"),
            gr.update(value="<h3>Please enter a query</h3>"),
            gr.update(value="<h3>Please enter a query</h3>"),
            None, None
        )
        
    print(f"Executing LangGraph workflow for query: {query}")
    state = compiled_graph.invoke({"query": query})
    
    # 1. Format HTML for articles list
    articles_html = format_latest_news_html(state["articles"])
    
    # 2. Format HTML for comparison
    comparison_html = format_news_comparison_html(state["articles"])
    
    # 3. Format HTML for NER
    ner_html = format_ner_html(state["ner_data"])
    
    # 4. Format HTML for Warning System
    warning_html = format_warning_system_html(state["fake_news_data"])
    
    # 5. Generate trend charts
    charts_img = generate_trend_charts(state["keywords_data"], state["articles"])
    
    # 6. Save data into State for Chatbot RAG reference
    return (
        state["report"],
        state["summaries"],
        state["facts"],
        state["bias"],
        state["sentiment"],
        state["timeline"],
        gr.update(value=articles_html),
        gr.update(value=comparison_html),
        gr.update(value=ner_html),
        gr.update(value=warning_html),
        charts_img,
        state
    )

def handle_chatbot_message(message, chat_history, state_store):
    """
    Handles conversational interactions over the loaded RAG database.
    """
    if not message.strip():
        return "", chat_history
        
    # Check if a research topic has been indexed in FAISS yet
    if not state_store or "articles" not in state_store:
        chat_history.append((message, "Please run an Intelligence Research Query first to seed the FAISS vector database with context!"))
        return "", chat_history
        
    query = state_store.get("query", "")
    print(f"Chatbot Q&A: Querying FAISS index for user question: '{message}'")
    
    # Initialize RAG Pipeline and fetch relevant context
    rag = RAGPipeline()
    context = rag.retrieve_context(message, k=3)
    
    if not context:
        context = "No direct article chunks were retrieved. Fallback to general intelligence."
        
    # Call the Answer Generation Agent using our LLM
    llm = get_llm()
    prompt = f"""
    You are the Interactive News Q&A Assistant.
    The user is asking questions about the news topic: "{query}".
    
    Use the following retrieved article context to answer their question. Be objective, accurate, and direct.
    
    === RETRIEVED CONTEXT ===
    {context}
    
    === USER QUESTION ===
    {message}
    
    Provide a professional, conversational response based ONLY on the context. If the answer is not in the context, clearly explain that the retrieved news articles do not contain this information, but give a helpful synthesis if possible based on what is there.
    """
    
    try:
        response = llm.invoke(prompt)
        answer = response.content
    except Exception as e:
        answer = f"Error generating answer: {e}"
        
    chat_history.append((message, answer))
    return "", chat_history

def create_dashboard():
    """
    Compiles and sets up the Gradio Layout
    """
    with gr.Blocks(css=CSS_THEME, title="NewsMind AI Pro - Intelligence Portal") as demo:
        # State store to share variables between callbacks
        state_store = gr.State()
        
        # Header Section
        with gr.Row():
            with gr.Column(scale=1):
                gr.HTML("""
                <div style="text-align: center; margin-bottom: 24px; padding: 20px 0; border-bottom: 1px solid rgba(255,255,255,0.08);">
                    <h1 style="margin: 0; font-size: 38px; font-weight: 800; background: linear-gradient(135deg, #00f2fe 0%, #7f00ff 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        NEwSMIND AI PRO
                    </h1>
                    <p style="color: #94a3b8; font-size: 16px; margin-top: 6px; font-weight: 500;">
                        Multi-Agent News Intelligence, Verification, Research & Forecasting Platform
                    </p>
                </div>
                """)
                
        # Main Query Input Section
        with gr.Row():
            with gr.Column(scale=4):
                query_input = gr.Textbox(
                    label="Intelligence Research Query",
                    placeholder="Enter a topic (e.g. 'SpaceX Starship orbital test flight issues', 'Global chip shortages 2026', 'AI safety policy differences')",
                    lines=1
                )
            with gr.Column(scale=1):
                run_btn = gr.Button("Analyze News", elem_classes="primary-btn")
                
        # Workspace tabs
        with gr.Tabs() as tabs:
            
            # Tab 1: Research Report
            with gr.TabItem("Research Report"):
                with gr.Row():
                    with gr.Column(scale=2):
                        report_md = gr.Markdown(value="*Enter a query above and click 'Analyze News' to compile the report.*")
                    with gr.Column(scale=1):
                        with gr.Group():
                            gr.Markdown("### Entity Extraction (NER)")
                            ner_panel = gr.HTML(value="<p style='color:#94a3b8;'>No research loaded yet.</p>")
                            
            # Tab 2: Misinformation & Verification
            with gr.TabItem("Fact Verification"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("### Fact Verification & Fake News Warning System")
                        warning_panel = gr.HTML(value="<p style='color:#94a3b8;'>No research loaded yet.</p>")
                    with gr.Column(scale=1):
                        gr.Markdown("### Fact Checking Agent Narrative")
                        facts_box = gr.Markdown(value="*Awaiting report...*")
                        
            # Tab 3: Bias & Sentiment
            with gr.TabItem("Bias & Sentiment"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("### Media Bias Analysis")
                        bias_box = gr.Markdown(value="*Awaiting report...*")
                    with gr.Column(scale=1):
                        gr.Markdown("### Sentiment & Tone Profiling")
                        sentiment_box = gr.Markdown(value="*Awaiting report...*")
                        
            # Tab 4: News Sources & Comparison
            with gr.TabItem("Source Comparison"):
                with gr.Row():
                    gr.Markdown("### Multi-Source News Comparison Grid")
                with gr.Row():
                    comparison_panel = gr.HTML(value="<p style='color:#94a3b8;'>No research loaded yet.</p>")
                with gr.Row():
                    gr.Markdown("### Collected Article Database")
                with gr.Row():
                    articles_panel = gr.HTML(value="<p style='color:#94a3b8;'>No research loaded yet.</p>")
                    
            # Tab 5: Trends & Timelines
            with gr.TabItem("Trends & Timelines"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("### Trend Analysis Dashboard")
                        trend_plot = gr.Image(label="Trend Analysis Charts", type="pil")
                    with gr.Column(scale=1):
                        gr.Markdown("### Event Chronology & Timeline")
                        timeline_box = gr.Markdown(value="*Awaiting report...*")
                        
            # Tab 6: Executive Summaries
            with gr.TabItem("Summarization"):
                gr.Markdown("### Multi-Level Summaries (Short, Detailed, Executive)")
                summaries_box = gr.Markdown(value="*Awaiting report...*")
                
            # Tab 7: News Chatbot (Interactive RAG)
            with gr.TabItem("RAG News Chatbot"):
                gr.Markdown("### Conversational News Intelligence Assistant")
                chatbot = gr.Chatbot(label="News Chatbot (FAISS RAG Context)", height=400)
                with gr.Row():
                    with gr.Column(scale=4):
                        chat_msg = gr.Textbox(placeholder="Ask follow-up questions (e.g. 'What contradictions did MSNBC raise?', 'List the key dates')")
                    with gr.Column(scale=1):
                        chat_send = gr.Button("Submit", elem_classes="primary-btn")
                        
        # Button bindings
        run_btn.click(
            fn=run_research_pipeline,
            inputs=[query_input],
            outputs=[
                report_md, summaries_box, facts_box, bias_box, sentiment_box, timeline_box,
                articles_panel, comparison_panel, ner_panel, warning_panel, trend_plot, state_store
            ],
            show_progress="full"
        )
        
        # Chatbot bindings
        chat_send.click(
            fn=handle_chatbot_message,
            inputs=[chat_msg, chatbot, state_store],
            outputs=[chat_msg, chatbot]
        )
        chat_msg.submit(
            fn=handle_chatbot_message,
            inputs=[chat_msg, chatbot, state_store],
            outputs=[chat_msg, chatbot]
        )
        
    return demo
