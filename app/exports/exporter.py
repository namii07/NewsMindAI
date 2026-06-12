"""
Export Engine: PDF, DOCX, PPTX, CSV exports for NewsMind Phase 2.
"""
import os
import csv
import io
from datetime import datetime

EXPORT_DIR = "./exports"


def _ensure_dir():
    os.makedirs(EXPORT_DIR, exist_ok=True)


def _timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def export_pdf(state: dict) -> str:
    """Export full intelligence report as PDF using fpdf2."""
    _ensure_dir()
    try:
        from fpdf import FPDF

        class ReportPDF(FPDF):
            def header(self):
                self.set_font('Helvetica', 'B', 16)
                self.set_text_color(0, 120, 200)
                self.cell(0, 12, 'NewsMind AI Pro — Intelligence Report', ln=True, align='C')
                self.set_font('Helvetica', '', 9)
                self.set_text_color(130, 130, 130)
                self.cell(0, 6, f"Generated: {datetime.now().strftime('%B %d, %Y %H:%M')}", ln=True, align='C')
                self.ln(4)
                self.set_draw_color(0, 120, 200)
                self.set_line_width(0.5)
                self.line(10, self.get_y(), 200, self.get_y())
                self.ln(4)

            def footer(self):
                self.set_y(-15)
                self.set_font('Helvetica', 'I', 8)
                self.set_text_color(130, 130, 130)
                self.cell(0, 10, f'Page {self.page_no()} | NewsMind AI Pro v2.0', align='C')

        pdf = ReportPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        sections = [
            ("Query", state.get("query", "N/A")),
            ("Intelligence Score", f"{state.get('intelligence_score', 0):.1f}/100"),
            ("Executive Report", state.get("report", "N/A")),
            ("AI Forecast", state.get("forecast", "N/A")),
            ("Fact Verification", state.get("facts", "N/A")),
            ("Bias Analysis", state.get("bias", "N/A")),
            ("Sentiment Analysis", state.get("sentiment", "N/A")),
            ("Event Timeline", state.get("timeline", "N/A")),
            ("AI Journalist Article", state.get("journalist_article", "N/A")),
            ("Breaking Alerts", state.get("alerts", "N/A")),
            ("Event Impact Analysis", state.get("event_impact", "N/A")),
            ("Personalized Daily Briefing", state.get("daily_briefing", "N/A")),
            ("Research Paper", state.get("research_paper", "N/A")),
            ("PPT Outline", state.get("ppt_outline", "N/A")),
            ("Research Citations", state.get("citations", "N/A")),
        ]

        for title, content in sections:
            pdf.set_font('Helvetica', 'B', 13)
            pdf.set_text_color(0, 120, 200)
            pdf.cell(0, 8, title, ln=True)
            pdf.set_font('Helvetica', '', 10)
            pdf.set_text_color(50, 50, 50)
            # Strip markdown symbols for PDF
            clean = content.replace('**', '').replace('##', '').replace('#', '').replace('*', '')
            pdf.multi_cell(0, 5, clean[:3000])
            pdf.ln(4)

        filepath = os.path.join(EXPORT_DIR, f"newsmind_report_{_timestamp()}.pdf")
        pdf.output(filepath)
        return filepath
    except ImportError:
        return _export_txt_fallback(state, "pdf")
    except Exception as e:
        return f"PDF export error: {e}"


def export_docx(state: dict) -> str:
    """Export full intelligence report as DOCX."""
    _ensure_dir()
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        doc = Document()

        # Title
        title = doc.add_heading('NewsMind AI Pro — Intelligence Report', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title.runs[0]
        title_run.font.color.rgb = RGBColor(0, 120, 200)

        doc.add_paragraph(f"Query: {state.get('query', 'N/A')} | Generated: {datetime.now().strftime('%B %d, %Y')}")
        doc.add_paragraph(f"Intelligence Score: {state.get('intelligence_score', 0):.1f}/100")
        doc.add_paragraph()

        sections = [
            ("Executive Intelligence Report", state.get("report", "")),
            ("AI Forecast Analysis", state.get("forecast", "")),
            ("Fact Verification & Checking", state.get("facts", "")),
            ("Media Bias Analysis", state.get("bias", "")),
            ("Sentiment & Tone Profile", state.get("sentiment", "")),
            ("Event Timeline", state.get("timeline", "")),
            ("AI Journalist Article", state.get("journalist_article", "")),
            ("Breaking News Alerts", state.get("alerts", "")),
            ("Topic Evolution", state.get("topic_evolution", "")),
            ("Event Impact Analysis", state.get("event_impact", "")),
            ("Personalized Daily Briefing", state.get("daily_briefing", "")),
            ("Voice Briefing Script", state.get("voice_briefing", "")),
            ("Research Paper", state.get("research_paper", "")),
            ("PPT Outline", state.get("ppt_outline", "")),
            ("Research Citations", state.get("citations", "")),
        ]

        for heading, content in sections:
            h = doc.add_heading(heading, level=1)
            h.runs[0].font.color.rgb = RGBColor(0, 120, 200)
            if content:
                for line in content.split('\n'):
                    line = line.strip()
                    if not line:
                        continue
                    if line.startswith('## ') or line.startswith('# '):
                        doc.add_heading(line.lstrip('#').strip(), level=2)
                    else:
                        doc.add_paragraph(line.replace('**', '').replace('*', ''))
            doc.add_paragraph()

        filepath = os.path.join(EXPORT_DIR, f"newsmind_report_{_timestamp()}.docx")
        doc.save(filepath)
        return filepath
    except ImportError:
        return _export_txt_fallback(state, "docx")
    except Exception as e:
        return f"DOCX export error: {e}"


def export_pptx(state: dict) -> str:
    """Export intelligence highlights as PowerPoint."""
    _ensure_dir()
    try:
        from pptx import Presentation
        from pptx.util import Inches, Pt
        from pptx.dml.color import RGBColor
        from pptx.enum.text import PP_ALIGN

        prs = Presentation()
        prs.slide_width = Inches(13.33)
        prs.slide_height = Inches(7.5)

        blank_layout = prs.slide_layouts[6]

        def add_slide(title_text, content_text, title_color=(0, 180, 220)):
            slide = prs.slides.add_slide(blank_layout)
            bg = slide.background
            fill = bg.fill
            fill.solid()
            fill.fore_color.rgb = RGBColor(13, 16, 23)

            # Title box
            txBox = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(1))
            tf = txBox.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = title_text
            run.font.size = Pt(28)
            run.font.bold = True
            run.font.color.rgb = RGBColor(*title_color)

            # Content box
            cBox = slide.shapes.add_textbox(Inches(0.5), Inches(1.4), Inches(12), Inches(5.5))
            ctf = cBox.text_frame
            ctf.word_wrap = True
            clean = content_text.replace('**', '').replace('##', '').replace('#', '').replace('*', '')
            for i, line in enumerate(clean.split('\n')[:18]):
                if i == 0:
                    p = ctf.paragraphs[0]
                else:
                    p = ctf.add_paragraph()
                run = p.add_run()
                run.text = line
                run.font.size = Pt(13)
                run.font.color.rgb = RGBColor(203, 213, 225)

        # Title slide
        slide = prs.slides.add_slide(blank_layout)
        bg = slide.background
        bg.fill.solid()
        bg.fill.fore_color.rgb = RGBColor(13, 16, 23)
        txBox = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(11), Inches(2))
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = "NewsMind AI Pro"
        run.font.size = Pt(44)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 242, 254)
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = f"Intelligence Report: {state.get('query', 'N/A')}"
        r2.font.size = Pt(20)
        r2.font.color.rgb = RGBColor(148, 163, 184)

        slides_data = [
            ("Executive Intelligence Report", state.get("report", "")[:1200]),
            ("AI Forecast & Scenarios", state.get("forecast", "")[:1200]),
            ("Fact Verification", state.get("facts", "")[:1200]),
            ("Media Bias Analysis", state.get("bias", "")[:1200]),
            ("Sentiment Profile", state.get("sentiment", "")[:1200]),
            ("Event Timeline", state.get("timeline", "")[:1200]),
            ("AI Journalist Article", state.get("journalist_article", "")[:1200]),
            ("Breaking News Alerts", state.get("alerts", "")[:800]),
            ("Topic Evolution", state.get("topic_evolution", "")[:1000]),
            ("Event Impact Analysis", state.get("event_impact", "")[:1000]),
            ("Daily Briefing", state.get("daily_briefing", "")[:1000]),
            ("Research Citations", state.get("citations", "")[:1000]),
        ]

        for title, content in slides_data:
            add_slide(title, content)

        filepath = os.path.join(EXPORT_DIR, f"newsmind_report_{_timestamp()}.pptx")
        prs.save(filepath)
        return filepath
    except ImportError:
        return _export_txt_fallback(state, "pptx")
    except Exception as e:
        return f"PPTX export error: {e}"


def export_csv(state: dict) -> str:
    """Export articles data as CSV."""
    _ensure_dir()
    try:
        articles = state.get("articles", [])
        if not articles:
            return "No articles to export."

        filepath = os.path.join(EXPORT_DIR, f"newsmind_articles_{_timestamp()}.csv")
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=["title", "source", "date", "url", "credibility_score", "credibility_rating", "content"])
            writer.writeheader()
            for a in articles:
                writer.writerow({
                    "title": a.get("title", ""),
                    "source": a.get("source", ""),
                    "date": a.get("date", ""),
                    "url": a.get("url", ""),
                    "credibility_score": state.get("fake_news_data", {}).get("confidence_score", ""),
                    "credibility_rating": state.get("fake_news_data", {}).get("warning_level", ""),
                    "content": a.get("content", "")[:500]
                })
        return filepath
    except Exception as e:
        return f"CSV export error: {e}"


def _export_txt_fallback(state: dict, fmt: str) -> str:
    """Fallback plain text export if libraries are missing."""
    _ensure_dir()
    filepath = os.path.join(EXPORT_DIR, f"newsmind_report_{_timestamp()}.txt")
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"NewsMind AI Pro — Intelligence Report\n")
        f.write(f"Query: {state.get('query', 'N/A')}\n\n")
        f.write(state.get("report", ""))
        f.write("\n\n--- FORECAST ---\n")
        f.write(state.get("forecast", ""))
    return f"{filepath} (Note: Install fpdf2/python-docx/python-pptx for {fmt.upper()} export)"
