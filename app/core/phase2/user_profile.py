"""
User Profile & Personalization system for NewsMind Phase 2.
"""
import json
import os
from datetime import datetime

PROFILES_DIR = "./app/data/profiles"


def _ensure_dir():
    os.makedirs(PROFILES_DIR, exist_ok=True)


def load_profile(user_id: str = "default") -> dict:
    _ensure_dir()
    path = os.path.join(PROFILES_DIR, f"{user_id}.json")
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return {
        "user_id": user_id,
        "name": "User",
        "interests": ["Technology", "Politics", "Economy"],
        "preferred_sources": ["Reuters", "BBC"],
        "reading_history": [],
        "alert_keywords": [],
        "briefing_time": "08:00",
        "language": "English",
        "created_at": datetime.now().isoformat()
    }


def save_profile(profile: dict):
    _ensure_dir()
    path = os.path.join(PROFILES_DIR, f"{profile['user_id']}.json")
    with open(path, 'w') as f:
        json.dump(profile, f, indent=2)


def update_reading_history(profile: dict, query: str, topics: list) -> dict:
    history = profile.get("reading_history", [])
    history.append({"query": query, "topics": topics, "timestamp": datetime.now().isoformat()})
    profile["reading_history"] = history[-50:]  # Keep last 50
    save_profile(profile)
    return profile


def get_personalized_recommendations(profile: dict, available_queries: list = None) -> list:
    interests = profile.get("interests", [])
    history = profile.get("reading_history", [])
    recent_topics = [item["query"] for item in history[-5:]]

    suggestions = []
    for interest in interests[:5]:
        suggestions.append({
            "topic": f"{interest} latest developments",
            "reason": f"Matches your interest in {interest}",
            "relevance": 90
        })
    if recent_topics:
        suggestions.append({
            "topic": f"Follow-up: {recent_topics[-1]}",
            "reason": "Based on your recent research",
            "relevance": 85
        })

    return suggestions[:6]


def format_profile_html(profile: dict) -> str:
    interests = ", ".join(profile.get("interests", []))
    sources = ", ".join(profile.get("preferred_sources", []))
    history_count = len(profile.get("reading_history", []))
    alerts = ", ".join(profile.get("alert_keywords", [])) or "None set"

    return f"""
    <div style="display: flex; flex-direction: column; gap: 16px;">
        <div style="background: linear-gradient(135deg, rgba(127,0,255,0.15), rgba(0,242,254,0.1));
                    border: 1px solid rgba(0,242,254,0.2); border-radius: 16px; padding: 24px;">
            <div style="font-size: 48px; text-align: center; margin-bottom: 12px;">👤</div>
            <h2 style="color: #00f2fe; text-align: center; margin: 0;">{profile.get('name', 'User')}</h2>
            <p style="color: #94a3b8; text-align: center; margin: 4px 0;">ID: {profile.get('user_id', 'default')}</p>
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
            <div style="background: rgba(15,23,42,0.5); border: 1px solid rgba(255,255,255,0.07);
                        border-radius: 12px; padding: 16px;">
                <div style="color: #7f00ff; font-weight: bold; margin-bottom: 8px;">🎯 Interests</div>
                <div style="color: #cbd5e1;">{interests}</div>
            </div>
            <div style="background: rgba(15,23,42,0.5); border: 1px solid rgba(255,255,255,0.07);
                        border-radius: 12px; padding: 16px;">
                <div style="color: #00f2fe; font-weight: bold; margin-bottom: 8px;">📰 Preferred Sources</div>
                <div style="color: #cbd5e1;">{sources}</div>
            </div>
            <div style="background: rgba(15,23,42,0.5); border: 1px solid rgba(255,255,255,0.07);
                        border-radius: 12px; padding: 16px;">
                <div style="color: #10b981; font-weight: bold; margin-bottom: 8px;">📚 Research History</div>
                <div style="color: #cbd5e1;">{history_count} queries analyzed</div>
            </div>
            <div style="background: rgba(15,23,42,0.5); border: 1px solid rgba(255,255,255,0.07);
                        border-radius: 12px; padding: 16px;">
                <div style="color: #f59e0b; font-weight: bold; margin-bottom: 8px;">🔔 Alert Keywords</div>
                <div style="color: #cbd5e1;">{alerts}</div>
            </div>
        </div>
    </div>
    """
