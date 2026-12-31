"""Render the two-page platform resumes. Use --pdf to print and validate both."""
import argparse
import json
import re
from html import escape as esc
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = {"en": "index.html", "zh-TW": "zh-TW.html"}
PDFS = {lang: f"EJ_Huang_Platform_Firmware_{lang}.pdf" for lang in PAGES}


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


EN, ZH = read("resume.json"), read("resume.zh-TW.json")


def check_structure():
    for group in ("jobs", "skills", "education"):
        if len(EN[group]) != len(ZH[group]):
            raise ValueError(f"Translation count differs in {group}")
    for a, b in zip(EN["jobs"], ZH["jobs"]):
        if a["id"] != b["id"] or len(a["bullets"]) != len(b["bullets"]):
            raise ValueError(f"Check translations for {a['id']}")
    for data in (EN, ZH):
        if json.dumps(data).count("{award}") != 1:
            raise ValueError("Expected one award link in each language")


def render(lang):
    zh = lang == "zh-TW"
    data = ZH if zh else EN
    other = "en" if zh else "zh-TW"
    name, email, phone = (esc(EN[k]) for k in ("name", "email", "mobile"))
    title = esc(data["title"])
    award = f'<a href="{esc(EN["award_url"])}">{esc(data["award"])}</a>'
    sections = (["專業技能", "工作經歷", "工作經歷（續）", "早期經歷與產學合作", "學歷與專業訓練"]
                if zh else ["Technical skills", "Experience", "Experience continued",
                             "Earlier experience and research", "Education and training"])

    def highlight(t):
        text = esc(t).replace("{award}", award)
        for phrase in data["emphasis"]:
            text = text.replace(esc(phrase), f"<strong>{esc(phrase)}</strong>")
        return text

    def article(job):
        subtitle = " · ".join(esc(job[k]) for k in ("role", "focus") if job[k])
        items = "".join("<li>" + highlight(t) + "</li>"
                        for t in job["bullets"])
        return f"""<article id="{esc(job['id'])}">
        <div class="row"><h3>{esc(job['company'])}</h3><span>{esc(job['dates'])}</span></div>
        <p class="role">{subtitle}</p><ul>{items}</ul></article>"""

    def jobs(start, end):
        return "\n".join(article(job) for job in data["jobs"][start:end])

    def footer(number):
        return f'<footer><span>{name}</span><span>{number} / 2</span></footer>'

    skills = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in data["skills"])
    schools = []
    for i, (school, degree, dates) in enumerate(data["education"]):
        paper = f'<p class="paper">{esc(data["paper"])}</p>' if i == 0 else ""
        schools.append(f"""<div class="school">
        <div class="row"><h3>{esc(school)}</h3><span>{esc(dates)}</span></div>
        <p>{esc(degree)}</p>{paper}</div>""")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | {title}</title>
<link rel="stylesheet" href="styles.css">
<link rel="alternate" hreflang="{other}" href="{PAGES[other]}">
</head>
<body>
<nav><a href="{PAGES[other]}" lang="{other}">{'English' if zh else '繁體中文'}</a>
<a href="{PDFS[lang]}" download>{'下載 PDF' if zh else 'Download PDF'}</a></nav>
<main>
<section class="sheet first">
<header>
<div><h1>{name}</h1><p class="title">{title}</p></div>
<address><a href="mailto:{email}">{email}</a>
<a href="tel:{phone.replace('-', '')}">{phone}</a><span>{esc(data['location'])}</span></address>
</header>
<p class="summary">{esc(data["summary"])}</p>
<h2>{sections[0]}</h2><dl>{skills}</dl>
<h2>{sections[1]}</h2>
{jobs(0, 3)}
{footer(1)}
</section>
<section class="sheet second">
<div class="running"><strong>{name}</strong><span>{title}</span></div>
<h2>{sections[2]}</h2>
{jobs(3, 6)}
<div class="early"><h2>{sections[3]}</h2>
{jobs(6, None)}</div>
<h2>{sections[4]}</h2>
{''.join(schools)}
<p class="training">{esc(data['training'])}</p>
{footer(2)}
</section>
</main>
</body>
</html>
"""


def print_pdfs():
    import pymupdf
    from weasyprint import HTML

    outputs = {}
    for lang, path in PAGES.items():
        data = EN if lang == "en" else ZH
        pdf = HTML(filename=str(ROOT / path)).write_pdf()
        with pymupdf.open(stream=pdf, filetype="pdf") as doc:
            if len(doc) != 2:
                raise ValueError(f"{lang}: expected two pages, got {len(doc)}")
            text = []
            links = set()
            for i, page in enumerate(doc):
                if abs(page.rect.width - 595.28) > 1 or abs(page.rect.height - 841.89) > 1:
                    raise ValueError("Expected A4")
                lines = [line for block in page.get_text("dict")["blocks"]
                         for line in block.get("lines", [])]
                # The footer occupies the bottom 42 pt of each sheet.
                body = [line["bbox"][3] for line in lines if line["bbox"][1] < 800]
                if not body or max(body) > 789:
                    raise ValueError(f"{lang} page {i+1}: check footer clearance")
                if any(line["bbox"][0] < 24 or line["bbox"][2] > 571 for line in lines):
                    raise ValueError(f"{lang} page {i+1}: check horizontal overflow")
                text.append(re.sub(r"\s+", "", page.get_text()))
                links.update(link.get("uri") for link in page.get_links())
                print(f"{lang}  {i+1}/2  A4  last body line at {max(body):.1f} pt")
            expected = [EN["email"], "OP-TEE", "Yocto", "Secure Boot", "HAL", "SDK", "OTA",
                        "TI-RTOS", "量產" if lang == "zh-TW" else "mass production"]
            for job in data["jobs"]:
                expected.extend([job["company"], job["dates"], job["role"]])
            for term in expected:
                if re.sub(r"\s+", "", term) not in "".join(text):
                    raise ValueError(f"{lang}: missing {term} in PDF")
            if not {EN["award_url"], "mailto:" + EN["email"],
                    "tel:" + EN["mobile"].replace("-", "")} <= links:
                raise ValueError(f"{lang}: check contact and award links")
            outputs[lang] = pdf
    for lang, pdf in outputs.items():
        (ROOT / PDFS[lang]).write_bytes(pdf)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    check_structure()
    for language, filename in PAGES.items():
        (ROOT / filename).write_text(render(language), encoding="utf-8")
    if args.pdf:
        print_pdfs()
