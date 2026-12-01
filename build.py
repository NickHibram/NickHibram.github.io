"""Render the five HTML pages into the GitHub Pages publishing directory."""

from hashlib import sha256
from html import escape
from pathlib import Path
from string import Template
from textwrap import indent


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "src"
OUTPUT = ROOT / "docs"
PAGES = {
    "about": "Nicholas Abram is a Howard University undergraduate and prospective computer science Ph.D. student interested in human-centered AI, trustworthy AI agents, and AI for science.",
    "publications": "Papers by Nicholas Abram on expert-guided scientific agents, augmented reality, and educational robotics.",
    "projects": "Research by Nicholas Abram at Caltech, Howard University, Stanford, and Yale, including a proposal on social robots and personalized mathematics instruction.",
    "news": "Research updates, presentations, and community events from Nicholas Abram.",
    "cv": "Read Nicholas Abram’s two-page academic CV in the built-in PDF viewer.",
}

PAGE_ASSETS = {
    "about": '<script defer src="assets/updates.js"></script>',
    "cv": (
        '<link rel="stylesheet" href="../assets/pdfjs/pdf_viewer.css">\n'
        '  <link rel="stylesheet" href="../assets/cv-viewer.css">\n'
        '  <script type="module" src="../assets/cv-viewer.mjs"></script>'
    ),
}


def render():
    template = Template((SOURCE / "layout.html").read_text())
    stylesheet_version = sha256((OUTPUT / "assets/site.css").read_bytes()).hexdigest()[:12]
    news_entries = Template((SOURCE / "entries/news.html").read_text().strip())
    publication_entries = Template((SOURCE / "entries/publications.html").read_text().strip())
    shared_abstracts = {
        path.stem.replace("-", "_"): indent(path.read_text().strip(), "        ")
        for path in (SOURCE / "entries").glob("*-abstract.html")
    }
    for page, description in PAGES.items():
        prefix = "" if page == "about" else "../"
        links = []
        for section in PAGES:
            file = "index.html" if section == "about" else f"{section}/index.html"
            state = ' aria-current="page"' if page == section else ""
            links.append(f'<a href="{prefix}{file}"{state}>{section}</a>')
        title = "Nicholas Abram" if page == "about" else f"{page.upper() if page == 'cv' else page.title()} · Nicholas Abram"
        # The home page nests the same publication entries one heading level deeper.
        year_level = 3 if page == "about" else 2
        content = Template((SOURCE / f"{page}.html").read_text().strip()).safe_substitute(
            shared_abstracts,
            news_list=news_entries.safe_substitute(prefix=prefix),
            publication_list=publication_entries.safe_substitute(
                shared_abstracts,
                year_heading=f"h{year_level}", paper_heading=f"h{year_level + 1}",
            ),
        )
        html = template.substitute(
            title=title,
            description=escape(description, quote=True),
            prefix=prefix,
            stylesheet_version=stylesheet_version,
            page_assets="\n  " + PAGE_ASSETS[page] if page in PAGE_ASSETS else "",
            nav="\n          ".join(links),
            page=page,
            content=content,
        )
        directory = OUTPUT if page == "about" else OUTPUT / page
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "index.html").write_text(html)


if __name__ == "__main__":
    render()
