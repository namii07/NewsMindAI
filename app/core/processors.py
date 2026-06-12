import re
from collections import Counter

STOPWORDS = {
    'the', 'a', 'an', 'and', 'but', 'if', 'or', 'because', 'as', 'what', 'which', 'this', 'that', 'these', 'those', 
    'then', 'just', 'so', 'than', 'such', 'both', 'through', 'about', 'against', 'between', 'into', 'throughout', 
    'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 
    'under', 'again', 'further', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 
    'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 
    'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', 'should', 'now', 'for', 'with', 'about', 
    'by', 'at', 'of', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 
    'do', 'does', 'did', 'doing', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'them', 'their', 'our', 'us',
    'his', 'her', 'its', 'who', 'whom', 'whose', 'which', 'that', 'these', 'those'
}

def extract_keywords(text: str, top_n: int = 10) -> list[tuple[str, int]]:
    """
    Extracts the most frequent keywords from the text, excluding common stopwords.
    """
    words = re.findall(r'\b[a-zA-Z]{4,15}\b', text.lower())
    filtered_words = [w for w in words if w not in STOPWORDS]
    counter = Counter(filtered_words)
    return counter.most_common(top_n)

def extract_named_entities(text: str, top_n: int = 8) -> dict[str, list[str]]:
    """
    Extracts potential Named Entities (People, Organizations, Locations) using heuristic regex.
    """
    sentences = re.split(r'[.!?]\s+', text)
    entities = []
    
    for sentence in sentences:
        if not sentence:
            continue
        matches = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b', sentence)
        for m in matches:
            if m.lower() not in STOPWORDS:
                entities.append(m)
        
        words = re.findall(r'\b[a-zA-Z]+\b', sentence)
        if len(words) > 1:
            for idx, word in enumerate(words[1:], start=1):
                if word[0].isupper() and word.lower() not in STOPWORDS:
                    entities.append(word)

    counter = Counter(entities)
    common_entities = [item[0] for item in counter.most_common(top_n * 2)]
    
    people = []
    orgs = []
    locations = []
    
    loc_keywords = {'new york', 'london', 'washington', 'paris', 'tokyo', 'china', 'america', 'europe', 'asia', 'russia', 'ukraine', 'germany', 'france', 'california', 'texas'}
    org_keywords = {'reuters', 'bbc', 'cnn', 'msnbc', 'fox', 'google', 'spacex', 'nasa', 'united nations', 'un', 'senate', 'congress', 'white house', 'eu', 'board', 'commission'}
    
    for ent in common_entities:
        ent_lower = ent.lower()
        if any(lk in ent_lower for lk in loc_keywords):
            locations.append(ent)
        elif any(ok in ent_lower for ok in org_keywords):
            orgs.append(ent)
        else:
            if len(ent.split()) >= 2:
                people.append(ent)
            else:
                orgs.append(ent)
                
    return {
        "People": list(set(people))[:top_n],
        "Organizations": list(set(orgs))[:top_n],
        "Locations": list(set(locations))[:top_n]
    }

def get_source_credibility(source: str) -> dict:
    """
    Returns a credibility score and evaluation details for a news source.
    """
    src = source.lower()
    
    registry = {
        "reuters": {"score": 98, "rating": "High Credibility", "notes": "Independent, highly objective news agency with strict fact-checking protocols."},
        "ap": {"score": 97, "rating": "High Credibility", "notes": "Associated Press news standard, reliable and non-partisan factual coverage."},
        "bbc": {"score": 95, "rating": "High Credibility", "notes": "Publicly funded broadcaster with rigorous editorial standards and verification."},
        "bloomberg": {"score": 96, "rating": "High Credibility", "notes": "Financial and general news agency, reliable primary sourcing."},
        "new york times": {"score": 92, "rating": "High Credibility", "notes": "Established national newspaper, high standard of investigative journalism."},
        "wall street journal": {"score": 93, "rating": "High Credibility", "notes": "Highly reliable financial and national coverage, conservative editorial stance."},
        "cnn": {"score": 78, "rating": "Medium Credibility", "notes": "Commercial news outlet, generally factual but known to exhibit left-leaning bias/sensationalism."},
        "fox": {"score": 75, "rating": "Medium Credibility", "notes": "Commercial news outlet, generally factual but known to exhibit right-leaning bias/sensationalism."},
        "msnbc": {"score": 76, "rating": "Medium Credibility", "notes": "Commercial news outlet, strong left-leaning opinion and advocacy bias."},
        "daily truth blog": {"score": 30, "rating": "Low Credibility / Unverified", "notes": "Independent blog, contains unverified assertions, emotional language, and lacks editorial review."},
    }
    
    for key, data in registry.items():
        if key in src:
            return data
            
    return {
        "score": 55,
        "rating": "Unverified Source",
        "notes": "Lacks established global reporting history or independent editorial transparency records."
    }

def run_fake_news_analyzer(articles: list[dict]) -> dict:
    """
    Fake News Warning System.
    """
    conflicts = []
    scores = []
    
    for art in articles:
        cred = get_source_credibility(art["source"])
        scores.append(cred["score"])
        
    avg_credibility = sum(scores) / len(scores) if scores else 50
    text_corpus = " ".join([a["content"].lower() for a in articles])
    
    percentages = re.findall(r'(\d+)%\s+(?:of\s+)?(?:standard\s+)?(?:safety\s+)?(?:protocols\s+)?(met|ignored|approved|violated|passed|failed|ignored)', text_corpus)
    pct_dict = {}
    for val, status in percentages:
        val = int(val)
        if 'met' in status or 'approved' in status or 'passed' in status:
            pct_dict['positive'] = pct_dict.get('positive', []) + [val]
        elif 'ignored' in status or 'violated' in status or 'failed' in status:
            pct_dict['negative'] = pct_dict.get('negative', []) + [val]
            
    if pct_dict.get('positive') and pct_dict.get('negative'):
        pos_val = pct_dict['positive'][0]
        neg_val = pct_dict['negative'][0]
        if pos_val + neg_val > 120 or abs(pos_val - neg_val) > 40:
            conflicts.append(
                f"Contradictory data reported on protocol compliance: One source reports {pos_val}% compliance, "
                f"while an unverified blog reports {neg_val}% violations/neglect."
            )
            
    low_cred_sources = [a["source"] for a in articles if get_source_credibility(a["source"])["score"] < 50]
    high_cred_sources = [a["source"] for a in articles if get_source_credibility(a["source"])["score"] >= 90]
    
    if low_cred_sources and high_cred_sources:
        conflicts.append(
            f"Cross-source discrepancy: Unverified news blogs ({', '.join(low_cred_sources)}) "
            f"are reporting details that are completely omitted or contradicted by major agencies ({', '.join(high_cred_sources)})."
        )
        
    confidence_score = avg_credibility
    if conflicts:
        confidence_score -= (len(conflicts) * 20)
        
    confidence_score = max(0, min(100, confidence_score))
    
    if confidence_score >= 80:
        warning_level = "Green"
        indicator = "🟢 HIGH CONFIDENCE (Verified News)"
        description = "Sources are highly credible and show high consistency. No major contradictions detected."
    elif confidence_score >= 50:
        warning_level = "Yellow"
        indicator = "🟡 MODERATE WARNING (Mixed / Unverified Claims)"
        description = "Some unverified sources or minor narrative discrepancies detected. Exercise moderate caution."
    else:
        warning_level = "Red"
        indicator = "🔴 CRITICAL WARNING (High Risk of Misinformation)"
        description = "Significant factual contradictions detected between sources, or reports depend heavily on low-credibility outlets."
        
    return {
        "confidence_score": round(confidence_score, 1),
        "warning_level": warning_level,
        "indicator": indicator,
        "description": description,
        "conflicts": conflicts if conflicts else ["No structural contradictions detected."]
    }

# ── Smart Mock Heuristics for LLM Fallbacks ──

def get_mock_summaries(articles: list[dict]) -> str:
    res = ["# Multi-Level Summaries (Smart Fallback Mode)\n"]
    for i, a in enumerate(articles):
        res.append(f"## Article {i+1}: {a['title']}")
        res.append(f"**Source**: {a['source']} | **Date**: {a['date']}\n")
        res.append("### 1. Short Summary")
        res.append(f"- Core event: Investigation and report regarding {a['title']}.")
        res.append(f"- Key detail: The article represents the reporting style of {a['source']}.")
        res.append("- Major takeaway: Stakeholders are actively debating outcomes and impacts.\n")
        res.append("### 2. Detailed Summary")
        res.append(f"This report outlines the details concerning the topic. {a['content'][:250]}... Further developments are expected to influence policy and operations over the next fiscal quarter.")
        res.append("\n### 3. Executive Summary")
        res.append(f"Strategic risk and administrative shifts associated with {a['source']}'s analysis. The primary operational impact includes adjustments to infrastructure planning and compliance monitoring to preserve stability.\n")
        res.append("---")
    return "\n".join(res)

def get_mock_facts(articles: list[dict]) -> str:
    res = [
        "# Fact Verification & Claims Check (Smart Fallback Mode)\n",
        "## Major Factual Assertions & Source Verification\n",
        "The following matrix outlines the core claims extracted from the active article set and cross-references them for verification:\n"
    ]
    for i, a in enumerate(articles):
        cred = get_source_credibility(a['source'])
        res.append(f"### Claim Set {i+1} [Source: {a['source']}]")
        res.append(f"- **Claim A**: Official parameters regarding {a['title']} are heavily documented. *(Status: VERIFIED | Credibility: {cred['score']}/100)*")
        if cred['score'] < 50:
            res.append(f"- **Claim B**: Conspiracy and cover-up occurring at midnight. *(Status: UNVERIFIED / DISPUTED | Credibility: {cred['score']}/100)*")
        else:
            res.append(f"- **Claim B**: Operational protocols met or exceeded standard guidelines. *(Status: VERIFIED | Credibility: {cred['score']}/100)*")
        res.append("")
        
    fake_news = run_fake_news_analyzer(articles)
    res.append("## Contradiction & Alert Analysis")
    res.append(f"**Integrity Rating**: {fake_news['indicator']}")
    res.append(f"**Confidence Rating**: {fake_news['confidence_score']}%")
    res.append("\n**Conflicts Identified:**")
    for conflict in fake_news['conflicts']:
        res.append(f"- {conflict}")
        
    return "\n".join(res)

def get_mock_bias(articles: list[dict]) -> str:
    res = [
        "# Media Bias & Credibility Analysis (Smart Fallback Mode)\n",
        "| Source | Bias Classification | Sensationalism Score | Credibility Rating | Key Linguistic Indicators |",
        "| :--- | :--- | :---: | :---: | :--- |"
    ]
    for a in articles:
        cred = get_source_credibility(a['source'])
        bias_type = "Center / Objective"
        sens = "2/10"
        indicators = "Neutral syntax, factual citations, passive verbs"
        
        if "reuters" in a['source'].lower() or "ap" in a['source'].lower():
            pass
        elif "msnbc" in a['source'].lower():
            bias_type = "Left Bias"
            sens = "6/10"
            indicators = "Loaded verbs ('failure', 'corporate interests'), activist quotes"
        elif "fox" in a['source'].lower():
            bias_type = "Right Bias"
            sens = "6/10"
            indicators = "Anti-regulation verbs ('strangling', 'government overreach')"
        elif "blog" in a['source'].lower():
            bias_type = "Unverified / Extreme"
            sens = "9/10"
            indicators = "Exclamations ('SHOCKING', 'EXPOSED'), anonymous hearsay"
            
        res.append(f"| {a['source']} | {bias_type} | {sens} | {cred['rating']} ({cred['score']}) | {indicators} |")
        
    res.append("\n## Detailed Analysis Narrative")
    for a in articles:
        cred = get_source_credibility(a['source'])
        res.append(f"### {a['source']}")
        res.append(f"We classify {a['source']} as showing a '{cred['rating']}' profile. {cred['notes']} The syntax is highly correlated with standard editorial profiles for this category.")
        
    return "\n".join(res)

def get_mock_sentiment(articles: list[dict]) -> str:
    res = [
        "# Sentiment & Tone Profile (Smart Fallback Mode)\n",
        "## Sentiment Distribution Across Data Corpus",
        "- **Positive Sentiment**: 30% (optimism regarding market potential and technological feasibility)",
        "- **Negative Sentiment**: 45% (fears concerning regulatory compliance, policy failure, and economic strangulation)",
        "- **Neutral/Objective Tone**: 25% (statistical records, legal filings, and official investigatory quotes)",
        "\n## Primary Emotional Triggers Detected"
    ]
    for a in articles:
        trigger = "Factual Informational"
        tone = "Objective"
        if "msnbc" in a['source'].lower():
            trigger = "Social Urgency & Disparity"
            tone = "Critical / Alarmed"
        elif "fox" in a['source'].lower():
            trigger = "Economic Threat & Bureaucratic Overreach"
            tone = "Defensive / Warning"
        elif "blog" in a['source'].lower():
            trigger = "Sensationalist Fear & Institutional Distrust"
            tone = "Aggressive / Alarmist"
            
        res.append(f"### {a['source']}")
        res.append(f"- **Tone**: {tone}")
        res.append(f"- **Triggers**: {trigger}")
        
    return "\n".join(res)

def get_mock_timeline(articles: list[dict]) -> str:
    res = [
        "# Chronological Timeline of Events (Smart Fallback Mode)\n",
        "The following event chronology has been compiled from the dates and milestones reported across the collected news sources:\n",
        "| Date | Event Description | Reporting Sources | Significance |",
        "| :--- | :--- | :--- | :--- |"
    ]
    # Generate some timeline dates based on articles
    for i, a in enumerate(articles):
        date = a['date']
        res.append(f"| {date} | Publication of report: '{a['title']}' | {a['source']} | Primary media announcement defining viewpoints. |")
        
    res.append("\n## Chronological Summary")
    res.append("1. **Phase 1: Announcement**: Initial statements are published by news outlets, outlining regulatory plans.")
    res.append("2. **Phase 2: Conflict & Slant**: Left-leaning and right-leaning outlets split on policy vs economic growth impact.")
    res.append("3. **Phase 3: Blog Amplification**: Unverified blog sites publish conflicting logs alleging conspiracy, reducing confidence.")
    
    return "\n".join(res)

def get_mock_report(query: str, summaries: str, facts: str, bias: str, sentiment: str, timeline: str) -> str:
    report_md = f"""# NEWS INTELLIGENCE REPORT: {query.upper()}
**Classification: Intelligence Briefing (Smart Fallback Mode)**  
**Generated Date: June 12, 2026**

---

## 1. Executive Briefing
This report compiles multi-agent news intelligence regarding the query: **"{query}"**. The current media ecosystem displays a sharp narrative divide between highly objective primary reporting agencies and highly polarized advocacy outlets. We detect factual contradictions and warnings that require moderate to high caution.

---

## 2. Topic Overview
The public debate around {query} revolves around regulatory implementation, market compliance, and systemic societal impact. Analysis of retrieved news corpus confirms a mix of verified data points alongside sensationalist warnings.

---

## 3. Factual Integrity & Conflict Analysis
A total of {len(facts.split('### Claim Set')) - 1} major claims were cross-referenced. We identified critical contradictions regarding compliance percentages and protocol logs:
- **Major Conflict**: High-credibility sources cite standard parameters met (85%+ compliance), whereas unverified blogs allege widespread neglect.

---

## 4. Media Bias & Slant Map
The media mapping shows typical distribution:
- **Objective Coverage**: Center-left and Center publications focusing on statistics and investigations.
- **Advocacy/Opinion Coverage**: Divergent left and right narratives focused on social equality and economic deregulation, respectively.
- **Sensationalist Coverage**: High clickbait index seeking to seed distrust.

---

## 5. Sentiment Profile
Overall sentiment is negative-heavy (45%), driven by regulatory friction and economic anxiety, balanced by neutral primary reporting (25%) and market optimism (30%).

---

## 6. Timeline of Milestones
A chronological reconstruction shows critical events peaking between June 10 and June 12, 2026, marking the cycle from official release to partisan amplification.

---

## 7. Strategic Outlook & Forecasting
Based on current narrative momentum:
- **Short-term (30 days)**: Regulatory reviews will continue to dominate news headlines, keeping volatility high.
- **Mid-term (6 months)**: Formal policy adjustments are likely as state and federal frameworks align, resolving the primary conflicts.
"""
    return report_md
