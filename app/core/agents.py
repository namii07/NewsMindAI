from crewai import Agent, Task, Crew, Process
from app.config import get_crewai_llm

class NewsMindAgents:
    def __init__(self):
        self.llm = get_crewai_llm()

    def collector_agent(self) -> Agent:
        return Agent(
            role="Multi-Source News Collector",
            goal="Identify and aggregate relevant news articles, press releases, and publications about a specific topic.",
            backstory=(
                "You are an expert news librarian. You specialize in scanning global media outlets, "
                "RSS feeds, and search indexes to collect comprehensive coverage on any given topic. "
                "You select articles from diverse sources to ensure balanced analysis."
            ),
            llm=self.llm,
            verbose=True
        )

    def summarizer_agent(self) -> Agent:
        return Agent(
            role="Executive News Summarizer",
            goal="Synthesize complex articles into short, detailed, and executive-level summaries.",
            backstory=(
                "You are a seasoned editor. You cut through fluff and summarize news articles. "
                "You provide three distinct levels of summaries: Short (bullet points), "
                "Detailed (narrative breakdown), and Executive (high-level impact analysis)."
            ),
            llm=self.llm,
            verbose=True
        )

    def fact_verification_agent(self) -> Agent:
        return Agent(
            role="Fact Verification Specialist",
            goal="Cross-check claims, identify factual contradictions across articles, and verify source allegations.",
            backstory=(
                "You are a meticulous investigative fact-checker. You verify assertions made in articles, "
                "highlight where sources contradict each other (e.g. conflicting percentages, dates, or causes), "
                "and flag potential misinformation with logical reasoning."
            ),
            llm=self.llm,
            verbose=True
        )

    def bias_detection_agent(self) -> Agent:
        return Agent(
            role="Media Bias Analyst",
            goal="Identify political slant, emotional language, sensationalism, and assess overall source credibility.",
            backstory=(
                "You are an expert in media linguistics and political science. You analyze text for bias, "
                "identifying if it is Left-leaning, Center, or Right-leaning. You score sensationalism and emotional tone, "
                "explaining how language choices affect objectivity."
            ),
            llm=self.llm,
            verbose=True
        )

    def sentiment_analysis_agent(self) -> Agent:
        return Agent(
            role="Sentiment and Tone Analyst",
            goal="Determine the emotional sentiment distribution (positive, negative, neutral) and primary emotional triggers.",
            backstory=(
                "You are a psychological analyst specializing in text sentiment. You extract emotional triggers, "
                "rate the intensity of fear, hope, anger, or optimism in articles, and provide a clear sentiment breakdown."
            ),
            llm=self.llm,
            verbose=True
        )

    def trend_analysis_agent(self) -> Agent:
        return Agent(
            role="Trend and Timeline Analyst",
            goal="Identify trending sub-topics, extract key entities, keywords, and construct a chronological event timeline.",
            backstory=(
                "You are a data intelligence analyst. You detect patterns over time, extract major entities "
                "(People, Places, Organizations), and structure a sequential timeline of events based on article details."
            ),
            llm=self.llm,
            verbose=True
        )

    def research_agent(self) -> Agent:
        return Agent(
            role="Lead Research Analyst",
            goal="Consolidate all findings (summaries, bias, facts, sentiment, timeline) into a unified, high-quality intelligence report.",
            backstory=(
                "You are a senior analyst for a think tank. You take raw intelligence reports from specialized agents "
                "and craft a cohesive, comprehensive, publication-grade News Intelligence Report. Your writing is clear, "
                "objective, and extremely professional."
            ),
            llm=self.llm,
            verbose=True
        )

    def answer_generation_agent(self) -> Agent:
        return Agent(
            role="Interactive News Q&A Assistant",
            goal="Answer user follow-up questions accurately and objectively, referencing facts in the retrieved articles.",
            backstory=(
                "You are a helpful and knowledgeable news researcher. You interact with users, helping them dive deeper "
                "into the news. You base your answers strictly on the facts retrieved, avoiding speculation."
            ),
            llm=self.llm,
            verbose=True
        )


class NewsMindTasks:
    @staticmethod
    def summarization_task(agent: Agent, articles_text: str) -> Task:
        return Task(
            description=(
                f"Analyze the following collected articles:\n\n{articles_text}\n\n"
                "Provide for each article:\n"
                "1. A short summary (2-3 bullet points)\n"
                "2. A detailed summary (1-2 paragraphs)\n"
                "3. An executive summary highlighting its primary impact."
            ),
            expected_output="A structured list containing short, detailed, and executive summaries for each article.",
            agent=agent
        )

    @staticmethod
    def verification_task(agent: Agent, articles_text: str) -> Task:
        return Task(
            description=(
                f"Verify the claims in the following articles:\n\n{articles_text}\n\n"
                "Task instructions:\n"
                "1. List all major claims or factual assertions.\n"
                "2. Cross-reference claims across articles to identify potential contradictions or conflicts (e.g. if one source reports X and another reports Y).\n"
                "3. Assign a confidence evaluation (Low, Medium, High) for the overall narrative stability, identifying any fake news warning indicators."
            ),
            expected_output="A claim verification analysis detailing verified facts, potential conflicts, and contradiction alerts.",
            agent=agent
        )

    @staticmethod
    def bias_task(agent: Agent, articles_text: str) -> Task:
        return Task(
            description=(
                f"Evaluate the media bias in the following articles:\n\n{articles_text}\n\n"
                "Identify:\n"
                "1. Political slant (Left, Center-Left, Center, Center-Right, Right) for each source.\n"
                "2. Sensationalism score (1 to 10) and examples of loaded or emotional language.\n"
                "3. Overall source credibility based on objective styling versus opinionated writing."
            ),
            expected_output="A detailed media bias assessment covering slant, sensationalism, and credibility arguments.",
            agent=agent
        )

    @staticmethod
    def sentiment_task(agent: Agent, articles_text: str) -> Task:
        return Task(
            description=(
                f"Analyze the sentiment and emotional tone of these articles:\n\n{articles_text}\n\n"
                "Extract:\n"
                "1. Overall sentiment profile (Positive, Negative, Neutral) with percentage estimates.\n"
                "2. Emotional triggers present (e.g. fear-mongering, optimism, urgency).\n"
                "3. The primary tone of the reporting (objective, alarmed, critical, supportive)."
            ),
            expected_output="A comprehensive sentiment distribution and emotional trigger breakdown.",
            agent=agent
        )

    @staticmethod
    def trend_and_timeline_task(agent: Agent, articles_text: str) -> Task:
        return Task(
            description=(
                f"Analyze the following text to extract trends, entities, and timelines:\n\n{articles_text}\n\n"
                "Perform:\n"
                "1. Extraction of key Named Entities (People, Organizations, Locations).\n"
                "2. Detection of trending themes or keywords.\n"
                "3. Assembly of a chronological timeline of events mentioned across the articles (with dates and event descriptions)."
            ),
            expected_output="An entity list, trending themes summary, and a chronological timeline of events.",
            agent=agent
        )

    @staticmethod
    def research_task(agent: Agent, summaries: str, facts: str, bias: str, sentiment: str, timeline: str, query: str) -> Task:
        return Task(
            description=(
                f"Synthesize the following research inputs for the query '{query}':\n\n"
                f"=== SUMMARIES ===\n{summaries}\n\n"
                f"=== VERIFIED FACTS & CONFLICTS ===\n{facts}\n\n"
                f"=== BIAS ANALYSIS ===\n{bias}\n\n"
                f"=== SENTIMENT ANALYSIS ===\n{sentiment}\n\n"
                f"=== TRENDS & TIMELINE ===\n{timeline}\n\n"
                "Generate a premium-quality, publication-grade Final AI Intelligence Report. "
                "The report MUST include these sections:\n"
                "- Executive Briefing\n"
                "- Topic Overview\n"
                "- Unified Multi-Perspective Summary (Short, Detailed, Executive)\n"
                "- Fact-Checking & Contradiction Analysis (Warning level explanation)\n"
                "- Media Bias & Source Credibility Assessment\n"
                "- Public Sentiment & Emotional Tone Dashboard\n"
                "- Chronological Event Timeline\n"
                "- Strategic Outlook & Forecasting"
            ),
            expected_output="A beautiful, comprehensive, markdown-formatted News Intelligence Report.",
            agent=agent
        )
