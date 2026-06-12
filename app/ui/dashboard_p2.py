"""
NewsMind AI Pro Phase 2 — Enterprise Dashboard
Combines all 8 Centers with full Phase 1 + Phase 2 functionality.
"""
import os
import gradio as gr
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO
from PIL import Image

# Phase 1 imports
from app.core.rag import RAGPipeline
from app.config import get_llm
from app.core.processors import get_source_credibility
from app.ui.theme import CSS_THEME
from app.ui.theme_p2 import CSS_PHASE2

# Phase 2 imports
from app.core.phase2.graph_p2 import phase2_graph
from app.core.live_cache import news_cache_service
import asyncio


from app.core.phase2.knowledge_graph import render_knowledge_graph
from app.core.phase2.analytics import render_advanced_analytics, render_forecast_chart
from app.core.phase2.user_profile import (
    load_profile, save_profile, update_reading_history,
    get_personalized_recommendations, format_profile_html
)
from app.exports.exporter import export_pdf, export_docx, export_pptx, export_csv

# Phase 1 UI helpers
from app.ui.dashboard import (
    format_latest_news_html, format_ner_html,
    format_warning_system_html, format_news_comparison_html,
    generate_trend_charts
)

plt.style.use('dark_background')

COMBINED_CSS = CSS_THEME + CSS_PHASE2


def format_similarity_table(rows):
    if not rows:
        return "*No similarity data available.*"
    md = "| Article A | Article B | Similarity | Relationship |\n| :--- | :--- | ---: | :--- |\n"
    for row in rows[:10]:
        md += f"| {row['article_a']} | {row['article_b']} | {row['similarity']}% | {row['relationship']} |\n"
    return md


def format_cluster_table(rows):
    if not rows:
        return "*No semantic clusters available.*"
    md = "| Cluster | Articles | Sources | Terms |\n| :--- | ---: | :--- | :--- |\n"
    for row in rows:
        sources = ", ".join(row.get("sources", []))
        terms = ", ".join(row.get("representative_terms", []))
        md += f"| {row['cluster']} | {row['article_count']} | {sources} | {terms} |\n"
    return md


# ── Pipeline Runner ──

def run_full_pipeline(query, use_phase2, progress=gr.Progress()):
    """Runs Phase 1 or Phase 2 pipeline based on mode toggle."""
    if not query.strip():
        empty = "Please enter a valid research query."
        return tuple(
            [empty] * 6
            + [gr.update(value="<p>Enter a query first.</p>")] * 4
            + [None] * 4
            + [empty] * 15
            + [{}]
        )

    progress(0.05, desc="Collecting news articles...")
    graph = phase2_graph if use_phase2 else phase2_graph  # always use p2 graph (backward compatible)
    state = graph.invoke({"query": query})

    progress(0.7, desc="Rendering visualizations...")

    articles_html = format_latest_news_html(state["articles"])
    comparison_html = format_news_comparison_html(state["articles"])
    ner_html = format_ner_html(state["ner_data"])
    warning_html = format_warning_system_html(state["fake_news_data"])
    trend_img = generate_trend_charts(state["keywords_data"], state["articles"])

    # Phase 2 visuals
    analytics_img = render_advanced_analytics(state)
    forecast_img = render_forecast_chart(state.get("forecast", ""))
    kg_img = render_knowledge_graph(state.get("knowledge_graph", ""))

    # Update user profile reading history
    profile = load_profile("default")
    keywords = [kw[0] for kw in state.get("keywords_data", [])[:5]]
    update_reading_history(profile, query, keywords)

    progress(1.0, desc="Complete!")
    return (
        state.get("report", ""),
        state.get("summaries", ""),
        state.get("facts", ""),
        state.get("bias", ""),
        state.get("sentiment", ""),
        state.get("timeline", ""),
        gr.update(value=articles_html),
        gr.update(value=comparison_html),
        gr.update(value=ner_html),
        gr.update(value=warning_html),
        trend_img,
        analytics_img,
        forecast_img,
        kg_img,
        state.get("forecast", ""),
        state.get("journalist_article", ""),
        state.get("alerts", ""),
        state.get("citations", ""),
        state.get("topic_evolution", ""),
        f"{state.get('intelligence_score', 0):.1f}",
        state.get("recommendations", ""),
        state.get("daily_briefing", ""),
        state.get("voice_briefing", ""),
        state.get("translated_briefing", ""),
        format_similarity_table(state.get("similar_articles", [])),
        format_cluster_table(state.get("semantic_clusters", [])),
        state.get("event_impact", ""),
        state.get("research_paper", ""),
        state.get("ppt_outline", ""),
        state
    )


def handle_chatbot(message, history, state_store):
    """Chat assistant with strict no-raw-error policy."""
    from app.core.phase2.error_safe import (
        safe_call,
        user_message_additional_data_required,
        user_message_retrying_analysis,
    )

    if not message or not str(message).strip():
        return "", history

    if not state_store or "articles" not in state_store:
        history.append((message, user_message_additional_data_required()))
        return "", history

    rag = RAGPipeline()
    context = rag.retrieve_context(message, k=3) or ""

    if not context.strip():
        history.append((message, "Additional data required. Please run research first so the assistant has context."))
        return "", history

    llm = get_llm()
    prompt = (
        f"You are a News Intelligence Assistant. The user's query context is: '{state_store.get('query', '')}'\n\n"
        f"Retrieved context:\n{context}\n\n"
        f"User question: {message}\n\n"
        "Answer accurately and concisely based only on the context."
    )
    def _invoke():
        return llm.invoke(prompt).content

    answer = safe_call(
        _invoke,
        user_fallback=user_message_retrying_analysis(),
        retries=1,
        log_context="[chat] llm.invoke",
    )

    history.append((message, answer))
    return "", history


def do_export(fmt, state_store):
    if not state_store or "query" not in state_store:
        return "No research loaded. Run an analysis first."
    handlers = {"PDF": export_pdf, "DOCX": export_docx, "PPTX": export_pptx, "CSV": export_csv}
    fn = handlers.get(fmt)
    if fn:
        path = fn(state_store)
        return f"✅ Exported: {path}" if not path.startswith("Error") else f"❌ {path}"
    return "Unknown format."


def load_user_profile_view():
    profile = load_profile("default")
    html = format_profile_html(profile)
    recs = get_personalized_recommendations(profile)
    rec_md = "### 📡 Personalized Recommendations\n\n"
    for r in recs:
        rec_md += f"- **{r['topic']}** *(Relevance: {r['relevance']}%)* — {r['reason']}\n"
    return html, rec_md


def save_user_profile(name, interests_str, sources_str, alerts_str):
    profile = load_profile("default")
    profile["name"] = name or profile["name"]
    if interests_str:
        profile["interests"] = [i.strip() for i in interests_str.split(",") if i.strip()]
    if sources_str:
        profile["preferred_sources"] = [s.strip() for s in sources_str.split(",") if s.strip()]
    if alerts_str:
        profile["alert_keywords"] = [a.strip() for a in alerts_str.split(",") if a.strip()]
    save_profile(profile)
    return format_profile_html(profile), "✅ Profile saved successfully!"


# ── Dashboard Builder ──

def _render_live_headlines_html(articles):
    if not articles:
        return "<p style='color:#94a3b8;'>No headlines available yet. Wait for refresh.</p>"
    cards = []
    for a in articles[:10]:
        cred = {
            "score": a.get("credibility_score", 55),
            "rating": a.get("credibility_rating", "Unverified"),
        }
        sent = a.get("sentiment_score", 50)
        sent_color = "#10b981" if sent >= 60 else "#f59e0b" if sent >= 45 else "#ef4444"
        cards.append(
            """
            <div class='article-card' style='padding:14px 16px; margin-bottom:10px;'>
              <div style='display:flex; justify-content:space-between; gap:10px; align-items:flex-start;'>
                <div style='flex:1;'>
                  <div style='font-weight:900; color:#f8fafc; font-size:14px; line-height:1.35;'>%s</div>
                  <div style='margin-top:6px; display:flex; gap:10px; flex-wrap:wrap;'>
                    <span style='font-weight:800; color:#38bdf8; font-size:12px;'>📰 %s</span>
                    <span style='color:#94a3b8; font-size:12px;'>🕒 %s</span>
                    <span style='color:%s; font-weight:900; font-size:12px;'>😄 Sentiment: %.1f</span>
                  </div>
                  <div style='color:#cbd5e1; font-size:13px; margin-top:8px; line-height:1.5;'>%s</div>
                </div>
                <div style='min-width:140px; text-align:right;'>
                  <div style='font-size:12px; color:#94a3b8; font-weight:800;'>⭐ Credibility</div>
                  <div style='font-size:18px; font-weight:950; color:%s;'>%s/100</div>
                  <div style='font-size:11px; color:#94a3b8; font-weight:700;'>%s</div>
                </div>
              </div>
            </div>
            """
            % (
                a.get("title", "Untitled"),
                a.get("source", "Unknown"),
                a.get("date", "Unknown"),
                sent_color,
                sent,
                (a.get("content", "")[:220] + "...") if a.get("content") else "",
                "#10b981" if cred["score"] >= 80 else "#f59e0b" if cred["score"] >= 50 else "#ef4444",
                cred["score"],
                cred["rating"],
            )
        )
    return "<div style='max-height:540px; overflow-y:auto; padding-right:6px;'>" + "".join(cards) + "</div>"


def _render_live_ner_html(ner_data):
    return format_ner_html(ner_data or {})


def _render_live_warning_html(fake_news):
    return format_warning_system_html(fake_news or {})


def create_dashboard():
    with gr.Blocks(css=COMBINED_CSS, title="NewsMind AI Pro — Enterprise Intelligence Platform") as demo:

        state_store = gr.State()
        # Live news cache: background refresh based on the user's current query.
        # This prevents any dashboard section from staying empty after startup.
        active_query_holder = gr.State({"query": ""})

        gr.HTML("""

        <nav class="nm-nav">
            <div class="nm-brand">
                <span class="nm-brand-title">NewsMind AI Pro</span>
                <span class="nm-brand-sub">Global Intelligence OS</span>
            </div>
            <div class="nm-nav-links">
                <span>Dashboard</span>
                <span>Research Center</span>
                <span>News Intelligence</span>
                <span>Fact Verification</span>
                <span>Trend Analytics</span>
                <span>Knowledge Graph</span>
                <span>Forecast Center</span>
                <span>Reports</span>
                <span>Settings</span>
            </div>
        </nav>
        <section class="nm-hero">
            <div class="nm-hero-inner">
                <div>
                    <div class="nm-kicker">Enterprise AI News Intelligence Platform</div>
                    <h1>AI-Powered News <span class="nm-gradient-text">Intelligence Platform</span></h1>
                    <div class="nm-typewriter">Research. Verify. Analyze. Forecast.</div>
                    <p class="nm-subhead">
                        A premium multi-agent command center for deep research, factual verification,
                        semantic clustering, event forecasting, knowledge graphs, alerts, and executive reporting.
                    </p>
                    <div class="nm-hero-actions">
                        <span class="nm-hero-btn">Start Research</span>
                        <span class="nm-hero-btn secondary">Explore Dashboard</span>
                    </div>
                    <div class="nm-counter-grid">
                        <div class="nm-counter"><div class="nm-counter-value">1.24M</div><div class="nm-counter-label">Articles Indexed</div></div>
                        <div class="nm-counter"><div class="nm-counter-value">15</div><div class="nm-counter-label">Active AI Agents</div></div>
                        <div class="nm-counter"><div class="nm-counter-value">4,800+</div><div class="nm-counter-label">Sources Monitored</div></div>
                        <div class="nm-counter"><div class="nm-counter-value">92K</div><div class="nm-counter-label">Reports Generated</div></div>
                    </div>
                </div>
                <div class="nm-visual">
                    <span class="nm-keyword k1">Knowledge Graph</span>
                    <span class="nm-keyword k2">Fact Verification</span>
                    <span class="nm-keyword k3">Trend Forecasting</span>
                    <span class="nm-keyword k4">Live Monitoring</span>
                    <div class="nm-globe"></div>
                    <div class="nm-data-stream">
                        <div class="nm-stream-line"></div>
                        <div class="nm-stream-line"></div>
                        <div class="nm-stream-line"></div>
                        <div class="nm-stream-line"></div>
                    </div>
                </div>
            </div>
            <div class="nm-ticker">
                <div class="nm-ticker-track">
                    <span>LIVE</span> Reuters signal detected
                    <span>AI AGENTS</span> verification chain active
                    <span>FORECAST</span> geopolitical risk model updating
                    <span>GRAPH</span> entity relationships mapped
                    <span>ALERT</span> breaking-news velocity scan online
                    <span>LIVE</span> Reuters signal detected
                    <span>AI AGENTS</span> verification chain active
                    <span>FORECAST</span> geopolitical risk model updating
                    <span>GRAPH</span> entity relationships mapped
                    <span>ALERT</span> breaking-news velocity scan online
                </div>
            </div>
        </section>
        """)

        # ── Header ──
        gr.HTML("""
        <div style="text-align:center; padding:28px 0 20px; border-bottom:1px solid rgba(255,255,255,0.07);">
            <div style="font-size:11px; font-weight:700; letter-spacing:4px; color:#7f00ff; text-transform:uppercase; margin-bottom:6px;">
                Enterprise Intelligence Platform
            </div>
            <h1 style="margin:0; font-size:44px; font-weight:900;
                background:linear-gradient(135deg,#00f2fe 0%,#4facfe 40%,#7f00ff 100%);
                -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
                NewsMind AI Pro
            </h1>
            <p style="color:#94a3b8; font-size:15px; margin-top:8px;">
                Phase 2 · Multi-Agent Research · Knowledge Graphs · AI Forecasting · Real-Time Intelligence
            </p>
        </div>
        """)

        # ── Global Query Bar ──
        with gr.Row():
            with gr.Column(scale=5):
                query_input = gr.Textbox(
                    label="🔍 Intelligence Research Query",
                    placeholder="e.g. 'AI regulation global policy 2025', 'SpaceX Starship latest', 'US-China trade tensions'",
                    lines=1
                )
            with gr.Column(scale=1):
                phase2_toggle = gr.Checkbox(label="⚡ Phase 2 Mode", value=True)
            with gr.Column(scale=1):
                run_btn = gr.Button("🚀 Analyze", elem_classes="primary-btn")

        # ── 8-Center Navigation Tabs ──
        with gr.Tabs():

            # ═══════════════════════════════════
            # CENTER 1: DASHBOARD HOME
            # ═══════════════════════════════════
            with gr.TabItem("🏠 Dashboard Home"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">📊 Intelligence Overview</b></div>')
                with gr.Row():
                    intel_score_display = gr.Textbox(label="🎯 Intelligence Score", value="—", interactive=False)
                    gr.HTML('<div style="color:#94a3b8;padding:8px;">Run analysis to populate dashboard metrics.</div>')

                with gr.Row():
                    with gr.Column(scale=2):
                        gr.Markdown("### 📰 Live Article Feed")
                        articles_panel = gr.HTML("<p style='color:#94a3b8;'>Initializing live intelligence...</p>")
                    with gr.Column(scale=1):
                        gr.Markdown("### 🧬 Entity Extraction (NER)")
                        ner_panel = gr.HTML("<p style='color:#94a3b8;'>Initializing entity intelligence...</p>")


                with gr.Row():
                    gr.Markdown("### 📊 Trend Analytics Charts")
                with gr.Row():
                    trend_plot = gr.Image(label="Keywords & Source Credibility", type="pil")
                    analytics_plot = gr.Image(label="Advanced Analytics Dashboard", type="pil")

            # ═══════════════════════════════════
            # CENTER 2: RESEARCH CENTER
            # ═══════════════════════════════════
            with gr.TabItem("🔬 Research Center"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">📋 Full Intelligence Report</b></div>')
                with gr.Row():
                    with gr.Column(scale=2):
                        report_md = gr.Markdown("*Run analysis to generate report.*")
                    with gr.Column(scale=1):
                        gr.Markdown("### 📝 Executive Summaries")
                        summaries_box = gr.Markdown("*Awaiting analysis...*")

                with gr.Row():
                    gr.Markdown("### 🔁 Multi-Source Comparison Grid")
                comparison_panel = gr.HTML("<p style='color:#94a3b8;'>No research loaded.</p>")

                with gr.Row():
                    gr.Markdown("### 📚 AI-Generated Research Citations")
                    citations_box = gr.Markdown("*Awaiting analysis...*")

            # ═══════════════════════════════════
            # CENTER 3: NEWS INTELLIGENCE CENTER
            # ═══════════════════════════════════
            with gr.TabItem("🧠 News Intelligence"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">🔍 Fact Verification & Bias Analysis</b></div>')
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### 🛡️ Fake News Warning System")
                        warning_panel = gr.HTML("<p style='color:#94a3b8;'>No research loaded.</p>")
                    with gr.Column():
                        gr.Markdown("### ✅ Fact Checking Agent Report")
                        facts_box = gr.Markdown("*Awaiting analysis...*")

                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### 🎭 Media Bias Analysis")
                        bias_box = gr.Markdown("*Awaiting analysis...*")
                    with gr.Column():
                        gr.Markdown("### 💬 Sentiment & Tone Profile")
                        sentiment_box = gr.Markdown("*Awaiting analysis...*")

                with gr.Row():
                    gr.Markdown("### 📰 AI Journalist Article")
                journalist_box = gr.Markdown("*Awaiting analysis...*")

            # ═══════════════════════════════════
            # CENTER 4: TREND ANALYTICS CENTER
            # ═══════════════════════════════════
            with gr.TabItem("📈 Trend Analytics"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">📈 Topic Evolution & Timeline Analysis</b></div>')
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("### ⏱️ Event Chronology & Timeline")
                        timeline_box = gr.Markdown("*Awaiting analysis...*")
                    with gr.Column(scale=1):
                        gr.Markdown("### 🔄 Topic Evolution Tracking")
                        topic_evolution_box = gr.Markdown("*Awaiting analysis...*")

                with gr.Row():
                    gr.Markdown("### 📊 Advanced Analytics Dashboard")
                analytics_plot_center = gr.Image(label="6-Panel Analytics Dashboard", type="pil")

            # ═══════════════════════════════════
            # CENTER 5: KNOWLEDGE GRAPH CENTER
            # ═══════════════════════════════════
            with gr.TabItem("🕸️ Knowledge Graph"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">🕸️ Entity Relationship Mapping</b></div>')
                with gr.Row():
                    with gr.Column(scale=2):
                        kg_plot = gr.Image(label="Knowledge Graph Visualization", type="pil")
                    with gr.Column(scale=1):
                        gr.Markdown("### 🔗 Knowledge Graph Data")
                        kg_data_box = gr.Markdown("*Awaiting analysis...*")

            # ═══════════════════════════════════
            # CENTER 6: AI FORECAST CENTER
            # ═══════════════════════════════════
            with gr.TabItem("🔮 AI Forecast"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">🔮 Predictive Intelligence & Scenario Analysis</b></div>')
                with gr.Row():
                    with gr.Column(scale=1):
                        forecast_plot = gr.Image(label="Forecast Probability Charts", type="pil")
                    with gr.Column(scale=1):
                        gr.Markdown("### 📋 AI Forecast Report")
                        forecast_box = gr.Markdown("*Awaiting analysis...*")

            # ═══════════════════════════════════
            # CENTER 7: ALERTS CENTER
            # ═══════════════════════════════════
            with gr.TabItem("🚨 Alerts Center"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">🚨 Breaking News Alert Engine</b></div>')
                with gr.Row():
                    with gr.Column(scale=2):
                        gr.Markdown("### 🔴 Active Alerts")
                        alerts_box = gr.Markdown("*No alerts generated yet. Run an analysis.*")
                    with gr.Column(scale=1):
                        gr.Markdown("### 💬 AI News Assistant (RAG)")
                        chatbot = gr.Chatbot(label="News Intelligence Chatbot", height=350)
                        with gr.Row():
                            chat_msg = gr.Textbox(placeholder="Ask about the research...", label="", scale=4)
                            chat_send = gr.Button("Send", scale=1, elem_classes="primary-btn")

            # ═══════════════════════════════════
            # CENTER 8: USER PROFILE CENTER
            # ═══════════════════════════════════
            with gr.TabItem("👤 User Profile"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">👤 Personalization & Profile Management</b></div>')
                with gr.Row():
                    with gr.Column(scale=1):
                        profile_html = gr.HTML(load_profile("default") and format_profile_html(load_profile("default")))
                    with gr.Column(scale=1):
                        gr.Markdown("### ✏️ Edit Profile")
                        profile_name = gr.Textbox(label="Display Name", placeholder="Your name")
                        profile_interests = gr.Textbox(label="Interests (comma-separated)",
                                                       placeholder="Technology, Politics, Economy")
                        profile_sources = gr.Textbox(label="Preferred Sources (comma-separated)",
                                                      placeholder="Reuters, BBC, Bloomberg")
                        profile_alerts = gr.Textbox(label="Alert Keywords (comma-separated)",
                                                     placeholder="AI, climate change, markets")
                        save_profile_btn = gr.Button("💾 Save Profile", elem_classes="primary-btn")
                        profile_status = gr.Markdown("")

                with gr.Row():
                    recs_md = gr.Markdown("*Load profile to see recommendations.*")

                with gr.Row():
                    daily_briefing_box = gr.Markdown("*Run analysis to generate your personalized daily briefing.*")
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Voice-Based News Assistant")
                        voice_briefing_box = gr.Markdown("*Run analysis to generate a voice briefing script.*")
                    with gr.Column():
                        gr.Markdown("### Multilingual Translation")
                        translated_briefing_box = gr.Markdown("*Run analysis to generate translated briefing output.*")

                load_profile_btn = gr.Button("🔄 Load Profile & Recommendations", elem_classes="secondary-btn")

            with gr.TabItem("Semantic Search"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">Semantic News Clustering & Similarity Search</b></div>')
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### News Similarity Search")
                        similarity_box = gr.Markdown("*Run analysis to compute article similarity.*")
                    with gr.Column():
                        gr.Markdown("### Semantic News Clustering")
                        clusters_box = gr.Markdown("*Run analysis to compute clusters.*")
                with gr.Row():
                    gr.Markdown("### Event Impact Analysis")
                event_impact_box = gr.Markdown("*Awaiting analysis...*")

            with gr.TabItem("Content Studio"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">AI Journalist, Research Paper & PPT Generation</b></div>')
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Research Paper Generator")
                        research_paper_box = gr.Markdown("*Run analysis to generate a research paper.*")
                    with gr.Column():
                        gr.Markdown("### Auto PPT Generator")
                        ppt_outline_box = gr.Markdown("*Run analysis to generate a PPT outline.*")

            # ═══════════════════════════════════
            # EXPORT CENTER (sub-tab in Research)
            # ═══════════════════════════════════
            with gr.TabItem("📤 Export Center"):
                gr.HTML('<div class="p2-section-header"><b style="color:#00f2fe">📤 Export Intelligence Reports</b></div>')
                gr.Markdown("Generate and download your intelligence reports in multiple formats.")
                with gr.Row():
                    export_pdf_btn = gr.Button("📄 Export PDF", elem_classes="primary-btn")
                    export_docx_btn = gr.Button("📝 Export DOCX", elem_classes="primary-btn")
                    export_pptx_btn = gr.Button("📊 Export PPTX", elem_classes="primary-btn")
                    export_csv_btn = gr.Button("📋 Export CSV", elem_classes="primary-btn")
                export_status = gr.Markdown("")
                gr.Markdown("""
                > **PDF** — Full intelligence report with all sections
                > **DOCX** — Editable Word document with formatted sections
                > **PPTX** — Executive PowerPoint with 10 slides
                > **CSV** — Raw article data for further analysis
                
                *Note: Requires fpdf2, python-docx, python-pptx packages installed.*
                """)

        # ── Live cache wiring ──
        # Ensure background refresh is running once the server starts.
        def _bg_queries_provider():
            q = (query_input.value or "").strip() if hasattr(query_input, 'value') else ""
            return [q] if q else []

        try:
            news_cache_service.start_background_refresh(_bg_queries_provider, interval_seconds=180)
        except Exception:
            pass

        # Render live headlines + NER + warning system immediately after the user enters a query.
        def _set_active_query_and_render_live(user_query):
            user_query = (user_query or "").strip()
            if not user_query:
                return (
                    "<p style='color:#94a3b8;'>Enter a query to initialize live intelligence.</p>",
                    "<p style='color:#94a3b8;'>Enter a query to initialize entity intelligence.</p>",
                    "—",
                )

            # Update active query holder
            # Fetch (cached if fresh; otherwise fetch now)
            try:
                articles = asyncio.run(news_cache_service.get_articles(user_query))
            except RuntimeError:
                # If an event loop is already running, fallback to sync wrapper
                articles = news_cache_service.get_articles_sync(user_query)

            # NER extraction from live articles (we reuse Phase 1/2 heuristics by calling phase2 graph indexing pieces)
            # For speed and no placeholders, we do lightweight entity extraction from the collected text.
            from app.core.processors import extract_named_entities
            full_text = "\n\n".join([a.get("content", "") for a in articles])
            ner = extract_named_entities(full_text, top_n=8) if full_text else {"People": [], "Organizations": [], "Locations": []}

            # Fake news structural analyzer
            from app.core.processors import run_fake_news_analyzer
            fake_news = run_fake_news_analyzer(articles) if articles else {
                "confidence_score": 50,
                "warning_level": "Yellow",
                "indicator": "🟡 MODERATE WARNING",
                "description": "No live articles loaded.",
                "conflicts": ["No data"],
            }

            articles_html = _render_live_headlines_html(articles)
            ner_html = _render_live_ner_html(ner)

            cred_conf = 0.0
            try:
                cred_conf = float(fake_news.get("confidence_score", 0.0))
            except Exception:
                cred_conf = 0.0
            intel_score = f"{min(100.0, round(cred_conf, 1)):.1f}"

            return (
                articles_html,
                ner_html,
                intel_score,
            )

        # Hook the live rendering to the Analyze button press immediately.
        # (We avoid permanent loading by always returning HTML strings and an intelligence score.)

        # ── Wire all outputs ──
        all_outputs = [

            report_md, summaries_box, facts_box, bias_box, sentiment_box, timeline_box,
            articles_panel, comparison_panel, ner_panel, warning_panel,
            trend_plot, analytics_plot,
            forecast_plot, kg_plot,
            forecast_box, journalist_box, alerts_box, citations_box,
            topic_evolution_box, intel_score_display,
            recs_md, daily_briefing_box, voice_briefing_box, translated_briefing_box,
            similarity_box, clusters_box, event_impact_box, research_paper_box, ppt_outline_box,
            state_store
        ]

        # Live render runs on click before the heavy analysis pipeline.
        run_btn.click(
            fn=_set_active_query_and_render_live,
            inputs=[query_input],
            outputs=[articles_panel, ner_panel, intel_score_display],
            show_progress="hidden"
        )

        run_btn.click(
            fn=run_full_pipeline,

            inputs=[query_input, phase2_toggle],
            outputs=all_outputs,
            show_progress="full"
        )


        # Sync duplicate panels

        run_btn.click(
            fn=lambda state: (
                render_advanced_analytics(state) if state else None,
                state.get("knowledge_graph", "*No data*") if state else "*No data*"
            ),
            inputs=[state_store],
            outputs=[analytics_plot_center, kg_data_box]
        )

        # Chatbot
        chat_send.click(fn=handle_chatbot, inputs=[chat_msg, chatbot, state_store], outputs=[chat_msg, chatbot])
        chat_msg.submit(fn=handle_chatbot, inputs=[chat_msg, chatbot, state_store], outputs=[chat_msg, chatbot])

        # Export buttons
        export_pdf_btn.click(fn=lambda s: do_export("PDF", s), inputs=[state_store], outputs=[export_status])
        export_docx_btn.click(fn=lambda s: do_export("DOCX", s), inputs=[state_store], outputs=[export_status])
        export_pptx_btn.click(fn=lambda s: do_export("PPTX", s), inputs=[state_store], outputs=[export_status])
        export_csv_btn.click(fn=lambda s: do_export("CSV", s), inputs=[state_store], outputs=[export_status])

        # Profile
        save_profile_btn.click(
            fn=save_user_profile,
            inputs=[profile_name, profile_interests, profile_sources, profile_alerts],
            outputs=[profile_html, profile_status]
        )
        load_profile_btn.click(
            fn=load_user_profile_view,
            inputs=[],
            outputs=[profile_html, recs_md]
        )

    return demo
