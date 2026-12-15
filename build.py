"""Build both static pages from the resume data. Optionally print with Playwright."""
import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EN = json.loads((ROOT / "resume.json").read_text(encoding="utf-8"))
ZH = json.loads((ROOT / "resume.zh-TW.json").read_text(encoding="utf-8"))
PAGES = {"en": "index.html", "zh-TW": "zh-TW.html"}
PDFS = {"en": "EJ_Huang_Resume.pdf", "zh-TW": "EJ_Huang_Resume_zh-TW.pdf"}
LABELS = {"en": "English", "zh-TW": "繁體中文"}


def check_structure():
    for key in ("education", "skills", "jobs", "achievements"):
        if len(EN[key]) != len(ZH[key]):
            raise ValueError(f"Translation count differs in {key}")
        for i, (a, b) in enumerate(zip(EN[key], ZH[key])):
            if key == "jobs":
                counts = len(a["paragraphs"]), len(b["paragraphs"])
            elif key == "achievements":
                counts = len(a.splitlines()), len(b.splitlines())
            else:
                counts = len(a[-1]), len(b[-1])
            if counts[0] != counts[1]:
                raise ValueError(f"Translation count differs in {key}[{i}]")
    urls = lambda data: re.findall(r'https?://[^"\\\s]+', json.dumps(data))
    if urls(EN) != urls(ZH):
        raise ValueError("Reference links differ between translations")


def line(text):
    value = escape(text)
    if text.startswith(("https://", "http://")):
        return f'<a href="{value}">{value}</a>'
    return re.sub(r"^(Job Title:|Job Role:|Achievements:|Summary Skill Set:|職稱：|工作內容：|成果：|主要技能：)",
                  r"<strong>\1</strong>", value)


def render(lang):
    zh = lang == "zh-TW"
    data = ZH if zh else EN
    name, email, mobile = (escape(EN[key]) for key in ("name", "email", "mobile"))
    title = escape(data["title"])
    resume = "履歷" if zh else "Resume"
    sections = {
        "education": ("學歷", "學歷") if zh else ("Education", "Education"),
        "skills": ("技能", "專業技能") if zh else ("Skills", "Skill Set Summary"),
        "experience": ("經歷", "工作經歷") if zh else ("Experience", "Work Experience"),
        "achievements": ("成果", "成果與獲獎紀錄") if zh else ("Achievements", "Achievements"),
    }
    other = "en" if zh else "zh-TW"
    page = [f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="description" content="{name} — {title}{'。個人履歷與工作經歷。' if zh else '. Resume and professional experience.'}">
  <title>{name} | {resume}</title>
  <link rel="stylesheet" href="styles.css">
  <link rel="alternate" hreflang="{other}" href="{PAGES[other]}">
  <script src="language.js" defer></script>
</head>
<body>
<div class="topbar">
  <div class="toolbar">
    <nav aria-label="{'履歷章節' if zh else 'Resume sections'}">"""]
    for key, (label, _) in sections.items():
        page.append(f'      <a href="#{key}">{label}</a>')
    page.append(f"""    </nav>
    <div class="languages" role="group" aria-label="{'語言' if zh else 'Language'}">""")
    for code, label in LABELS.items():
        if code == lang:
            page.append(f'      <span aria-current="page">{label}</span>')
        else:
            page.append(f'      <a lang="{code}" hreflang="{code}" href="{PAGES[code]}">{label}</a>')
    page.append(f"""    </div>
  </div>
</div>
<main>
  <header>
    <h1>{name}</h1>
    <p class="title">{title}</p>
    <div class="contact">
      <span>{escape(data['location'])}</span>
      <a href="mailto:{email}">{email}</a>
      <a href="tel:{mobile.replace('-', '')}">{mobile}</a>
    </div>
    <div class="downloads">""")
    for code in (lang, other):
        label = "下載中文版 PDF" if code == "zh-TW" else "Download English PDF"
        page.append(f'      <a class="download" lang="{code}" hreflang="{code}" href="{PDFS[code]}" download>{label}</a>')
    page.append(f"""    </div>
  </header>
  <section id="education">
    <h2>{sections['education'][1]}</h2>""")
    for school, dates, details in data["education"]:
        page.append(f"""    <article>
      <h3>{escape(school)}</h3>
      <p class="date">{escape(dates)}</p>""")
        page.extend(f'      <p>{line(text)}</p>' for text in details)
        page.append('    </article>')
    page.append(f"""  </section>
  <section id="skills">
    <h2>{sections['skills'][1]}</h2>
    <div class="skills">""")
    for group, items in data["skills"]:
        page.append(f'      <div>\n        <h3>{escape(group)}</h3>\n        <ul>')
        page.extend(f'          <li>{escape(item)}</li>' for item in items)
        page.append('        </ul>\n      </div>')
    page.append(f"""    </div>
  </section>
  <section id="experience">
    <h2>{sections['experience'][1]}</h2>""")
    for i, job in enumerate(data["jobs"], 1):
        page.append(f"""    <article id="job-{i}">
      <div class="job-heading">
        <h3>{escape(job['company'])}</h3>
        <span class="date">{escape(job['dates'])}</span>
      </div>""")
        page.extend(f'      <p>{line(text)}</p>' for text in job["paragraphs"])
        page.append('    </article>')
    page.append(f"""  </section>
  <section id="achievements">
    <h2>{sections['achievements'][1]}</h2>
    <ol>""")
    for item in data["achievements"]:
        page.append('      <li>' + '<br>'.join(map(line, item.splitlines())) + '</li>')
    page.append(f"""    </ol>
  </section>
</main>
<footer>{name} · {resume} · {'更新於 2026 年 11 月' if zh else 'Updated November 2026'}</footer>
</body>
</html>""")
    return "\n".join(page) + "\n"


def print_pdfs():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        for lang, path in PAGES.items():
            page.goto((ROOT / path).as_uri())
            page.evaluate("document.fonts.ready")
            page.pdf(path=str(ROOT / PDFS[lang]), format="A4", prefer_css_page_size=True,
                     print_background=True)
        browser.close()


if __name__ == "__main__":
    check_structure()
    for lang, path in PAGES.items():
        (ROOT / path).write_text(render(lang), encoding="utf-8")
    if "--pdf" in sys.argv:
        print_pdfs()
