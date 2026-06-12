# Premium UI Stylesheet for NewsMind AI Pro

CSS_THEME = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Inter:wght@300;400;600;700&display=swap');

/* Main Container Styles */
.gradio-container {
    font-family: 'Outfit', 'Inter', -apple-system, sans-serif !important;
    background: radial-gradient(circle at 10% 20%, rgba(13, 15, 21, 1) 0%, rgba(8, 9, 12, 1) 90%) !important;
    color: #e2e8f0 !important;
    min-height: 100vh;
}

/* Glassmorphism Panel/Card design */
.gradio-container .block, .gradio-container .panel {
    background: rgba(20, 24, 33, 0.7) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4) !important;
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease !important;
}

/* Textboxes and Text Inputs */
.gradio-container textarea, .gradio-container input[type="text"], .gradio-container input[type="password"] {
    background: rgba(10, 12, 18, 0.9) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 10px !important;
    color: #f8fafc !important;
    font-family: 'Inter', sans-serif !important;
    transition: all 0.3s ease !important;
}

.gradio-container textarea:focus, .gradio-container input[type="text"]:focus {
    border-color: #00f2fe !important;
    box-shadow: 0 0 10px rgba(0, 242, 254, 0.25) !important;
    outline: none !important;
}

/* Tab styling with smooth gradient borders and active states */
.gradio-container .tab-nav {
    border-bottom: 2px solid rgba(255, 255, 255, 0.05) !important;
    margin-bottom: 20px !important;
    display: flex !important;
    gap: 8px !important;
}

.gradio-container .tab-nav button {
    background: transparent !important;
    border: none !important;
    color: #94a3b8 !important;
    font-weight: 600 !important;
    padding: 12px 20px !important;
    font-size: 15px !important;
    border-radius: 8px 8px 0 0 !important;
    transition: all 0.2s ease !important;
    cursor: pointer !important;
}

.gradio-container .tab-nav button.selected {
    color: #00f2fe !important;
    border-bottom: 3px solid #00f2fe !important;
    background: rgba(0, 242, 254, 0.05) !important;
    text-shadow: 0 0 8px rgba(0, 242, 254, 0.3) !important;
}

.gradio-container .tab-nav button:hover {
    color: #f8fafc !important;
    background: rgba(255, 255, 255, 0.03) !important;
}

/* Primary Neon Buttons */
.gradio-container button.primary-btn {
    background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%) !important;
    color: #08090c !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 12px 24px !important;
    cursor: pointer !important;
    box-shadow: 0 4px 15px rgba(0, 242, 254, 0.3) !important;
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
}

.gradio-container button.primary-btn:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(0, 242, 254, 0.5) !important;
}

.gradio-container button.primary-btn:active {
    transform: translateY(1px) !important;
}

/* Secondary/Refresh Buttons */
.gradio-container button.secondary-btn {
    background: rgba(30, 41, 59, 0.8) !important;
    color: #e2e8f0 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}

.gradio-container button.secondary-btn:hover {
    background: rgba(51, 65, 85, 0.9) !important;
    border-color: rgba(255, 255, 255, 0.2) !important;
    color: #f8fafc !important;
}

/* Fact Verification Warning Alert Badges */
.warning-badge-green {
    background: rgba(16, 185, 129, 0.1) !important;
    color: #10b981 !important;
    border: 1px solid rgba(16, 185, 129, 0.3) !important;
    padding: 12px !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.warning-badge-yellow {
    background: rgba(245, 158, 11, 0.1) !important;
    color: #f59e0b !important;
    border: 1px solid rgba(245, 158, 11, 0.3) !important;
    padding: 12px !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.warning-badge-red {
    background: rgba(239, 68, 68, 0.1) !important;
    color: #ef4444 !important;
    border: 1px solid rgba(239, 68, 68, 0.3) !important;
    padding: 12px !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    animation: pulse 2s infinite !important;
}

/* Pulse animation for high warning states */
@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4); }
    70% { box-shadow: 0 0 0 10px rgba(239, 68, 68, 0); }
    100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
}

/* Custom Markdown styling */
.gradio-container .prose h1 {
    font-size: 28px !important;
    font-weight: 800 !important;
    background: linear-gradient(to right, #00f2fe, #4facfe) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    margin-bottom: 20px !important;
}

.gradio-container .prose h2 {
    font-size: 20px !important;
    font-weight: 700 !important;
    color: #38bdf8 !important;
    margin-top: 24px !important;
    margin-bottom: 12px !important;
}

.gradio-container .prose h3 {
    font-size: 16px !important;
    font-weight: 600 !important;
    color: #818cf8 !important;
    margin-top: 16px !important;
    margin-bottom: 8px !important;
}

.gradio-container .prose p {
    color: #cbd5e1 !important;
    line-height: 1.6 !important;
    font-size: 15px !important;
}

.gradio-container .prose ul {
    list-style-type: square !important;
    margin-left: 20px !important;
    color: #cbd5e1 !important;
}

.gradio-container .prose li {
    margin-bottom: 6px !important;
}

/* Custom table design */
.custom-table {
    width: 100% !important;
    border-collapse: collapse !important;
    margin: 15px 0 !important;
}

.custom-table th {
    background: rgba(30, 41, 59, 0.5) !important;
    color: #38bdf8 !important;
    text-align: left !important;
    padding: 10px 15px !important;
    font-weight: 600 !important;
    border-bottom: 2px solid rgba(255, 255, 255, 0.1) !important;
}

.custom-table td {
    padding: 10px 15px !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
    color: #e2e8f0 !important;
}

/* Article Card elements */
.article-card {
    background: rgba(30, 41, 59, 0.4) !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    margin-bottom: 12px !important;
}

.article-card-title {
    font-weight: 700 !important;
    color: #f8fafc !important;
    font-size: 16px !important;
    margin-bottom: 4px !important;
}

.article-card-meta {
    font-size: 12px !important;
    color: #94a3b8 !important;
    display: flex !important;
    gap: 12px !important;
}

.article-card-meta span.source {
    color: #38bdf8 !important;
    font-weight: 600 !important;
}
"""
