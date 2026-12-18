#!/usr/bin/env python3
"""Search and AI-search setup for unless.studio.

Run before every publish:  python3 build.py
It refreshes the head tags and structured data in index.html, then writes one real
page per project (revfest/index.html and so on), plus sitemap.xml, robots.txt and llms.txt.
"""
import json, re, html, datetime, os

SITE = 'https://unless.studio/'
NAME = 'UNLESS Studio'
EMAIL = 'hello@unless.studio'
SAME_AS = ['https://www.instagram.com/unless.studio/', 'https://www.youtube.com/@UNLESSSTUDIO', 'https://www.behance.net/unless-studio']

HOME = {
    'title': 'UNLESS Studio | Film and design studio for music, fashion and culture',
    'desc': 'Nomadic film and design studio making campaign films, artist portraits, brand identities and artwork for musicians, fashion and culture. Founded by twins Nini and Tako.',
    'image': 'assets/meta/share.jpg',
}
# One entry per view the site can open on; the key is the address (unless.studio/<key>/)
ROUTES = {
    'about': {'title': 'About | UNLESS Studio', 'image': 'assets/about/polaroid.jpg',
              'desc': 'UNLESS is a nomadic film and design studio founded by twins Tako and Nini, bringing film, design, architecture and fine arts to every project.'},
    'series': {'title': 'An Hour Is a Room | Artist portrait series by UNLESS Studio', 'image': 'assets/eps/limperatrice.jpg',
               'desc': "One unscripted hour with an artist, filmed by a crew of two. Portraits of Moby, L'Impératrice, Nouvelle Vague, Hooverphonic and more, across Tbilisi, Bangkok, Istanbul and Berlin."},
    'revfest': {'title': 'RevFest 2026 | Festival identity by UNLESS Studio', 'image': 'assets/revfest/cover-poster.jpg',
                'desc': "The festival identity, logo, illustrations and motion UNLESS created for RevFest 2026, Go Nimbly's revenue festival at Elsewhere in Brooklyn."},
    'radio-paradis': {'title': 'Radio Paradis | Visual identity by UNLESS Studio', 'image': 'assets/radio-paradis/cover-poster.jpg',
                      'desc': 'A visual identity exploration for Radio Paradis, a community web radio in the 10th arrondissement of Paris.'},
    'seoul-metroline': {'title': 'Seoul Metroline | Poster series by UNLESS Studio', 'image': 'assets/seoul/cover-poster.jpg',
                        'desc': "A poster series that reinterprets Seoul's metro map as an abstract design system of lines, nodes and intersections."},
    'georgian-culture-days': {'title': 'Sufra Festival: Georgian Culture Days | Festival identity by UNLESS Studio', 'image': 'assets/gcd/cover-poster.jpg',
                              'desc': 'The visual identity for Sufra Festival: Georgian Culture Days at Kultuurikatel, Tallinn, celebrating Georgian culture in a bold, contemporary graphic language.'},
    'sou-studios': {'title': 'Sou Studios | Brand identity by UNLESS Studio', 'image': 'assets/sou/hero-poster.jpg',
                    'desc': 'A hand-drawn identity for Sou Studios, a documentary production studio in Los Angeles, built around a circle of people holding hands.'},
}
SERVICES = [
    ('Campaign and fashion films', 'Direction, cinematography, editing and color grading for brands, venues, labels and artists.'),
    ('Artist portraits and documentary films', 'Unscripted, observational portraits of musicians, including the series An Hour Is a Room.'),
    ('Brand identity design', 'Logos, identity systems and visual worlds for festivals, studios, radio stations and brands.'),
    ('Posters, artwork and motion', 'Posters, illustration, artwork and motion graphics for music, events and culture.'),
    ('Creative direction', 'Concepts and campaigns that bring film and design together under one idea.'),
]
ARTISTS = ['Moby', "L'Impératrice", 'Nouvelle Vague', 'Hooverphonic', 'Phum Viphurit', 'Mélanie Pain', 'Marlon Magnée']
WORK = [('RevFest 2026', 'revfest'), ('Radio Paradis', 'radio-paradis'), ('Seoul Metroline', 'seoul-metroline'),
        ('Sufra Festival: Georgian Culture Days', 'georgian-culture-days'), ('Sou Studios', 'sou-studios')]


def esc(t): return html.escape(t, quote=True)


def structured():
    org = {
        '@type': 'Organization', '@id': SITE + '#studio', 'name': NAME, 'alternateName': 'UNLESS', 'url': SITE,
        'logo': SITE + 'assets/meta/icon-192.png', 'image': SITE + HOME['image'], 'email': EMAIL, 'sameAs': SAME_AS,
        'description': HOME['desc'], 'foundingDate': '2025-08', 'areaServed': 'Worldwide',
        'founder': [{'@type': 'Person', 'name': 'Nini Pharsenadze', 'jobTitle': 'Co-founder and Creative Director'},
                    {'@type': 'Person', 'name': 'Tako Pharsenadze', 'jobTitle': 'Co-founder and Creative Director'}],
        'knowsAbout': ['Film production', 'Fashion films', 'Campaign films', 'Documentary portraits', 'Brand identity',
                       'Festival branding', 'Poster design', 'Illustration', 'Motion design', 'Creative direction'],
        'contactPoint': {'@type': 'ContactPoint', 'email': EMAIL, 'contactType': 'new projects'},
        'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Services', 'itemListElement': [
            {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': n, 'description': d}} for n, d in SERVICES]},
    }
    site = {'@type': 'WebSite', '@id': SITE + '#site', 'url': SITE, 'name': NAME, 'publisher': {'@id': SITE + '#studio'}, 'inLanguage': 'en'}
    series = {'@type': 'CreativeWorkSeries', '@id': SITE + 'series/#series', 'name': 'An Hour Is a Room', 'url': SITE + 'series/',
              'creator': {'@id': SITE + '#studio'}, 'description': ROUTES['series']['desc'],
              'about': [{'@type': 'MusicGroup' if a in ('Nouvelle Vague', 'Hooverphonic', "L'Impératrice") else 'Person', 'name': a} for a in ARTISTS]}
    work = [{'@type': 'CreativeWork', 'name': n, 'url': SITE + k + '/', 'creator': {'@id': SITE + '#studio'},
             'description': ROUTES[k]['desc'], 'image': SITE + ROUTES[k]['image']} for n, k in WORK]
    return {'@context': 'https://schema.org', '@graph': [org, site, series] + work}


def head(title, desc, url, image):
    return ('<!--seo:start-->'
            f'<title>{esc(title)}</title>'
            f'<meta name="description" content="{esc(desc)}">'
            f'<link rel="canonical" href="{url}">'
            '<meta name="robots" content="index,follow,max-image-preview:large">'
            '<meta name="theme-color" content="#fbfaf8">'
            '<link rel="icon" type="image/svg+xml" href="/assets/meta/favicon.svg">'
            '<link rel="icon" type="image/png" sizes="48x48" href="/assets/meta/icon-48.png" media="(prefers-color-scheme: light)">'
            '<link rel="icon" type="image/png" sizes="48x48" href="/assets/meta/icon-48-dark.png" media="(prefers-color-scheme: dark)">'
            '<link rel="icon" type="image/png" sizes="192x192" href="/assets/meta/icon-192.png">'
            '<link rel="apple-touch-icon" href="/assets/meta/apple-touch-icon.png">'
            '<link rel="preload" href="/assets/fonts/mazius-regular.woff2" as="font" type="font/woff2" crossorigin>'
            '<link rel="preconnect" href="https://use.typekit.net" crossorigin>'
            '<link rel="stylesheet" href="https://use.typekit.net/fad0zhz.css">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}">'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}{image}">'
            '<meta name="twitter:card" content="summary_large_image">'
            f'<meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">'
            f'<meta name="twitter:image" content="{SITE}{image}">'
            f'<script type="application/ld+json">{json.dumps(structured(), ensure_ascii=False)}</script>'
            '<!--seo:end-->')


def put_head(doc, block):
    if '<!--seo:start-->' in doc:
        return re.sub(r'<!--seo:start-->.*?<!--seo:end-->', lambda m: block, doc, count=1, flags=re.S)
    doc = re.sub(r'<title>.*?</title>', '', doc, count=1, flags=re.S)
    return doc.replace('<meta charset=utf8>', '<meta charset=utf8>' + block, 1)


def main():
    doc = open('index.html', encoding='utf-8').read()
    doc = doc.replace('<!doctype html><html><head>', '<!doctype html><html lang="en"><head>', 1)
    doc = put_head(doc, head(HOME['title'], HOME['desc'], SITE, HOME['image']))
    # the page's own script keeps the tab title and description in step as people move around
    meta = {'': [HOME['title'], HOME['desc']]}
    meta.update({k: [v['title'], v['desc']] for k, v in ROUTES.items()})
    blob = '<script id="ulMeta" type="application/json">' + json.dumps(meta, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    doc = re.sub(r'<script id="ulMeta" type="application/json">.*?</script>', lambda m: blob, doc, count=1, flags=re.S) if 'id="ulMeta"' in doc else doc.replace('</head>', blob + '</head>', 1)
    open('index.html', 'w', encoding='utf-8').write(doc)

    # one real page per view: same site, opens straight on that view, with its own title, description and address
    for k, v in ROUTES.items():
        url = SITE + k + '/'
        page = put_head(doc, head(v['title'], v['desc'], url, v['image']))
        boot = ('<base href="/"><script>if(!location.hash)history.replaceState(null,"",location.origin+location.pathname+"#' + k + '");</script>')
        page = page.replace('<meta charset=utf8>', '<meta charset=utf8>' + boot, 1)
        os.makedirs(k, exist_ok=True)
        open(os.path.join(k, 'index.html'), 'w', encoding='utf-8').write(page)

    today = datetime.date.today().isoformat()
    urls = [SITE] + [SITE + k + '/' for k in ROUTES]
    open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                   + ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    open('robots.txt', 'w').write('User-agent: *\nAllow: /\n\nSitemap: ' + SITE + 'sitemap.xml\n')
    llms = [f'# {NAME}', '', '> ' + HOME['desc'], '',
            'UNLESS is a global, nomadic film and design studio founded in 2025 by twin sisters Nini and Tako Pharsenadze. '
            'The studio has no fixed base and travels to wherever the work is: it has filmed in Tbilisi, Bangkok, Istanbul, Berlin and Saigon, and designed for projects in New York, Paris, Tallinn and Los Angeles. '
            'The same two people take every project from first idea to final file.', '',
            '## Services', ''] + [f'- {n}: {d}' for n, d in SERVICES] + [
            '', '## Who we work with', '', 'Musicians, record labels, fashion labels, festivals, venues, cultural organizations and brands.', '',
            '## An Hour Is a Room', '', ROUTES['series']['desc'] + ' Artists so far include ' + ', '.join(ARTISTS) + '.', f'- [An Hour Is a Room]({SITE}series/)', '',
            '## Selected work', ''] + [f'- [{n}]({SITE}{k}/): {ROUTES[k]["desc"]}' for n, k in WORK] + [
            '', '## Contact', '', f'- Email: {EMAIL}', f'- Website: {SITE}', f'- About: {SITE}about/'] + [f'- {u}' for u in SAME_AS] + ['']
    open('llms.txt', 'w', encoding='utf-8').write('\n'.join(llms))
    print('ok:', len(ROUTES), 'pages, sitemap, robots, llms.txt')


if __name__ == '__main__':
    main()
