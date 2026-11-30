#!/usr/bin/env python3
"""
Static Blog Generator for francescagrandi.it
Reads Markdown posts with YAML frontmatter from blog/posts/
Generates:
  - blog/slug.html (SEO-optimized single article pages)
  - blog.html & blog/index.html (Blog archive with search & category filtering)
  - sitemap.xml (Updated with all articles)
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

    # Defaults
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

def markdown_to_html(md_text):
    # Extracts headings for Table of Contents
    toc = []
    lines = md_text.split('\n')
    parsed_lines = []
    in_list = False
    list_type = None

    for line in lines:
        stripped = line.strip()

        # Check for headings
        h2_match = re.match(r'^##\s+(.+)$', stripped)
        h3_match = re.match(r'^###\s+(.+)$', stripped)

        if h2_match:
            if in_list:
                parsed_lines.append(f'</{list_type}>')
                in_list = False
            title = h2_match.group(1).strip()
            h_id = slugify(title)
            toc.append({'level': 2, 'title': title, 'id': h_id})
            parsed_lines.append(f'<h2 id="{h_id}">{title}</h2>')
            continue

        if h3_match:
            if in_list:
                parsed_lines.append(f'</{list_type}>')
                in_list = False
            title = h3_match.group(1).strip()
            h_id = slugify(title)
            toc.append({'level': 3, 'title': title, 'id': h_id})
            parsed_lines.append(f'<h3 id="{h_id}">{title}</h3>')
            continue

        # Check for blockquote
        if stripped.startswith('>'):
            if in_list:
                parsed_lines.append(f'</{list_type}>')
                in_list = False
            quote_content = stripped[1:].strip()
            parsed_lines.append(f'<blockquote><p>{quote_content}</p></blockquote>')
            continue

        # Check for callout box [ESERCIZIO PRATICO] or [RIFLESSIONE]
        if stripped.startswith('[CALLOUT]') or stripped.startswith('[ESERCIZIO]'):
            parsed_lines.append('<div class="article-callout">')
            continue
        if stripped == '[/CALLOUT]' or stripped == '[/ESERCIZIO]':
            parsed_lines.append('</div>')
            continue

        # Unordered list items
        if stripped.startswith('- ') or stripped.startswith('* '):
            if not in_list:
                in_list = True
                list_type = 'ul'
                parsed_lines.append('<ul>')
            item_text = stripped[2:].strip()
            # Replace bold and italics
            item_text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', item_text)
            item_text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', item_text)
            parsed_lines.append(f'<li>{item_text}</li>')
            continue

        # Close list if line is not a list item
        if in_list and not (stripped.startswith('- ') or stripped.startswith('* ')):
            parsed_lines.append(f'</{list_type}>')
            in_list = False

        if not stripped:
            continue

        # Horizontal rule
        if stripped in ('---', '***', '___'):
            parsed_lines.append('<hr class="article-divider">')
            continue

        # Standard paragraph
        p_text = stripped
        p_text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', p_text)
        p_text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', p_text)
        # Inline links [text](url)
        p_text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', p_text)
        parsed_lines.append(f'<p>{p_text}</p>')

    if in_list:
        parsed_lines.append(f'</{list_type}>')

    return '\n'.join(parsed_lines), toc

def format_date_it(date_str):
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
        months = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", 
                  "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
        return f"{dt.day} {months[dt.month - 1]} {dt.year}"
    except Exception:
        return date_str

def generate_article_page(post, body_html, toc, all_posts):
    slug = post['slug']
    title = post['title']
    desc = post['description']
    category = post['category']
    date_iso = post['date']
    date_it = format_date_it(date_iso)
    read_time = post['read_time']
    read_label = read_time if "di lettura" in read_time else f"{read_time} di lettura"
    image = post.get('image', '')
    image_alt = post.get('image_alt', '')
    lead = post.get('lead', desc)
    keywords = post.get('keywords', 'mental coach, crescita personale, superare i blocchi mentali, metodo grandi')
    meta_title = post.get('meta_title', f"{title} | Francesca Grandi")

    # Resolve image url for OG/Schema fallback
    if image:
        image_url = f"{SITE_URL}/{image}" if not image.startswith('http') else image
    else:
        image_url = f"{SITE_URL}/mindset-queen-logo.png"
    canonical_url = f"{SITE_URL}/blog/{slug}.html"

    # Schema.org Article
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
            "url": f"{SITE_URL}/chi-sono.html",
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
            "url": SITE_URL,
            "logo": {
                "@type": "ImageObject",
                "url": f"{SITE_URL}/mindset-queen-logo.png"
            }
        },
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": canonical_url
        }
    }

    # Schema.org BreadcrumbList
    schema_breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Home",
                "item": f"{SITE_URL}/"
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": "Blog",
                "item": f"{SITE_URL}/blog.html"
            },
            {
                "@type": "ListItem",
                "position": 3,
                "name": category,
                "item": f"{SITE_URL}/blog.html?categoria={slugify(category)}"
            },
            {
                "@type": "ListItem",
                "position": 4,
                "name": title,
                "item": canonical_url
            }
        ]
    }

    # Table of contents HTML
    toc_html = ""
    if len(toc) >= 2:
        toc_items = "".join([f'<li><a href="#{item["id"]}">{item["title"]}</a></li>' for item in toc])
        toc_html = f"""
        <div class="article-toc" role="navigation" aria-label="Indice dei contenuti">
            <div class="article-toc-title">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
                <span>In questo articolo:</span>
            </div>
            <ul class="article-toc-list">
                {toc_items}
            </ul>
        </div>
        """

    # Related posts (up to 3, excluding self)
    related = [p for p in all_posts if p['slug'] != slug]
    # prioritize same category
    same_cat = [p for p in related if p['category'] == category]
    other_cat = [p for p in related if p['category'] != category]
    related_posts = (same_cat + other_cat)[:3]

    related_html = ""
    if related_posts:
        cards_html = ""
        for r in related_posts:
            media_markup = ""
            badge_markup = ""
            card_extra_class = ""
            if r.get('image'):
                img_src = r['image']
                if not img_src.startswith('../') and not img_src.startswith('http'):
                    img_src = f"../{img_src}"
                media_markup = f"""
                <div class="blog-card-media">
                    <img src="{img_src}" alt="{r.get('image_alt', '')}" class="blog-card-img" loading="lazy">
                    <span class="blog-card-badge">{r['category']}</span>
                </div>
                """
            else:
                card_extra_class = "blog-card-textonly"
                badge_markup = f'<span class="blog-card-badge-inline">{r["category"]}</span>'

            cards_html += f"""
            <article class="blog-card {card_extra_class}">
                {media_markup}
                <div class="blog-card-body">
                    {badge_markup}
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
                    <span class="section-tag">APPROFONDIMENTI</span>
                    <h2 class="section-title">Articoli <span class="serif-italic text-magenta">correlati</span></h2>
                </div>
                <div class="blog-grid">
                    {cards_html}
                </div>
            </div>
        </section>
        """

    page_html = f"""<!DOCTYPE html>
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

    <!-- Open Graph / Meta -->
    <meta property="og:locale" content="it_IT">
    <meta property="og:type" content="article">
    <meta property="og:url" content="{canonical_url}">
    <meta property="og:site_name" content="Francesca Grandi | Mental Coach">
    <meta property="og:title" content="{meta_title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:image" content="{image_url}">
    <meta property="article:published_time" content="{date_iso}">
    <meta property="article:section" content="{category}">
    <meta property="article:author" content="https://www.francescagrandi.it/chi-sono.html">

    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{meta_title}">
    <meta name="twitter:description" content="{desc}">
    <meta name="twitter:image" content="{image_url}">

    <!-- Dati Strutturati Schema.org -->
    <script type="application/ld+json">
    {json.dumps(schema_article, ensure_ascii=False, indent=2)}
    </script>
    <script type="application/ld+json">
    {json.dumps(schema_breadcrumb, ensure_ascii=False, indent=2)}
    </script>

    <!-- Fonts: Instrument Serif + Plus Jakarta Sans -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">

    <!-- CSS -->
    <link rel="stylesheet" href="../brand.css?v=3">
    <link rel="icon" type="image/png" href="../mindset-queen-logo.png">
</head>
<body class="article-page">

    <!-- HEADER & NAVIGATION -->
    <header class="site-header" id="top">
        <div class="container nav-container">
            <a href="../index.html" class="brand-logo" aria-label="Francesca Grandi Home">
                <span class="brand-name">Francesca Grandi</span>
                <span class="brand-tagline">Mental Coach</span>
            </a>

            <nav aria-label="Menu Principale">
                <ul class="nav-menu">
                    <li><a href="../index.html" class="nav-link">Home</a></li>
                    <li><a href="../chi-sono.html" class="nav-link">Chi Sono</a></li>
                    <li><a href="../approccio.html" class="nav-link">Il Mio Approccio</a></li>
                    <li><a href="../servizi.html" class="nav-link">Lavoriamo Insieme</a></li>
                    <li><a href="../blog.html" class="nav-link active">Blog</a></li>
                    <li><a href="../contatti.html" class="nav-link">Contatti</a></li>
                </ul>
            </nav>

            <div class="nav-actions">
                <a href="../contatti.html" class="btn btn-primary btn-sm">
                    <span>PARLIAMONE</span>
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>
                </a>
            </div>

            <button class="mobile-toggle" aria-label="Apri menu di navigazione" aria-expanded="false">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
            </button>
        </div>
    </header>

    <!-- MOBILE DRAWER -->
    <div class="mobile-nav" role="dialog" aria-modal="true" aria-label="Menu Mobile">
        <ul class="mobile-links">
            <li><a href="../index.html">Home</a></li>
            <li><a href="../chi-sono.html">Chi Sono</a></li>
            <li><a href="../approccio.html">Il Mio Approccio</a></li>
            <li><a href="../servizi.html">Lavoriamo Insieme</a></li>
            <li><a href="../blog.html" class="active">Blog</a></li>
            <li><a href="../contatti.html">Contatti</a></li>
        </ul>
        <div style="margin-top: 2rem;">
            <a href="../contatti.html" class="btn btn-primary" style="width: 100%;">
                <span>PARLIAMONE SU WHATSAPP</span>
            </a>
        </div>
    </div>

    <main>
        <!-- ARTICLE HEADER -->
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
                            <img src="../francesca-grandi.jpg" alt="Francesca Grandi - Mental Coach">
                            <span>Francesca Grandi</span>
                        </div>
                        <span>&bull;</span>
                        <time datetime="{date_iso}">{date_it}</time>
                        <span>&bull;</span>
                        <span>{read_label}</span>
                    </div>
                </div>
            </header>

            <!-- ARTICLE CONTENT BODY -->
            <div class="article-content-wrap">
                {toc_html}

                <div class="article-body">
                    {body_html}
                </div>

                <!-- SEZIONE PRESENTAZIONE METODO GRANDI & CONVERSIONE CTA -->
                <section class="article-coach-section" aria-label="Percorso Metodo Grandi">
                    <div class="article-coach-kicker">IL MIO APPROCCIO DI MENTAL COACHING</div>
                    <h2 class="article-coach-title">Fai ordine nella testa e passa all'azione con il Metodo Grandi</h2>
                    <p class="article-coach-text">
                        Nella mia attività di Mental Coach aiuto le persone a superare i blocchi mentali, gestire l'overthinking e il perfezionismo, trasformando le buone intenzioni in risultati tangibili e sostenibili. Non con teorie astratte, ma attraverso un percorso individuale 1:1, strumenti pratici per la tua quotidianità e supporto costante.
                    </p>

                    <div class="article-cta-box">
                        <p class="article-cta-quote">
                            «Se senti che è arrivato il momento di <span>fare ordine nella tua testa</span>, superare i tuoi blocchi e trasformare i tuoi obiettivi in azioni concrete, <span>scopri il Metodo Grandi</span>.»
                        </p>
                        <div class="article-cta-actions">
                            <a href="../approccio.html" class="btn btn-outline" style="color: #fff; border-color: rgba(255,255,255,0.4);">
                                <span>SCOPRI IL METODO GRANDI</span>
                                <span aria-hidden="true">&rarr;</span>
                            </a>
                            <a href="../contatti.html" class="btn btn-primary">
                                <span>CHIAMATA CONOSCITIVA GRATUITA (30 MIN)</span>
                            </a>
                            <a href="https://wa.me/message/DOIWIZUOJGNUI1" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-wa" style="padding: 0.85rem 1.4rem;">
                                <svg viewBox="0 0 24 24" fill="currentColor" width="18" height="18" aria-hidden="true"><path d="M12.04 2c-5.46 0-9.91 4.45-9.91 9.91 0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91 0-2.65-1.03-5.14-2.9-7.01A9.82 9.82 0 0 0 12.04 2zm5.78 14.15c-.24.67-1.39 1.28-1.92 1.36-.5.08-1.14.12-3.69-.94-3.26-1.35-5.36-4.66-5.52-4.88-.16-.22-1.33-1.77-1.33-3.38 0-1.61.84-2.4 1.14-2.73.3-.33.65-.41.87-.41.22 0 .43.002.62.012.2.01.47-.076.73.55.27.65.92 2.25 1 2.42.08.17.14.37.03.59-.11.22-.17.36-.33.56-.16.2-.34.45-.49.6-.16.16-.33.34-.14.67.19.33.84 1.39 1.8 2.25 1.24 1.1 2.28 1.44 2.61 1.6.33.16.52.14.71-.08.19-.22.82-.95 1.04-1.28.22-.33.44-.27.74-.16.3.11 1.91.9 2.24 1.06.33.16.55.24.63.38.08.14.08.82-.16 1.49z"/></svg>
                                <span>WHATSAPP DIRETTO</span>
                            </a>
                        </div>
                    </div>
                </section>

                <!-- AUTHOR CARD -->
                <div class="article-author-card">
                    <img src="../francesca-grandi.jpg" alt="Francesca Grandi - Mental Coach" class="article-author-photo">
                    <div class="article-author-info">
                        <h4>Francesca Grandi</h4>
                        <div class="article-author-role">Mental Coach &bull; Ideatrice del Metodo Grandi</div>
                        <p class="article-author-bio">
                            Aiuto le persone a uscire dalla confusione, superare i blocchi mentali e trasformare le proprie idee in passi concreti, personali o professionali, senza snaturare chi sono.
                        </p>
                        <a href="../chi-sono.html" style="color: var(--magenta); font-weight: 700; font-size: 0.9rem; text-decoration: none;">
                            Scopri la mia storia &rarr;
                        </a>
                    </div>
                </div>
            </div>
        </article>

        <!-- ARTICOLI CORRELATI -->
        {related_html}
    </main>

    <!-- FOOTER -->
    <footer class="site-footer">
        <div class="container">
            <div class="footer-top">
                <div class="footer-brand">
                    <h3>Francesca Grandi</h3>
                    <div class="footer-motto">Fai ordine nella testa. Realizza i tuoi obiettivi.</div>
                    <p class="footer-desc">
                        Mental coaching individuale con il Metodo Grandi. Percorsi su misura per fare chiarezza, superare i blocchi interiori e passare all'azione con disciplina e serenità.
                    </p>
                </div>

                <div class="footer-col">
                    <h4>Navigazione</h4>
                    <ul class="footer-links-list">
                        <li><a href="../index.html">Home</a></li>
                        <li><a href="../chi-sono.html">Chi Sono</a></li>
                        <li><a href="../approccio.html">Il Mio Approccio</a></li>
                        <li><a href="../servizi.html">Lavoriamo Insieme</a></li>
                        <li><a href="../blog.html">Blog</a></li>
                        <li><a href="../contatti.html">Contatti &amp; Call</a></li>
                    </ul>
                </div>

                <div class="footer-col">
                    <h4>Connettiti</h4>
                    <ul class="footer-links-list">
                        <li><a href="https://www.instagram.com/francescagrandicoach/" target="_blank" rel="noopener noreferrer">Instagram (@francescagrandicoach)</a></li>
                        <li><a href="https://www.youtube.com/channel/UCCeq55lGv98rXe3TZwWAmkA" target="_blank" rel="noopener noreferrer">YouTube Channel</a></li>
                        <li><a href="https://wa.me/message/DOIWIZUOJGNUI1" target="_blank" rel="noopener noreferrer">WhatsApp Diretto</a></li>
                    </ul>
                </div>
            </div>

            <div class="footer-bottom">
                <p>&copy; 2026 Francesca Grandi &bull; Mental Coach. P.IVA 02861070031. Tutti i diritti riservati.</p>
                <div class="footer-legal-links">
                    <a href="../privacy.html">Privacy Policy</a>
                    <a href="../privacy.html#cookie">Cookie Policy</a>
                    <a href="../contatti.html">Note Legali</a>
                </div>
            </div>
        </div>
    </footer>

    <!-- COOKIE BANNER -->
    <div class="cookie-banner" id="cookieBanner" role="region" aria-label="Informativa Cookie">
        <h4>Questo sito rispetta la tua privacy</h4>
        <p>Utilizziamo cookie tecnici per garantire il corretto funzionamento del sito e strumenti statistici anonimizzati per migliorare l'esperienza d'uso.</p>
        <div class="cookie-actions">
            <button class="btn-cookie-accept" id="acceptCookies">Accetta tutti</button>
            <button class="btn-cookie-reject" id="rejectCookies">Solo necessari</button>
            <a href="../privacy.html#cookie" style="font-size: 0.78rem; color: var(--text-inverse-muted); text-decoration: underline;">Maggiori info</a>
        </div>
    </div>

    <!-- Script -->
    <script src="../brand.js?v=3"></script>
</body>
</html>
"""
    return page_html

def generate_blog_index(posts, is_subdir=False):
    # Sort by date descending
    sorted_posts = sorted(posts, key=lambda x: x['date'], reverse=True)

    rel_root = "../" if is_subdir else ""
    art_prefix = "" if is_subdir else "blog/"

    # Categories pills
    pills_html = '<button type="button" class="category-pill active" data-category="all">Tutti gli articoli</button>\n'
    for cat in CATEGORIES:
        slug_cat = slugify(cat)
        pills_html += f'<button type="button" class="category-pill" data-category="{slug_cat}">{cat}</button>\n'

    # Cards HTML
    cards_html = ""
    for p in sorted_posts:
        cat_slug = slugify(p['category'])
        media_markup = ""
        badge_markup = ""
        card_extra_class = ""
        if p.get('image'):
            img_src = p['image']
            if is_subdir:
                img_src = f"../{img_src}" if not img_src.startswith('../') and not img_src.startswith('http') else img_src
            media_markup = f"""
            <div class="blog-card-media">
                <img src="{img_src}" alt="{p.get('image_alt', '')}" class="blog-card-img" loading="lazy">
                <span class="blog-card-badge">{p['category']}</span>
            </div>
            """
        else:
            card_extra_class = "blog-card-textonly"
            badge_markup = f'<span class="blog-card-badge-inline">{p["category"]}</span>'

        cards_html += f"""
        <article class="blog-card {card_extra_class}" data-category="{cat_slug}" data-title="{p['title'].lower()}" data-desc="{p['description'].lower()}" data-keywords="{p.get('keywords', '').lower()}">
            {media_markup}
            <div class="blog-card-body">
                {badge_markup}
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

    index_html = f"""<!DOCTYPE html>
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
    <meta property="og:description" content="Spunti concreti per fare ordine nella testa, superare i blocchi interiori e realizzare i tuoi obiettivi con il Metodo Grandi.">
    <meta property="og:image" content="{SITE_URL}/Ritratto%20professionale%20tra%20tende%20morbide.png">

    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="Blog – Crescita personale e mental coaching | Francesca Grandi">
    <meta name="twitter:description" content="Spunti concreti per fare ordine nella testa, superare i blocchi interiori e realizzare i tuoi obiettivi con il Metodo Grandi.">
    <meta name="twitter:image" content="{SITE_URL}/Ritratto%20professionale%20tra%20tende%20morbide.png">

    <!-- Dati Strutturati Schema.org (Blog) -->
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

    <!-- Fonts: Instrument Serif + Plus Jakarta Sans -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">

    <!-- CSS -->
    <link rel="stylesheet" href="{rel_root}brand.css?v=3">
    <link rel="icon" type="image/png" href="{rel_root}mindset-queen-logo.png">
</head>
<body>

    <!-- HEADER & NAVIGATION -->
    <header class="site-header" id="top">
        <div class="container nav-container">
            <a href="{rel_root}index.html" class="brand-logo" aria-label="Francesca Grandi Home">
                <span class="brand-name">Francesca Grandi</span>
                <span class="brand-tagline">Mental Coach</span>
            </a>

            <nav aria-label="Menu Principale">
                <ul class="nav-menu">
                    <li><a href="{rel_root}index.html" class="nav-link">Home</a></li>
                    <li><a href="{rel_root}chi-sono.html" class="nav-link">Chi Sono</a></li>
                    <li><a href="{rel_root}approccio.html" class="nav-link">Il Mio Approccio</a></li>
                    <li><a href="{rel_root}servizi.html" class="nav-link">Lavoriamo Insieme</a></li>
                    <li><a href="{rel_root}blog.html" class="nav-link active">Blog</a></li>
                    <li><a href="{rel_root}contatti.html" class="nav-link">Contatti</a></li>
                </ul>
            </nav>

            <div class="nav-actions">
                <a href="{rel_root}contatti.html" class="btn btn-primary btn-sm">
                    <span>PARLIAMONE</span>
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>
                </a>
            </div>

            <button class="mobile-toggle" aria-label="Apri menu di navigazione" aria-expanded="false">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
            </button>
        </div>
    </header>

    <!-- MOBILE DRAWER -->
    <div class="mobile-nav" role="dialog" aria-modal="true" aria-label="Menu Mobile">
        <ul class="mobile-links">
            <li><a href="{rel_root}index.html">Home</a></li>
            <li><a href="{rel_root}chi-sono.html">Chi Sono</a></li>
            <li><a href="{rel_root}approccio.html">Il Mio Approccio</a></li>
            <li><a href="{rel_root}servizi.html">Lavoriamo Insieme</a></li>
            <li><a href="{rel_root}blog.html" class="active">Blog</a></li>
            <li><a href="{rel_root}contatti.html">Contatti</a></li>
        </ul>
        <div style="margin-top: 2rem;">
            <a href="{rel_root}contatti.html" class="btn btn-primary" style="width: 100%;">
                <span>PARLIAMONE SU WHATSAPP</span>
            </a>
        </div>
    </div>

    <main>
        <!-- HERO BLOG -->
        <section class="blog-hero">
            <div class="container container-narrow">
                <span class="section-tag">RISORSE &amp; APPROFONDIMENTI</span>
                <h1 class="blog-hero-title">
                    Blog – Crescita personale e <br>
                    <span class="serif-italic text-magenta">mental coaching.</span>
                </h1>
                <p class="blog-hero-desc">
                    Uno spazio dedicato a chi desidera fare ordine nella testa, sciogliere la confusione e superare i blocchi interiori. Qui troverai riflessioni pratiche, strumenti di consapevolezza e strategie per trasformare le tue idee in azioni reali e costanti.
                </p>
            </div>
        </section>

        <!-- RICERCA & FILTRO CATEGORIE -->
        <section class="blog-controls-section" aria-label="Filtri e ricerca articoli">
            <div class="container">
                <div class="blog-controls-wrap">
                    <!-- Barra di Ricerca Live -->
                    <div class="blog-search-box">
                        <svg class="blog-search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                        <input type="text" id="blogSearchInput" class="blog-search-input" placeholder="Cerca un argomento (es. overthinking, perfezionismo, paura, abitudini)..." aria-label="Cerca articoli nel blog">
                        <button type="button" id="blogSearchClear" class="blog-search-clear" aria-label="Cancella ricerca">&times;</button>
                    </div>

                    <!-- Filtri per Categoria -->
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

                    <!-- Empty State -->
                    <div class="blog-empty-state" id="blogEmptyState">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" width="48" height="48" style="color: var(--text-muted); margin: 0 auto 1rem;"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/><line x1="8" y1="11" x2="14" y2="11"/></svg>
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
        <section class="final-cta-section">
            <div class="container">
                <div class="final-cta-box">
                    <span class="section-tag section-tag-dark">IL TUO PUNTO DI SVOLTA</span>
                    <h2 class="final-cta-title">
                        Pronta a passare dalla teoria <br>
                        <span class="serif-italic text-magenta">all'azione concreta?</span>
                    </h2>
                    <p class="final-cta-desc">
                        Leggere è il primo passo per capire, ma il cambiamento reale avviene quando inizi ad applicare ciò che impari alle tue scelte quotidiane.
                    </p>
                    <div class="final-cta-actions">
                        <a href="{rel_root}contatti.html" class="btn btn-primary" style="padding: 1.15rem 2.4rem;">
                            <span>PRENOTA LA CHIAMATA GRATUITA (30 MIN)</span>
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>
                        </a>
                        <a href="https://wa.me/message/DOIWIZUOJGNUI1" target="_blank" rel="noopener noreferrer" class="btn btn-outline" style="color: #fff; border-color: rgba(255,255,255,0.4); padding: 1.15rem 2rem;">
                            <span>SCRIVIMI SU WHATSAPP</span>
                        </a>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <!-- FOOTER -->
    <footer class="site-footer">
        <div class="container">
            <div class="footer-top">
                <div class="footer-brand">
                    <h3>Francesca Grandi</h3>
                    <div class="footer-motto">Fai ordine nella testa. Realizza i tuoi obiettivi.</div>
                    <p class="footer-desc">
                        Mental coaching individuale con il Metodo Grandi. Percorsi su misura per fare chiarezza, superare i blocchi interiori e passare all'azione con disciplina e serenità.
                    </p>
                </div>

                <div class="footer-col">
                    <h4>Navigazione</h4>
                    <ul class="footer-links-list">
                        <li><a href="{rel_root}index.html">Home</a></li>
                        <li><a href="{rel_root}chi-sono.html">Chi Sono</a></li>
                        <li><a href="{rel_root}approccio.html">Il Mio Approccio</a></li>
                        <li><a href="{rel_root}servizi.html">Lavoriamo Insieme</a></li>
                        <li><a href="{rel_root}blog.html">Blog</a></li>
                        <li><a href="{rel_root}contatti.html">Contatti &amp; Call</a></li>
                    </ul>
                </div>

                <div class="footer-col">
                    <h4>Connettiti</h4>
                    <ul class="footer-links-list">
                        <li><a href="https://www.instagram.com/francescagrandicoach/" target="_blank" rel="noopener noreferrer">Instagram (@francescagrandicoach)</a></li>
                        <li><a href="https://www.youtube.com/channel/UCCeq55lGv98rXe3TZwWAmkA" target="_blank" rel="noopener noreferrer">YouTube Channel</a></li>
                        <li><a href="https://wa.me/message/DOIWIZUOJGNUI1" target="_blank" rel="noopener noreferrer">WhatsApp Diretto</a></li>
                    </ul>
                </div>
            </div>

            <div class="footer-bottom">
                <p>&copy; 2026 Francesca Grandi &bull; Mental Coach. P.IVA 02861070031. Tutti i diritti riservati.</p>
                <div class="footer-legal-links">
                    <a href="{rel_root}privacy.html">Privacy Policy</a>
                    <a href="{rel_root}privacy.html#cookie">Cookie Policy</a>
                    <a href="{rel_root}contatti.html">Note Legali</a>
                </div>
            </div>
        </div>
    </footer>

    <!-- COOKIE BANNER -->
    <div class="cookie-banner" id="cookieBanner" role="region" aria-label="Informativa Cookie">
        <h4>Questo sito rispetta la tua privacy</h4>
        <p>Utilizziamo cookie tecnici per garantire il corretto funzionamento del sito e strumenti statistici anonimizzati per migliorare l'esperienza d'uso.</p>
        <div class="cookie-actions">
            <button class="btn-cookie-accept" id="acceptCookies">Accetta tutti</button>
            <button class="btn-cookie-reject" id="rejectCookies">Solo necessari</button>
            <a href="{rel_root}privacy.html#cookie" style="font-size: 0.78rem; color: var(--text-inverse-muted); text-decoration: underline;">Maggiori info</a>
        </div>
    </div>

    <!-- Script Base -->
    <script src="{rel_root}brand.js?v=3"></script>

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

        // Check URL params on load (e.g. ?categoria=blocchi-mentali-overthinking)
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

            if (query.length > 0) {{
                clearBtn.style.display = 'block';
            }} else {{
                clearBtn.style.display = 'none';
            }}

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

        // Pill clicks
        pills.forEach(pill => {{
            pill.addEventListener('click', () => {{
                pills.forEach(p => p.classList.remove('active'));
                pill.classList.add('active');
                activeCategory = pill.getAttribute('data-category');
                filterArticles();
            }});
        }});

        // Search input
        searchInput.addEventListener('input', filterArticles);

        // Clear button
        clearBtn.addEventListener('click', () => {{
            searchInput.value = '';
            filterArticles();
            searchInput.focus();
        }});

        // Reset button in empty state
        if (resetBtn) {{
            resetBtn.addEventListener('click', () => {{
                searchInput.value = '';
                activeCategory = 'all';
                pills.forEach(p => p.classList.remove('active'));
                pills[0].classList.add('active');
                filterArticles();
            }});
        }}

        // Initial filter run
        filterArticles();
    }})();
    </script>
</body>
</html>
"""
    return index_html

def update_sitemap(posts):
    sitemap_path = os.path.join(BASE_DIR, 'sitemap.xml')
    today = datetime.now().strftime('%Y-%m-%d')

    urls = [
        {"loc": f"{SITE_URL}/", "priority": "1.0", "changefreq": "weekly"},
        {"loc": f"{SITE_URL}/chi-sono.html", "priority": "0.8", "changefreq": "monthly"},
        {"loc": f"{SITE_URL}/approccio.html", "priority": "0.9", "changefreq": "monthly"},
        {"loc": f"{SITE_URL}/servizi.html", "priority": "0.9", "changefreq": "monthly"},
        {"loc": f"{SITE_URL}/blog.html", "priority": "0.9", "changefreq": "weekly"},
        {"loc": f"{SITE_URL}/contatti.html", "priority": "0.8", "changefreq": "monthly"},
        {"loc": f"{SITE_URL}/privacy.html", "priority": "0.5", "changefreq": "monthly"}
    ]

    for p in posts:
        urls.append({
            "loc": f"{SITE_URL}/blog/{p['slug']}.html",
            "lastmod": p['date'],
            "priority": "0.8",
            "changefreq": "monthly"
        })

    xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>',
                 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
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

    post_files = glob.glob(os.path.join(POSTS_DIR, '*.md'))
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

    # Generate individual article HTML pages
    for i, post in enumerate(parsed_posts):
        out_filepath = os.path.join(BLOG_DIR, f"{post['slug']}.html")
        page_html = generate_article_page(post, bodies[i], tocs[i], parsed_posts)
        with open(out_filepath, 'w', encoding='utf-8') as f:
            f.write(page_html)
        print(f"Generato articolo: blog/{post['slug']}.html")

    # Generate blog.html (root) and blog/index.html
    blog_index_html_root = generate_blog_index(parsed_posts, is_subdir=False)
    with open(os.path.join(BASE_DIR, 'blog.html'), 'w', encoding='utf-8') as f:
        f.write(blog_index_html_root)
    
    blog_index_html_sub = generate_blog_index(parsed_posts, is_subdir=True)
    with open(os.path.join(BLOG_DIR, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(blog_index_html_sub)
    print("Generata pagina archivio blog.html e blog/index.html")

    # Update sitemap
    update_sitemap(parsed_posts)
    print("Build completata con successo!")

if __name__ == '__main__':
    main()
