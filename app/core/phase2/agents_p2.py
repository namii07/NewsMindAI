from crewai import Agent, Task, Crew
from app.config import get_crewai_llm


class Phase2Agents:
    def __init__(self):
        self.llm = get_crewai_llm()

    def forecast_agent(self) -> Agent:
        return Agent(
            role="AI News Forecasting Analyst",
            goal="Predict future developments, trends, and outcomes based on current news patterns.",
            backstory=(
                "You are a quantitative forecasting expert who analyzes news narratives, historical patterns, "
                "and geopolitical signals to generate probabilistic forecasts with confidence intervals."
            ),
            llm=self.llm, verbose=True
        )

    def knowledge_graph_agent(self) -> Agent:
        return Agent(
            role="Knowledge Graph Engineer",
            goal="Extract entities and relationships from news to build structured knowledge graphs.",
            backstory=(
                "You are an expert in semantic knowledge representation. You extract entities, relationships, "
                "and causal chains from news articles to map how events, people, and organizations interconnect."
            ),
            llm=self.llm, verbose=True
        )

    def journalist_agent(self) -> Agent:
        return Agent(
            role="AI Investigative Journalist",
            goal="Write professional, publication-grade news articles from research findings.",
            backstory=(
                "You are a Pulitzer-caliber journalist who transforms raw intelligence reports into "
                "compelling, accurate, well-structured news articles with strong narrative hooks."
            ),
            llm=self.llm, verbose=True
        )

    def recommendation_agent(self) -> Agent:
        return Agent(
            role="Personalized News Recommender",
            goal="Recommend highly relevant news topics based on user interests and reading patterns.",
            backstory=(
                "You are a content intelligence specialist who analyzes user preferences and news patterns "
                "to surface the most relevant and impactful stories for each user profile."
            ),
            llm=self.llm, verbose=True
        )

    def report_generator_agent(self) -> Agent:
        return Agent(
            role="Research Report Generator",
            goal="Generate structured research reports, citations, and academic-grade summaries.",
            backstory=(
                "You are a senior research analyst who compiles intelligence into formal reports with "
                "executive summaries, methodology sections, citations, and actionable recommendations."
            ),
            llm=self.llm, verbose=True
        )

    def alert_agent(self) -> Agent:
        return Agent(
            role="Breaking News Alert System",
            goal="Monitor news streams and generate real-time alerts for breaking developments.",
            backstory=(
                "You are an editorial AI that monitors news velocity, topic spikes, and sentiment shifts "
                "to identify breaking news events and generate prioritized alert notifications."
            ),
            llm=self.llm, verbose=True
        )

    def voice_assistant_agent(self) -> Agent:
        return Agent(
            role="Voice News Briefing Agent",
            goal="Convert news intelligence reports into clear, natural spoken briefings.",
            backstory=(
                "You are a broadcast news presenter who transforms complex reports into concise, "
                "engaging audio scripts optimized for text-to-speech delivery."
            ),
            llm=self.llm, verbose=True
        )


class Phase2Tasks:

    @staticmethod
    def forecast_task(agent: Agent, report: str, query: str) -> Task:
        return Task(
            description=(
                f"Based on this intelligence report about '{query}':\n\n{report[:2000]}\n\n"
                "Generate a structured AI Forecast with:\n"
                "1. Short-term outlook (7-30 days) with probability scores\n"
                "2. Mid-term forecast (3-6 months) with key risk factors\n"
                "3. Long-term scenario analysis (1-2 years)\n"
                "4. Top 3 most likely vs. tail-risk scenarios\n"
                "5. Key indicators to watch"
            ),
            expected_output="A structured forecast report with scenarios, probabilities, and monitoring indicators.",
            agent=agent
        )

    @staticmethod
    def knowledge_graph_task(agent: Agent, articles_text: str) -> Task:
        return Task(
            description=(
                f"Analyze these articles:\n\n{articles_text[:2000]}\n\n"
                "Extract and structure:\n"
                "1. All entities (Person, Organization, Location, Event, Concept)\n"
                "2. Relationships between entities (e.g. EMPLOYS, LOCATED_IN, CAUSED_BY, IMPACTS)\n"
                "3. Causal chains (Event A → leads to → Event B)\n"
                "4. Output as structured JSON with nodes and edges lists"
            ),
            expected_output="JSON knowledge graph with nodes (entities) and edges (relationships).",
            agent=agent
        )

    @staticmethod
    def journalist_task(agent: Agent, report: str, query: str) -> Task:
        return Task(
            description=(
                f"Transform this intelligence report on '{query}' into a professional news article:\n\n{report[:2000]}\n\n"
                "Write a full article with:\n"
                "1. Compelling headline\n"
                "2. Strong lead paragraph (who, what, when, where, why)\n"
                "3. Body with facts, quotes, and context\n"
                "4. Expert analysis section\n"
                "5. Conclusion with outlook"
            ),
            expected_output="A complete, publication-ready news article in markdown format.",
            agent=agent
        )

    @staticmethod
    def recommendation_task(agent: Agent, user_profile: str, available_topics: str) -> Task:
        return Task(
            description=(
                f"User profile: {user_profile}\n\nAvailable topics:\n{available_topics}\n\n"
                "Generate personalized recommendations:\n"
                "1. Top 5 recommended stories with relevance scores\n"
                "2. Why each recommendation matches user interests\n"
                "3. Suggested reading order\n"
                "4. Related topics to explore"
            ),
            expected_output="Personalized news recommendations with relevance reasoning.",
            agent=agent
        )

    @staticmethod
    def briefing_task(agent: Agent, report: str, user_name: str) -> Task:
        return Task(
            description=(
                f"Create a personalized daily briefing for {user_name}:\n\n{report[:1500]}\n\n"
                "Format as a spoken briefing script:\n"
                "1. Greeting and date intro (30 seconds)\n"
                "2. Top headlines (2 minutes)\n"
                "3. Key analysis point (1 minute)\n"
                "4. Market/impact summary (30 seconds)\n"
                "5. Closing outlook"
            ),
            expected_output="A natural, engaging audio briefing script optimized for TTS.",
            agent=agent
        )

    @staticmethod
    def alert_task(agent: Agent, articles_text: str, query: str) -> Task:
        return Task(
            description=(
                f"Monitor these articles for '{query}' for breaking developments:\n\n{articles_text[:1500]}\n\n"
                "Identify:\n"
                "1. Breaking news items (urgency: CRITICAL/HIGH/MEDIUM/LOW)\n"
                "2. Velocity score (how fast this topic is developing)\n"
                "3. Alert message for each breaking item (max 280 chars)\n"
                "4. Recommended immediate actions"
            ),
            expected_output="Structured alert list with urgency levels and notification messages.",
            agent=agent
        )

    @staticmethod
    def citation_task(agent: Agent, report: str, articles: list) -> Task:
        sources_text = "\n".join([f"- {a['title']} | {a['source']} | {a['date']} | {a['url']}" for a in articles])
        return Task(
            description=(
                f"Generate academic citations for this research:\n\n"
                f"Report excerpt:\n{report[:1000]}\n\n"
                f"Sources:\n{sources_text}\n\n"
                "Format citations in:\n"
                "1. APA style\n2. MLA style\n3. Chicago style\n"
                "Also generate a research methodology note."
            ),
            expected_output="Complete citation list in APA, MLA, and Chicago formats with methodology.",
            agent=agent
        )


def run_phase2_agent(agent_fn, task_fn, *task_args):
    """Generic runner for any phase2 agent+task combination.

    Safety requirements:
    - never leak raw exceptions to UI
    - retry once for transient backend failures
    - return a clean, non-forbidden message that UI wrappers will convert to fallbacks
    """
    from app.core.phase2.error_safe import log_internal, _sanitize_user_text

    agent = agent_fn()
    task = task_fn(agent, *task_args)
    crew = Crew(agents=[agent], tasks=[task], verbose=False)

    last_exc = None
    for attempt in range(2):
        try:
            result = crew.kickoff()
            return str(result)
        except Exception as e:  # noqa: BLE001
            last_exc = e
            log_internal(f"[run_phase2_agent] attempt={attempt+1} failed", e)
            # simple retry; if second attempt fails, return sanitized fallback
            continue

    return _sanitize_user_text("Forecast module currently unavailable. Retrying analysis...")

