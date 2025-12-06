# research_app.py → Streamlit UI for AI Researcher (PDF Download + No Terminal Needed)

import streamlit as st
import requests
import json
import os
import time
from datetime import datetime
from dotenv import load_dotenv

# PDF generation (pure Python)
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import markdown2
from bs4 import BeautifulSoup
import io  # For in-memory PDF bytes

load_dotenv()

@st.cache_data(show_spinner=False)
def call_openrouter(messages, model="mistralai/mistral-7b-instruct:free"):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        st.error("OPENROUTER_API_KEY not found in .env file!")
        return None

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {"model": model, "messages": messages, "temperature": 0.7, "max_tokens": 2000}

    try:
        r = requests.post(url, headers=headers, json=payload, timeout=120)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

def run_research(topic):
    with st.spinner("Researching... This may take 30–90 seconds"):
        messages = [{"role": "system", "content": "You are a world-class researcher with knowledge up to Nov 2025."}]
        steps = [
            f"Break down '{topic}' into 6-8 deep sub-questions.",
            "Answer every sub-question in detail with latest facts, numbers, companies, papers, and 2024–2025 developments.",
            f"Write a final polished report using exactly this structure:\n\n"
             "# Executive Summary\n# Key Findings\n# Recent Developments (2024–2025)\n"
             "# Major Players & Projects\n# Technical Breakthroughs\n# Challenges & Risks\n"
             "# Future Outlook\n# References"
        ]

        for i, prompt in enumerate(steps):
            st.info(f"Step {i+1}/3 in progress...")
            messages.append({"role": "user", "content": prompt})
            reply = call_openrouter(messages)
            if not reply:
                return None
            messages.append({"role": "assistant", "content": reply})
            time.sleep(1)

    return reply

def generate_pdf_bytes(topic, report):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*inch, bottomMargin=1*inch, leftMargin=1*inch, rightMargin=1*inch)
    styles = getSampleStyleSheet()

    title_style = styles['Title']
    heading_style = styles['Heading2']
    body_style = styles['Normal']

    story = []
    story.append(Paragraph(topic, title_style))
    story.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}", styles['Italic']))
    story.append(Spacer(1, 20))

    html = markdown2.markdown(report)
    soup = BeautifulSoup(html, "html.parser")

    for elem in soup.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'li', 'pre', 'strong']):
        text = elem.get_text().strip()
        if not text:
            continue

        if elem.name in ['h1', 'h2', 'h3', 'h4']:
            story.append(Paragraph(text, heading_style))
            story.append(Spacer(1, 10))
        elif elem.name == 'li':
            story.append(Paragraph("• " + text, body_style))
            story.append(Spacer(1, 4))
        elif elem.name == 'pre':
            story.append(Paragraph(f"<font name='Courier'>{text}</font>", body_style))
            story.append(Spacer(1, 8))
        else:
            story.append(Paragraph(text, body_style))
            story.append(Spacer(1, 8))

    doc.build(story)
    buffer.seek(0)
    return buffer

# ——————— STREAMLIT UI ———————
st.title("AI Researcher Bot")
st.markdown("Enter a topic, hit Start, and get a full report + PDF download!")

topic = st.text_input("Research Topic:", placeholder="e.g., Latest breakthroughs in quantum computing 2025")

if st.button("Start Research", type="primary"):
    if not topic:
        st.warning("Please enter a topic!")
    else:
        report = run_research(topic)
        if report:
            st.success("Research Complete!")
            st.markdown("### Full Report")
            st.markdown(report)

            pdf_bytes = generate_pdf_bytes(topic, report)
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
            safe_topic = "".join(c if c.isalnum() or c in " _-" else "_" for c in topic)[:60]
            filename = f"Research_{safe_topic}_{timestamp}.pdf"

            st.download_button(
                label="Download PDF",
                data=pdf_bytes,
                file_name=filename,
                mime="application/pdf",
                type="primary"
            )
        else:
            st.error("Research failed. Check your API key and internet.")

























# ═══════════════════════════════════════════════════════════
#       AI RESEARCHER BOT - Local Version for VS Code
#       Just run: python ai_researcher.py
# ═══════════════════════════════════════════════════════════


# import requests, json, os, time, sys
# from datetime import datetime
# import markdown2, pdfkit
# from dotenv import load_dotenv

# # Load .env automatically (this is the magic line)
# load_dotenv()

# def call_openrouter(messages, model="mistralai/mistral-7b-instruct:free"):
#     api_key = os.getenv("OPENROUTER_API_KEY")
#     if not api_key:
#         print("ERROR: OPENROUTER_API_KEY not found in .env file!")
#         sys.exit(1)

#     url = "https://openrouter.ai/api/v1/chat/completions"
#     headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
#     payload = {"model": model, "messages": messages, "temperature": 0.7, "max_tokens": 2000}

#     try:
#         r = requests.post(url, headers=headers, json=payload, timeout=120)
#         r.raise_for_status()
#         return r.json()["choices"][0]["message"]["content"]
#     except Exception as e:
#         print(f"API Error: {e}")
#         return None

# def run_research(topic):
#     print(f"\nResearching: {topic}")
#     print("Please wait 30–90 seconds...\n")

#     messages = [{"role": "system", "content": "You are a world-class researcher with knowledge up to Nov 2025."}]
#     steps = [
#         f"Break down '{topic}' into 6-8 deep sub-questions.",
#         "Answer every sub-question in detail with latest facts, numbers, companies, papers, and 2024–2025 developments.",
#         f"Write a final polished report using exactly this structure:\n\n"
#          "# Executive Summary\n# Key Findings\n# Recent Developments (2024–2025)\n"
#          "# Major Players & Projects\n# Technical Breakthroughs\n# Challenges & Risks\n"
#          "# Future Outlook\n# References"
#     ]

#     for i, prompt in enumerate(steps):
#         print(f"   Step {i+1}/3...")
#         messages.append({"role": "user", "content": prompt})
#         reply = call_openrouter(messages)
#         if not reply: return None
#         messages.append({"role": "assistant", "content": reply})
#         time.sleep(1)

#     return reply

# def save_report(topic, report):
#     timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
#     safe_topic = "".join(c if c.isalnum() or c in " _-" else "_" for c in topic)[:60]
#     filename = f"Research_{safe_topic}_{timestamp}"

#     # Markdown
#     with open(f"{filename}.md", "w", encoding="utf-8") as f:
#         f.write(f"# {topic}\n\nGenerated: {datetime.now().strftime('%B %d, %Y at %H:%M')}\n\n{report}")
#     print(f"Saved → {filename}.md")

#     # PDF
#     try:
#         html = markdown2.markdown(report)
#         full_html = f"""<html><head><meta charset="utf-8"><title>{topic}</title></head>
#         <body style="font-family:Arial;margin:40px;line-height:1.6"><h1>{topic}</h1>
#         <p><em>{datetime.now().strftime('%B %d, %Y')}</em></p>{html}</body></html>"""
#         pdfkit.from_string(full_html, f"{filename}.pdf")
#         print(f"Saved → {filename}.pdf")
#     except:
#         print("PDF skipped (wkhtmltopdf not installed) → Markdown still saved!")

# # ——————— MAIN ———————
# if __name__ == "__main__":
#     print("="*70)
#     print("        AI RESEARCHER BOT → .env version (100% clean)")
#     print("="*70)

#     if len(sys.argv) > 1:
#         topic = " ".join(sys.argv[1:])
#     else:
#         topic = input("\nEnter research topic: ").strip()

#     if not topic:
#         print("No topic entered.")
#         sys.exit()

#     report = run_research(topic)
#     if report:
#         print("\n" + "—"*70)
#         print("FINAL REPORT")
#         print("—"*70)
#         print(report)
#         save_report(topic, report)
#         print(f"\nFiles saved in → {os.getcwd()}")
#     else:
#         print("Research failed.")






















































































































# for Pdf version


# import requests,json,os,time,sys,pdfkit,markdown2
# from dotenv import load_dotenv
# from datetime import datetime
# # NEW: Pure-Python PDF generator (zero external dependency)
# from reportlab.lib.pagesizes import A4
# from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
# from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# from reportlab.lib.units import inch
# from bs4 import BeautifulSoup


# # ------------------- CONFIGURATION -------------------
# # Install required packages once using terminal:
# # pip install requests markdown2 pdfkit
# # Then install wkhtmltopdf from: https://wkhtmltopdf.org/downloads.html
# # (On Windows/Mac/Linux it works perfectly)

# load_dotenv()  

# def call_openrouter(messages, model="mistralai/mistral-7b-instruct:free"):
#     api_key = os.getenv("OPENROUTER_API_KEY")
#     if not api_key:
#         print("ERROR: OpenRouter API key not found in .env file.")
#         sys.exit(1)
    
#     url = "https://openrouter.ai/api/v1/chat/completions"
#     headers = {
#         "Authorization": f"Bearer {api_key}",
#         "Content-Type": "application/json"
#     }
#     payload = {
#         "model": model,
#         "messages": messages,
#         "temperature": 0.7,
#         "max_tokens": 2000
#     }
    
#     try:
#         response = requests.post(url, headers=headers, json=payload, timeout=120)
#         response.raise_for_status()
#         return response.json()["choices"][0]["message"]["content"]
#     except Exception as e:
#         print(f"API Error: {e}")
#         return None

# def run_research(topic):
#     print(f"\nStarting in-depth research on: {topic}")
#     print("This will take 30–90 seconds...\n")
    
#     messages = [{"role": "system", "content": "You are a world-class researcher with knowledge up to 2025."}]
    
#     steps = [
#         f"Break down the topic '{topic}' into 6-8 deep sub-questions.",
#         "Answer each sub-question with the latest facts, numbers, companies, papers, and 2024–2025 developments. Use clear headings.",
#         f"Write a final polished research report using exactly this structure:\n\n"
#          "# Executive Summary\n# Key Findings\n# Recent Developments (2024–2025)\n"
#          "# Major Players & Projects\n# Technical Breakthroughs\n# Challenges & Risks\n"
#          "# Future Outlook\n# References (informal)"
#     ]
    
#     for i, prompt in enumerate(steps):
#         print(f"   Step {i+1}/3 in progress...")
#         messages.append({"role": "user", "content": prompt})
#         reply = call_openrouter(messages)
#         if reply is None:
#             return None
#         messages.append({"role": "assistant", "content": reply})
#         time.sleep(1)
    
#     return reply

# def save_as_pdf(topic, report):
#     timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
#     safe_topic = "".join(c if c.isalnum() or c in " _-" else "_" for c in topic)[:60]
#     filename = f"Research_{safe_topic}_{timestamp}.pdf"

#     doc = SimpleDocTemplate(filename, pagesize=A4, topMargin=1*inch, bottomMargin=1*inch, leftMargin=1*inch, rightMargin=1*inch)
#     styles = getSampleStyleSheet()

#     # Use built-in styles (no conflict)
#     title_style = styles['Title']
#     heading_style = styles['Heading2']     # ← changed from custom Heading1
#     body_style = styles['Normal']

#     story = []
#     story.append(Paragraph(topic, title_style))
#     story.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}", styles['Italic']))
#     story.append(Spacer(1, 20))

#     # Convert Markdown to HTML then parse
#     html = markdown2.markdown(report)
#     soup = BeautifulSoup(html, "html.parser")

#     for elem in soup.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'li', 'pre', 'strong']):
#         text = elem.get_text().strip()
#         if not text:
#             continue

#         if elem.name in ['h1', 'h2', 'h3', 'h4']:
#             story.append(Paragraph(text, heading_style))
#             story.append(Spacer(1, 10))
#         elif elem.name == 'li':
#             story.append(Paragraph("• " + text, body_style))
#             story.append(Spacer(1, 4))
#         elif elem.name == 'pre':
#             story.append(Paragraph(f"<font name='Courier'>{text}</font>", body_style))
#             story.append(Spacer(1, 8))
#         else:
#             story.append(Paragraph(text, body_style))
#             story.append(Spacer(1, 8))

#     doc.build(story)
#     print(f"\nPDF CREATED SUCCESSFULLY → {filename}")
#     print(f"Location: {os.getcwd()}")

# # ——————— MAIN ———————
# if __name__ == "__main__":
#     print("="*70)
#     print("       AI RESEARCHER → PDF-ONLY (100% working)")
#     print("="*70)

#     topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("\nEnter research topic: ").strip()
#     if not topic:
#         print("No topic entered.")
#         sys.exit()

#     report = run_research(topic)
#     if report:
#         print("\n" + "—"*70)
#         print("FINAL REPORT")
#         print("—"*70)
#         print(report)
#         save_as_pdf(topic, report)
#     else:
#         print("Research failed.")