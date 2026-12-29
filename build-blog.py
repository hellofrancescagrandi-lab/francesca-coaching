#!/usr/bin/env python3
"""
Static Blog Generator for francescagrandi.it
Reads Markdown posts with YAML frontmatter from blog/posts/
Generates:
  - blog/slug.html (SEO-optimized single article pages)
  - blog.html & blog/index.html (Blog archive with search & category filtering)
  - sitemap.xml (Updated with all active pages and articles)
"""

import os
import re
import glob
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
POSTS_DIR = os.path.join(BASE_DIR, 'blog', 'posts')
BLOG_DIR = os.path.join(BASE_DIR, 'blog')
SITE_URL = 'https://www.francescagrandi.it'
FAVICON_DATA_URI = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='10' fill='%23050505'/%3E"
    "%3Ctext x='50%25' y='55%25' dominant-baseline='middle' text-anchor='middle' "
    "font-family='Montserrat,sans-serif' font-weight='900' font-size='28' fill='%23FFFFFF'%3EFG%3C/text%3E"
    "%3Crect x='14' y='50' width='36' height='4' rx='2' fill='%23E6007E'/%3E%3C/svg%3E"
)

CATEGORIES = [
    "Blocchi mentali e overthinking",
    "Perfezionismo e paura di sbagliare",
    "Autostima e fiducia in se stessi",
    "Cambiamento di vita e insoddisfazione personale",
    "Procrastinazione, motivazione e disciplina",
    "Consapevolezza personale e gestione delle emozioni"
]


def slugify(text):
    text = text.lower()
    text = re.sub(r'[\'’"]', '', text)
    text = re.sub(r'[^a-z0-9]+', '-', text)
    return text.strip('-')


def parse_markdown_post(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    frontmatter = {}
    body = content

    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            fm_text = parts[1].strip()
            body = parts[2].strip()
            for line in fm_text.split('\n'):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if ':' in line:
                    key, val = line.split(':', 1)
                    key = key.strip()
                    val = val.strip().strip('"').strip("'")
                    frontmatter[key] = val

    if 'slug' not in frontmatter:
        basename = os.path.splitext(os.path.basename(filepath))[0]
        frontmatter['slug'] = slugify(basename)
    if 'date' not in frontmatter:
        frontmatter['date'] = datetime.now().strftime('%Y-%m-%d')
    if 'read_time' not in frontmatter:
        words = len(body.split())
        frontmatter['read_time'] = f"{max(3, round(words / 200))} min"
    if 'category' not in frontmatter:
        frontmatter['category'] = CATEGORIES[0]
    if 'image' not in frontmatter:
        frontmatter['image'] = ''
    if 'image_alt' not in frontmatter:
        frontmatter['image_alt'] = ''
    if 'lead' not in frontmatter:
        frontmatter['lead'] = frontmatter.get('description', '')

    return frontmatter, body


def apply_inline_md(text):
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
    return text


def markdown_to_html(md_text):
    toc = []
    lines = md_text.split('\n')
    parsed_lines = []
    in_list = False
    list_type = None
    in_table = False

    def close_list():
        nonlocal in_list, list_type
        if in_list:
            parsed_lines.append(f'</{list_type}>')
            in_list = False
            list_type = None

    def close_table():
        nonlocal in_table
        if in_table:
            parsed_lines.append('</tbody></table></div>')
            in_table = False

    i = 0
    while i < len(lines):
        stripped = lines[i].strip()

        # Markdown table detection
        if stripped.startswith('|') and stripped.endswith('|'):
            close_list()
            cells = [c.strip() for c in stripped.strip('|').split('|')]
            # Separator row like | :--- | :--- |
            if all(re.match(r'^:?-{2,}:?$', c) for c in cells):
                i += 1
                continue
            if not in_table:
                in_table = True
                header_cells = ''.join([f'<th style="text-align:left;padding:0.85rem 1rem;border-bottom:2px solid #E6007E;color:#FFFFFF;font-family:Montserrat,sans-serif;font-size:0.85rem;text-transform:uppercase;letter-spacing:0.06em;">{apply_inline_md(c)}</th>' for c in cells])
                parsed_lines.append(f'<div style="overflow-x:auto;margin:2rem 0;"><table style="width:100%;border-collapse:collapse;background:#111111;border:1px solid rgba(255,255,255,0.12);"><thead><tr>{header_cells}</tr></thead><tbody>')
            else:
                row_cells = ''.join([f'<td style="padding:0.85rem 1rem;border-bottom:1px solid rgba(255,255,255,0.1);color:#DCDCDC;font-size:0.95rem;">{apply_inline_md(c)}</td>' for c in cells])
                parsed_lines.append(f'<tr>{row_cells}</tr>')
            i += 1
            continue
        else:
            close_table()

        h2_match = re.match(r'^##\s+(.+)$', stripped)
        h3_match = re.match(r'^###\s+(.+)$', stripped)

        if h2_match:
            close_list()
            title = h2_match.group(1).strip()
            h_id = slugify(title)
            toc.append({'level': 2, 'title': title, 'id': h_id})
            parsed_lines.append(f'<h2 id="{h_id}">{title}</h2>')
            i += 1
            continue

        if h3_match:
            close_list()
            title = h3_match.group(1).strip()
            h_id = slugify(title)
            toc.append({'level': 3, 'title': title, 'id': h_id})
            parsed_lines.append(f'<h3 id="{h_id}">{title}</h3>')
            i += 1
            continue

        if stripped.startswith('>'):
            close_list()
            quote_content = apply_inline_md(stripped[1:].strip())
            parsed_lines.append(f'<blockquote><p>{quote_content}</p></blockquote>')
            i += 1
            continue

        if stripped.startswith('- ') or stripped.startswith('* '):
            if not in_list or list_type != 'ul':
                close_list()
                in_list = True
                list_type = 'ul'
                parsed_lines.append('<ul>')
            item_text = apply_inline_md(stripped[2:].strip())
            parsed_lines.append(f'<li>{item_text}</li>')
            i += 1
            continue

        ol_match = re.match(r'^\d+\.\s+(.+)$', stripped)
        if ol_match:
            if not in_list or list_type != 'ol':
                close_list()
                in_list = True
                list_type = 'ol'
                parsed_lines.append('<ol>')
            item_text = apply_inline_md(ol_match.group(1).strip())
            parsed_lines.append(f'<li>{item_text}</li>')
            i += 1
            continue

        close_list()

        if not stripped:
            i += 1
            continue

        if stripped in ('---', '***', '___'):
            parsed_lines.append('<hr class="article-divider">')
            i += 1
            continue

        parsed_lines.append(f'<p>{apply_inline_md(stripped)}</p>')
        i += 1

    close_list()
    close_table()

    return '\n'.join(parsed_lines), toc


def format_date_it(date_str):
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
        months = [
            "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
            "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"
        ]
        return f"{dt.day} {months[dt.month - 1]} {dt.year}"
    except Exception:
        return date_str


def render_header(rel_root, active_page='blog'):
    home_active = ' active' if active_page == 'home' else ''
    blog_active = ' active' if active_page == 'blog' else ''
    return f"""    <!-- HEADER & NAVIGATION -->
    <header class="site-header" id="top">
        <div class="container nav-container">
            <a href="{rel_root}index.html" class="brand-logo" aria-label="Francesca Grandi Home">
                <span class="brand-name">Francesca Grandi</span>
                <span class="brand-tagline">Mental Coach</span>
            </a>

            <div class="nav-right">
                <nav aria-label="Menu Principale">
                    <ul class="nav-menu">
                        <li><a href="{rel_root}index.html" class="nav-link{home_active}">Home</a></li>
                        <li><a href="{rel_root}index.html#chi-sono" class="nav-link">Chi sono</a></li>
                        <li><a href="{rel_root}index.html#offerte" class="nav-link">Offerte</a></li>
                        <li><a href="{rel_root}blog.html" class="nav-link{blog_active}">Blog</a></li>
                        <li><a href="{rel_root}index.html#contatti" class="nav-link">Contatti</a></li>
                    </ul>
                </nav>

                <a href="{rel_root}index.html#offerte" class="btn btn-primary btn-sm">
                    <span>Vedi le offerte</span>
                </a>
            </div>

            <button class="mobile-toggle" type="button" aria-label="Apri menu di navigazione" aria-expanded="false">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
            </button>
        </div>
    </header>

    <!-- MOBILE DRAWER -->
    <div class="mobile-nav" role="dialog" aria-modal="true" aria-label="Menu Mobile">
        <ul class="mobile-links">
            <li><a href="{rel_root}index.html" class="{home_active.strip()}">Home</a></li>
            <li><a href="{rel_root}index.html#chi-sono">Chi sono</a></li>
            <li><a href="{rel_root}index.html#offerte">Offerte</a></li>
            <li><a href="{rel_root}blog.html" class="{blog_active.strip()}">Blog</a></li>
            <li><a href="{rel_root}index.html#contatti">Contatti</a></li>
        </ul>
        <div>
            <a href="{rel_root}index.html#offerte" class="btn btn-primary" style="width: 100%;">
                <span>Vedi le offerte</span>
            </a>
        </div>
    </div>"""


def render_footer(rel_root):
    return f"""    <!-- FOOTER -->
    <footer class="site-footer">
        <div class="container">
            <div class="footer-top">
                <div class="footer-brand">
                    <h3>Francesca Grandi — Mental Coach</h3>
                    <div class="footer-brand-role">Mental Coach per donne con un progetto</div>
                    <p class="footer-desc">
                        Lavoro sulla parte mentale per aiutarti a restare visibile e costante nel tuo progetto, senza farti bloccare da giudizio, confronto e perfezionismo.
                    </p>
                </div>

                <div class="footer-col">
                    <h4>Navigazione</h4>
                    <ul class="footer-links-list">
                        <li><a href="{rel_root}index.html">Home</a></li>
                        <li><a href="{rel_root}index.html#chi-sono">Chi sono</a></li>
                        <li><a href="{rel_root}index.html#offerte">Offerte</a></li>
                        <li><a href="{rel_root}blog.html">Blog</a></li>
                    </ul>
                </div>

                <div class="footer-col">
                    <h4>Contatti e social</h4>
                    <ul class="footer-links-list">
                        <li><a href="mailto:hello.francescagrandi@gmail.com">hello.francescagrandi@gmail.com</a></li>
                        <li><a href="https://www.instagram.com/francescagrandicoach/" target="_blank" rel="noopener noreferrer">Instagram (@francescagrandicoach)</a></li>
                        <li><a href="https://www.youtube.com/channel/UCCeq55lGv98rXe3TZwWAmkA" target="_blank" rel="noopener noreferrer">YouTube</a></li>
                        <li><a href="https://wa.me/message/DOIWIZUOJGNUI1" target="_blank" rel="noopener noreferrer">WhatsApp</a></li>
                    </ul>
                </div>
            </div>

            <div class="footer-bottom">
                <p>&copy; <span class="js-current-year">2026</span> Francesca Grandi — Mental Coach. P.IVA 02861070031. Tutti i diritti riservati.</p>
                <div class="footer-legal-links">
                    <a href="{rel_root}privacy.html">Privacy Policy</a>
                    <a href="{rel_root}privacy.html#cookie">Cookie Policy</a>
                </div>
            </div>
        </div>
    </footer>

    <!-- COOKIE BANNER -->
    <div class="cookie-banner" id="cookieBanner" role="dialog" aria-label="Informativa Cookie">
        <h4>Cookie e Privacy</h4>
        <p>Questo sito utilizza cookie tecnici essenziali e, solo con il tuo consenso, cookie statistici per migliorare l’esperienza di navigazione.</p>
        <div class="cookie-actions">
            <button type="button" class="btn-cookie-accept" id="acceptCookies">Accetta</button>
            <button type="button" class="btn-cookie-reject" id="rejectCookies">Rifiuta</button>
            <a href="{rel_root}privacy.html#cookie" style="font-size: 0.8rem; color: var(--grey-light); text-decoration: underline;">Cookie Policy</a>
        </div>
    </div>"""


def generate_article_page(post, body_html, toc, all_posts):
    slug = post['slug']
    title = post['title']
    desc = post['description']
    category = post['category']
    date_iso = post['date']
    date_it = format_date_it(date_iso)
    read_time = post['read_time']
    read_label = read_time if "di lettura" in read_time else f"{read_time} di lettura"
    lead = post.get('lead', desc)
    keywords = post.get('keywords', 'mental coach, crescita personale, superare i blocchi mentali, disciplina mentale')
    meta_title = post.get('meta_title', f"{title} | Francesca Grandi")

    image_url = f"{SITE_URL}/francesca_hero.jpg"
    canonical_url = f"{SITE_URL}/blog/{slug}.html"

    schema_article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "image": image_url,
        "datePublished": date_iso,
        "dateModified": date_iso,
        "inLanguage": "it-IT",
        "author": {
            "@type": "Person",
            "@id": f"{SITE_URL}/#person",
            "name": "Francesca Grandi",
            "url": f"{SITE_URL}/#chi-sono",
            "jobTitle": "Mental Coach",
            "sameAs": [
                "https://www.instagram.com/francescagrandicoach/",
                "https://www.youtube.com/channel/UCCeq55lGv98rXe3TZwWAmkA"
            ]
        },
        "publisher": {
            "@type": "Person",
            "@id": f"{SITE_URL}/#person",
            "name": "Francesca Grandi",
            "url": SITE_URL
        },
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": canonical_url
        }
    }

    schema_breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE_URL}/blog.html"},
            {"@type": "ListItem", "position": 3, "name": category, "item": f"{SITE_URL}/blog.html?categoria={slugify(category)}"},
            {"@type": "ListItem", "position": 4, "name": title, "item": canonical_url}
        ]
    }

    toc_html = ""
    if len(toc) >= 2:
        toc_items = "".join([f'<li><a href="#{item["id"]}">{item["title"]}</a></li>' for item in toc])
        toc_html = f"""
        <div class="article-toc" role="navigation" aria-label="Indice dei contenuti">
            <div class="article-toc-title">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
                <span>In questo articolo</span>
            </div>
            <ul class="article-toc-list">
                {toc_items}
            </ul>
        </div>
        """

    related = [p for p in all_posts if p['slug'] != slug]
    same_cat = [p for p in related if p['category'] == category]
    other_cat = [p for p in related if p['category'] != category]
    related_posts = (same_cat + other_cat)[:3]

    related_html = ""
    if related_posts:
        cards_html = ""
        for r in related_posts:
            cards_html += f"""
            <article class="blog-card">
                <div class="blog-card-body">
                    <span class="blog-card-badge-inline">{r['category']}</span>
                    <div class="blog-card-meta">
                        <span>{format_date_it(r['date'])}</span>
                        <span class="blog-card-meta-dot"></span>
                        <span>{r['read_time']}</span>
                    </div>
                    <h3 class="blog-card-title">{r['title']}</h3>
                    <p class="blog-card-excerpt">{r['description'][:130]}...</p>
                    <div class="blog-card-footer">
                        <a href="{r['slug']}.html" class="blog-card-cta">
                            <span>Leggi l'articolo</span>
                            <span aria-hidden="true">&rarr;</span>
                        </a>
                    </div>
                </div>
            </article>
            """
        related_html = f"""
        <section class="related-articles-section">
            <div class="container">
                <div class="related-header">
                    <span class="eyebrow">Approfondimenti</span>
                    <h2 class="section-heading">Articoli <span class="text-magenta">correlati</span></h2>
                </div>
                <div class="blog-grid">
                    {cards_html}
                </div>
            </div>
        </section>
        """

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-VEPES2CTFW"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag("js", new Date());
      gtag("config", "G-VEPES2CTFW");
    </script>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="p:domain_verify" content="1c009dc2ecd5c06d8b2d73465774e7c8"/>
    <title>{meta_title}</title>
    <meta name="description" content="{desc}">
    <meta name="keywords" content="{keywords}">
    <meta name="author" content="Francesca Grandi">
    <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
    <link rel="canonical" href="{canonical_url}">

    <!-- Open Graph -->
    <meta property="og:locale" content="it_IT">
    <meta property="og:type" content="article">
    <meta property="og:url" content="{canonical_url}">
    <meta property="og:site_name" content="Francesca Grandi | Mental Coach">
    <meta property="og:title" content="{meta_title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:image" content="{image_url}">
    <meta property="article:published_time" content="{date_iso}">
    <meta property="article:section" content="{category}">
    <meta property="article:author" content="https://www.francescagrandi.it/#chi-sono">

    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{meta_title}">
    <meta name="twitter:description" content="{desc}">
    <meta name="twitter:image" content="{image_url}">

    <!-- Schema.org -->
    <script type="application/ld+json">
    {json.dumps(schema_article, ensure_ascii=False, indent=2)}
    </script>
    <script type="application/ld+json">
    {json.dumps(schema_breadcrumb, ensure_ascii=False, indent=2)}
    </script>

    <!-- Fonts: Montserrat + Inter -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@700;800;900&display=swap" rel="stylesheet">

    <!-- CSS -->
    <link rel="stylesheet" href="../brand.css?v=7">
    <link rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}">
</head>
<body class="article-page">

{render_header("../", active_page="blog")}

    <main>
        <article class="article-container">
            <header class="article-header">
                <div class="container container-narrow">
                    <nav class="article-breadcrumbs" aria-label="Breadcrumb">
                        <a href="../index.html">Home</a>
                        <span aria-hidden="true">&rsaquo;</span>
                        <a href="../blog.html">Blog</a>
                        <span aria-hidden="true">&rsaquo;</span>
                        <a href="../blog.html?categoria={slugify(category)}">{category}</a>
                    </nav>

                    <span class="article-category-badge">{category}</span>
                    <h1 class="article-title">{title}</h1>
                    <p class="article-lead">{lead}</p>

                    <div class="article-meta-bar">
                        <div class="article-author-mini">
                            <img src="../francesca-posizionamento.jpg" alt="Francesca Grandi - Mental Coach">
                            <span>Francesca Grandi</span>
                        </div>
                        <span>&bull;</span>
                        <time datetime="{date_iso}">{date_it}</time>
                        <span>&bull;</span>
                        <span>{read_label}</span>
                    </div>
                </div>
            </header>

            <div class="article-content-wrap">
                {toc_html}

                <div class="article-body">
                    {body_html}
                </div>

                <!-- CTA COACHING INDIVIDUALE -->
                <section class="article-coach-section" aria-label="Percorsi di coaching individuale">
                    <span class="eyebrow">Coaching individuale 1:1</span>
                    <h2 class="article-coach-title">Il cambiamento inizia da una decisione.</h2>
                    <p class="article-coach-text">
                        Se senti che è arrivato il momento di smettere di rimandare, liberarti dal giudizio degli altri e costruire la disciplina mentale per passare all'azione, scopri i miei percorsi individuali di coaching.
                    </p>
                    <div class="article-cta-actions">
                        <a href="../index.html#offerte" class="btn btn-primary">
                            <span>VEDI LE OFFERTE</span>
                        </a>
                        <a href="../index.html#chi-sono" class="btn btn-outline">
                            <span>CHI SONO</span>
                        </a>
                    </div>
                </section>

                <!-- AUTHOR CARD -->
                <div class="article-author-card">
                    <img src="../francesca-posizionamento.jpg" alt="Francesca Grandi - Mental Coach" class="article-author-photo">
                    <div class="article-author-info">
                        <h4>Francesca Grandi</h4>
                        <div class="article-author-role">Mental Coach</div>
                        <p class="article-author-bio">
                            Aiuto donne con un progetto o un business a esporsi online con più sicurezza e costanza, senza farsi bloccare da giudizio, confronto e paura di non essere abbastanza.
                        </p>
                        <a href="../index.html#chi-sono" style="color: var(--magenta); font-weight: 700; font-size: 0.88rem; display: inline-block; margin-top: 0.5rem;">
                            Scopri chi sono &rarr;
                        </a>
                    </div>
                </div>
            </div>
        </article>

        {related_html}
    </main>

{render_footer("../")}

    <script src="../brand.js?v=12"></script>
</body>
</html>
"""


def generate_blog_index(posts, is_subdir=False):
    sorted_posts = sorted(posts, key=lambda x: x['date'], reverse=True)
    rel_root = "../" if is_subdir else ""
    art_prefix = "" if is_subdir else "blog/"

    pills_html = '<button type="button" class="category-pill active" data-category="all">Tutti gli articoli</button>\n'
    for cat in CATEGORIES:
        slug_cat = slugify(cat)
        pills_html += f'<button type="button" class="category-pill" data-category="{slug_cat}">{cat}</button>\n'

    cards_html = ""
    for p in sorted_posts:
        cat_slug = slugify(p['category'])
        cards_html += f"""
        <article class="blog-card" data-category="{cat_slug}" data-title="{p['title'].lower()}" data-desc="{p['description'].lower()}" data-keywords="{p.get('keywords', '').lower()}">
            <div class="blog-card-body">
                <span class="blog-card-badge-inline">{p['category']}</span>
                <div class="blog-card-meta">
                    <span>{format_date_it(p['date'])}</span>
                    <span class="blog-card-meta-dot"></span>
                    <span>{p['read_time']}</span>
                </div>
                <h2 class="blog-card-title">{p['title']}</h2>
                <p class="blog-card-excerpt">{p['description'][:145]}...</p>
                <div class="blog-card-footer">
                    <a href="{art_prefix}{p['slug']}.html" class="blog-card-cta">
                        <span>Leggi l'articolo</span>
                        <span aria-hidden="true">&rarr;</span>
                    </a>
                </div>
            </div>
        </article>
        """

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-VEPES2CTFW"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag("js", new Date());
      gtag("config", "G-VEPES2CTFW");
    </script>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="p:domain_verify" content="1c009dc2ecd5c06d8b2d73465774e7c8"/>
    <title>Blog – Crescita personale e mental coaching | Francesca Grandi</title>
    <meta name="description" content="Articoli, riflessioni pratiche e strategie di mental coaching per superare i blocchi mentali, gestire l'overthinking, vincere il perfezionismo e passare all'azione.">
    <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
    <link rel="canonical" href="{SITE_URL}/blog.html">

    <!-- Open Graph -->
    <meta property="og:locale" content="it_IT">
    <meta property="og:type" content="website">
    <meta property="og:url" content="{SITE_URL}/blog.html">
    <meta property="og:site_name" content="Francesca Grandi | Mental Coach">
    <meta property="og:title" content="Blog – Crescita personale e mental coaching | Francesca Grandi">
    <meta property="og:description" content="Spunti concreti per fare ordine nella testa, superare i blocchi interiori e allenare la disciplina mentale.">
    <meta property="og:image" content="{SITE_URL}/francesca_hero.jpg">

    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="Blog – Crescita personale e mental coaching | Francesca Grandi">
    <meta name="twitter:description" content="Spunti concreti per fare ordine nella testa, superare i blocchi interiori e allenare la disciplina mentale.">
    <meta name="twitter:image" content="{SITE_URL}/francesca_hero.jpg">

    <!-- Schema.org -->
    <script type="application/ld+json">
    {{
      "@context": "https://schema.org",
      "@type": "Blog",
      "name": "Blog – Crescita personale e mental coaching | Francesca Grandi",
      "url": "{SITE_URL}/blog.html",
      "description": "Articoli, riflessioni pratiche e strategie di mental coaching per superare i blocchi mentali, gestire l'overthinking, vincere il perfezionismo e passare all'azione.",
      "author": {{
        "@type": "Person",
        "@id": "{SITE_URL}/#person",
        "name": "Francesca Grandi",
        "jobTitle": "Mental Coach"
      }}
    }}
    </script>

    <!-- Fonts: Montserrat + Inter -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@700;800;900&display=swap" rel="stylesheet">

    <!-- CSS -->
    <link rel="stylesheet" href="{rel_root}brand.css?v=7">
    <link rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}">
</head>
<body>

{render_header(rel_root, active_page="blog")}

    <main>
        <!-- HERO BLOG -->
        <section class="blog-hero">
            <div class="container container-narrow">
                <span class="eyebrow">Risorse &amp; approfondimenti</span>
                <h1 class="blog-hero-title">
                    Blog – Crescita personale e <span class="text-magenta">mental coaching.</span>
                </h1>
                <p class="blog-hero-desc">
                    Uno spazio diretto e concreto per chi vuole fare ordine nella testa, smontare i blocchi interiori e trasformare le intenzioni in disciplina e azioni reali.
                </p>
            </div>
        </section>

        <!-- RICERCA & FILTRO CATEGORIE -->
        <section class="blog-controls-section" aria-label="Filtri e ricerca articoli">
            <div class="container">
                <div class="blog-controls-wrap">
                    <div class="blog-search-box">
                        <svg class="blog-search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                        <input type="text" id="blogSearchInput" class="blog-search-input" placeholder="Cerca un argomento (es. overthinking, perfezionismo, disciplina)..." aria-label="Cerca articoli nel blog">
                        <button type="button" id="blogSearchClear" class="blog-search-clear" aria-label="Cancella ricerca">&times;</button>
                    </div>

                    <nav class="blog-categories-nav" aria-label="Filtra per categoria">
                        {pills_html}
                    </nav>

                    <div id="blogFilterStatus" class="blog-filter-status" aria-live="polite"></div>
                </div>
            </div>
        </section>

        <!-- GRIGLIA DEGLI ARTICOLI -->
        <section class="blog-articles-section">
            <div class="container">
                <div class="blog-grid" id="blogGrid">
                    {cards_html}

                    <div class="blog-empty-state" id="blogEmptyState">
                        <h3>Nessun articolo trovato</h3>
                        <p>Non ci sono articoli che corrispondono ai tuoi criteri di ricerca. Prova con una parola chiave diversa o seleziona "Tutti gli articoli".</p>
                        <button type="button" id="resetFiltersBtn" class="btn btn-outline btn-sm" style="margin-top: 1.25rem;">
                            <span>MOSTRA TUTTI GLI ARTICOLI</span>
                        </button>
                    </div>
                </div>
            </div>
        </section>

        <!-- CTA FINALE BLOG -->
        <section class="blog-cta-band">
            <div class="container container-narrow">
                <span class="eyebrow">Coaching individuale</span>
                <h2 class="section-heading">
                    IL CAMBIAMENTO INIZIA DA UNA <span class="hl-magenta">DECISIONE.</span>
                </h2>
                <p class="section-lead">
                    Leggere aiuta a capire, ma la svolta arriva quando inizi a lavorare concretamente sui tuoi schemi mentali e sulle tue azioni quotidiane.
                </p>
                <div style="display:flex;gap:1rem;justify-content:center;flex-wrap:wrap;">
                    <a href="{rel_root}index.html#offerte" class="btn btn-primary">
                        <span>VEDI LE OFFERTE</span>
                    </a>
                    <a href="{rel_root}index.html#chi-sono" class="btn btn-outline">
                        <span>CHI SONO</span>
                    </a>
                </div>
            </div>
        </section>
    </main>

{render_footer(rel_root)}

    <script src="{rel_root}brand.js?v=12"></script>

    <!-- Client-side Blog Filtering & Search Engine -->
    <script>
    (function() {{
        const searchInput = document.getElementById('blogSearchInput');
        const clearBtn = document.getElementById('blogSearchClear');
        const pills = document.querySelectorAll('.category-pill');
        const cards = document.querySelectorAll('.blog-card');
        const emptyState = document.getElementById('blogEmptyState');
        const statusEl = document.getElementById('blogFilterStatus');
        const resetBtn = document.getElementById('resetFiltersBtn');

        let activeCategory = 'all';

        const params = new URLSearchParams(window.location.search);
        const urlCat = params.get('categoria');
        if (urlCat) {{
            const matchingPill = Array.from(pills).find(p => p.getAttribute('data-category') === urlCat);
            if (matchingPill) {{
                pills.forEach(p => p.classList.remove('active'));
                matchingPill.classList.add('active');
                activeCategory = urlCat;
            }}
        }}

        function filterArticles() {{
            const query = searchInput.value.trim().toLowerCase();
            let visibleCount = 0;

            clearBtn.style.display = query.length > 0 ? 'block' : 'none';

            cards.forEach(card => {{
                const cardCat = card.getAttribute('data-category');
                const title = card.getAttribute('data-title') || '';
                const desc = card.getAttribute('data-desc') || '';
                const keywords = card.getAttribute('data-keywords') || '';

                const matchesCat = (activeCategory === 'all' || cardCat === activeCategory);
                const matchesSearch = query === '' || title.includes(query) || desc.includes(query) || keywords.includes(query);

                if (matchesCat && matchesSearch) {{
                    card.style.display = 'flex';
                    visibleCount++;
                }} else {{
                    card.style.display = 'none';
                }}
            }});

            if (visibleCount === 0) {{
                emptyState.style.display = 'block';
                statusEl.textContent = 'Nessun articolo trovato.';
            }} else {{
                emptyState.style.display = 'none';
                if (query !== '' || activeCategory !== 'all') {{
                    statusEl.textContent = `${{visibleCount}} articol${{visibleCount === 1 ? 'o' : 'i'}} trovat${{visibleCount === 1 ? 'o' : 'i'}}`;
                }} else {{
                    statusEl.textContent = '';
                }}
            }}
        }}

        pills.forEach(pill => {{
            pill.addEventListener('click', () => {{
                pills.forEach(p => p.classList.remove('active'));
                pill.classList.add('active');
                activeCategory = pill.getAttribute('data-category');
                filterArticles();
            }});
        }});

        searchInput.addEventListener('input', filterArticles);

        clearBtn.addEventListener('click', () => {{
            searchInput.value = '';
            filterArticles();
            searchInput.focus();
        }});

        if (resetBtn) {{
            resetBtn.addEventListener('click', () => {{
                searchInput.value = '';
                activeCategory = 'all';
                pills.forEach(p => p.classList.remove('active'));
                pills[0].classList.add('active');
                filterArticles();
            }});
        }}

        filterArticles();
    }})();
    </script>
</body>
</html>
"""


def update_sitemap(posts):
    sitemap_path = os.path.join(BASE_DIR, 'sitemap.xml')
    today = datetime.now().strftime('%Y-%m-%d')

    urls = [
        {"loc": f"{SITE_URL}/", "priority": "1.0", "changefreq": "weekly"},
        {"loc": f"{SITE_URL}/blog.html", "priority": "0.9", "changefreq": "weekly"},
        {"loc": f"{SITE_URL}/privacy.html", "priority": "0.4", "changefreq": "monthly"}
    ]

    for p in posts:
        urls.append({
            "loc": f"{SITE_URL}/blog/{p['slug']}.html",
            "lastmod": p['date'],
            "priority": "0.8",
            "changefreq": "monthly"
        })

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    ]
    for u in urls:
        xml_lines.append('  <url>')
        xml_lines.append(f'    <loc>{u["loc"]}</loc>')
        xml_lines.append(f'    <lastmod>{u.get("lastmod", today)}</lastmod>')
        xml_lines.append(f'    <changefreq>{u["changefreq"]}</changefreq>')
        xml_lines.append(f'    <priority>{u["priority"]}</priority>')
        xml_lines.append('  </url>')
    xml_lines.append('</urlset>')

    with open(sitemap_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(xml_lines) + '\n')
    print(f"Sitemap aggiornata con {len(urls)} URL.")


def main():
    os.makedirs(POSTS_DIR, exist_ok=True)
    os.makedirs(BLOG_DIR, exist_ok=True)

    post_files = sorted(glob.glob(os.path.join(POSTS_DIR, '*.md')))
    print(f"Trovati {len(post_files)} file Markdown in blog/posts/")

    parsed_posts = []
    bodies = []
    tocs = []

    for filepath in post_files:
        post, body = parse_markdown_post(filepath)
        body_html, toc = markdown_to_html(body)
        parsed_posts.append(post)
        bodies.append(body_html)
        tocs.append(toc)

    for i, post in enumerate(parsed_posts):
        out_filepath = os.path.join(BLOG_DIR, f"{post['slug']}.html")
        page_html = generate_article_page(post, bodies[i], tocs[i], parsed_posts)
        with open(out_filepath, 'w', encoding='utf-8') as f:
            f.write(page_html)
        print(f"Generato articolo: blog/{post['slug']}.html")

    blog_index_html_root = generate_blog_index(parsed_posts, is_subdir=False)
    with open(os.path.join(BASE_DIR, 'blog.html'), 'w', encoding='utf-8') as f:
        f.write(blog_index_html_root)

    blog_index_html_sub = generate_blog_index(parsed_posts, is_subdir=True)
    with open(os.path.join(BLOG_DIR, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(blog_index_html_sub)
    print("Generata pagina archivio blog.html e blog/index.html")

    update_sitemap(parsed_posts)
    print("Build completata con successo!")


if __name__ == '__main__':
    main()
