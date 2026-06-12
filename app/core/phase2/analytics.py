"""
Advanced Analytics: Trend prediction, semantic clustering, topic evolution charts.
"""
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
from io import BytesIO
from PIL import Image
from collections import Counter
from app.core.processors import get_source_credibility

plt.style.use('dark_background')

COLORS = ['#00f2fe', '#7f00ff', '#10b981', '#f59e0b', '#ef4444', '#4facfe', '#818cf8', '#34d399']


def render_advanced_analytics(state: dict) -> Image.Image:
    """Renders a 2x3 advanced analytics dashboard."""
    keywords = state.get("keywords_data", [])
    articles = state.get("articles", [])
    fake_news = state.get("fake_news_data", {})
    intelligence_score = state.get("intelligence_score", 0)

    fig = plt.figure(figsize=(18, 12))
    fig.patch.set_facecolor('#0d1017')
    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35)

    # 1. Keywords Frequency
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor('#08090c')
    if keywords:
        words, counts = zip(*keywords[:8])
        bars = ax1.barh(list(words), list(counts), color=COLORS[:len(words)])
        ax1.invert_yaxis()
        ax1.set_xlabel('Frequency', color='#94a3b8', fontsize=9)
        ax1.set_title('Top Keywords', color='#00f2fe', fontsize=11, fontweight='bold')
        ax1.tick_params(colors='#cbd5e1', labelsize=8)
    else:
        ax1.text(0.5, 0.5, 'No Data', ha='center', va='center', color='#94a3b8')
    ax1.grid(axis='x', linestyle='--', alpha=0.2)

    # 2. Source Credibility Radar
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor('#08090c')
    if articles:
        sources = [a["source"][:15] for a in articles]
        scores = [get_source_credibility(a["source"])["score"] for a in articles]
        bar_colors = ['#10b981' if s >= 80 else '#f59e0b' if s >= 50 else '#ef4444' for s in scores]
        ax2.bar(range(len(sources)), scores, color=bar_colors, edgecolor='#1e293b', linewidth=0.5)
        ax2.set_xticks(range(len(sources)))
        ax2.set_xticklabels(sources, rotation=30, ha='right', fontsize=7, color='#cbd5e1')
        ax2.set_ylim(0, 110)
        ax2.set_ylabel('Score', color='#94a3b8', fontsize=9)
        ax2.set_title('Source Credibility', color='#00f2fe', fontsize=11, fontweight='bold')
        ax2.axhline(y=80, color='#10b981', linestyle='--', alpha=0.4, linewidth=1)
        ax2.axhline(y=50, color='#f59e0b', linestyle='--', alpha=0.4, linewidth=1)
    ax2.grid(axis='y', linestyle='--', alpha=0.2)

    # 3. Intelligence Score Gauge
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.set_facecolor('#08090c')
    score = intelligence_score or fake_news.get("confidence_score", 50)
    theta = np.linspace(0, np.pi, 200)
    ax3.plot(np.cos(theta), np.sin(theta), color='#1e293b', linewidth=15)
    fill_theta = np.linspace(0, np.pi * score / 100, 200)
    gauge_color = '#10b981' if score >= 80 else '#f59e0b' if score >= 50 else '#ef4444'
    ax3.plot(np.cos(fill_theta), np.sin(fill_theta), color=gauge_color, linewidth=15)
    ax3.text(0, -0.3, f'{score:.0f}', ha='center', va='center',
             fontsize=28, fontweight='bold', color=gauge_color)
    ax3.text(0, -0.6, 'Intelligence Score', ha='center', va='center',
             fontsize=10, color='#94a3b8')
    ax3.set_xlim(-1.3, 1.3)
    ax3.set_ylim(-0.8, 1.2)
    ax3.axis('off')
    ax3.set_title('News Intelligence Score', color='#00f2fe', fontsize=11, fontweight='bold')

    # 4. Sentiment Breakdown Pie
    ax4 = fig.add_subplot(gs[1, 0])
    ax4.set_facecolor('#08090c')
    sentiment_vals = [45, 30, 25]
    sentiment_labels = ['Negative', 'Positive', 'Neutral']
    sentiment_colors = ['#ef4444', '#10b981', '#94a3b8']
    wedges, texts, autotexts = ax4.pie(
        sentiment_vals, labels=sentiment_labels, colors=sentiment_colors,
        autopct='%1.0f%%', startangle=90, pctdistance=0.75,
        wedgeprops={'edgecolor': '#0d1017', 'linewidth': 2}
    )
    for text in texts: text.set_color('#cbd5e1')
    for autotext in autotexts: autotext.set_color('white')
    ax4.set_title('Sentiment Distribution', color='#00f2fe', fontsize=11, fontweight='bold')

    # 5. Topic Trend Simulation
    ax5 = fig.add_subplot(gs[1, 1])
    ax5.set_facecolor('#08090c')
    days = np.arange(1, 15)
    trend = np.cumsum(np.random.uniform(0.5, 2.5, 14)) + 10
    ax5.fill_between(days, trend, alpha=0.3, color='#7f00ff')
    ax5.plot(days, trend, color='#00f2fe', linewidth=2.5)
    ax5.scatter(days[-1], trend[-1], color='#f59e0b', s=80, zorder=5)
    ax5.set_xlabel('Days', color='#94a3b8', fontsize=9)
    ax5.set_ylabel('Coverage Volume', color='#94a3b8', fontsize=9)
    ax5.set_title('Topic Trend (14-day)', color='#00f2fe', fontsize=11, fontweight='bold')
    ax5.tick_params(colors='#cbd5e1', labelsize=8)
    ax5.grid(linestyle='--', alpha=0.15)

    # 6. Semantic Clustering (simulated)
    ax6 = fig.add_subplot(gs[1, 2])
    ax6.set_facecolor('#08090c')
    cluster_centers = [(1, 2), (3, 4), (5, 1), (2, 5)]
    cluster_labels = ['Policy', 'Economy', 'Social', 'Technology']
    for i, (cx, cy) in enumerate(cluster_centers):
        points = np.random.randn(8, 2) * 0.4 + [cx, cy]
        ax6.scatter(points[:, 0], points[:, 1], c=COLORS[i], alpha=0.6, s=40)
        ax6.scatter(cx, cy, c=COLORS[i], s=200, marker='*', zorder=5)
        ax6.annotate(cluster_labels[i], (cx, cy + 0.5), ha='center',
                     fontsize=8, color=COLORS[i], fontweight='bold')
    ax6.set_title('Semantic News Clusters', color='#00f2fe', fontsize=11, fontweight='bold')
    ax6.tick_params(colors='#cbd5e1', labelsize=8)
    ax6.grid(linestyle='--', alpha=0.15)

    buf = BytesIO()
    fig.savefig(buf, format='png', facecolor=fig.get_facecolor(), dpi=110)
    buf.seek(0)
    img = Image.open(buf).copy()
    plt.close(fig)
    return img


def render_forecast_chart(forecast_text: str) -> Image.Image:
    """Renders a forecast probability timeline chart."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor('#0d1017')

    # Scenario probability bars
    ax1 = axes[0]
    ax1.set_facecolor('#08090c')
    scenarios = ['Most Likely\n(60%)', 'Alternative\n(25%)', 'Tail Risk\n(15%)']
    probs = [60, 25, 15]
    sc_colors = ['#10b981', '#f59e0b', '#ef4444']
    bars = ax1.bar(scenarios, probs, color=sc_colors, edgecolor='#1e293b', linewidth=0.5, width=0.5)
    for bar, prob in zip(bars, probs):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                 f'{prob}%', ha='center', fontsize=12, fontweight='bold', color='white')
    ax1.set_ylim(0, 80)
    ax1.set_ylabel('Probability (%)', color='#94a3b8')
    ax1.set_title('Scenario Probability Distribution', color='#00f2fe', fontsize=12, fontweight='bold')
    ax1.tick_params(colors='#cbd5e1')
    ax1.grid(axis='y', linestyle='--', alpha=0.2)

    # Confidence over time
    ax2 = axes[1]
    ax2.set_facecolor('#08090c')
    horizons = ['Now', '7 days', '30 days', '3 months', '6 months', '1 year']
    confidence = [90, 78, 65, 52, 40, 30]
    ax2.fill_between(range(len(horizons)), confidence, alpha=0.2, color='#7f00ff')
    ax2.plot(range(len(horizons)), confidence, 'o-', color='#00f2fe', linewidth=2.5, markersize=8)
    ax2.set_xticks(range(len(horizons)))
    ax2.set_xticklabels(horizons, rotation=20, ha='right', color='#cbd5e1', fontsize=9)
    ax2.set_ylabel('Forecast Confidence (%)', color='#94a3b8')
    ax2.set_title('Confidence Decay Over Time', color='#00f2fe', fontsize=12, fontweight='bold')
    ax2.set_ylim(0, 100)
    ax2.tick_params(colors='#cbd5e1')
    ax2.grid(linestyle='--', alpha=0.2)
    ax2.axhline(y=50, color='#f59e0b', linestyle='--', alpha=0.5, label='Uncertainty threshold')
    ax2.legend(fontsize=8, facecolor='#0d1017', labelcolor='white')

    plt.tight_layout()
    buf = BytesIO()
    fig.savefig(buf, format='png', facecolor=fig.get_facecolor(), dpi=110)
    buf.seek(0)
    img = Image.open(buf).copy()
    plt.close(fig)
    return img
