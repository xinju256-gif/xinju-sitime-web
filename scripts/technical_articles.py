"""Render the published SiTime technical article and its bilingual index."""
import json
import re
from html import escape, unescape
from pathlib import Path
from urllib.parse import urlencode


SLUG = 'sitime-oscillator-buying-guide-simacity-samples-lead-time'
ARTICLE_FOLDER = Path(__file__).resolve().parents[1] / 'data/technical-articles' / SLUG


def build_technical_articles(site, lang):
    english = lang == 'en'
    prefix, other_prefix = ('/en', '') if english else ('', '/en')

    def label(zh, en):
        return en if english else zh

    directory = prefix + '/articles/'
    alternate_directory = other_prefix + '/articles/'
    article = directory + SLUG + '/'
    category = label('技术文章', 'Technical articles')
    subtitle = label('浏览 SiTime 采购、应用和选型指南。', 'Browse SiTime buying, application and selection guides.')
    guide = label('采购指南', 'Buying guide')
    info = json.loads((ARTICLE_FOLDER / 'metadata.json').read_text(encoding='utf-8'))[lang]
    title, summary = info['title'], info['summary']
    crumbs = [(label('首页', 'Home'), '/'), (category, directory)]
    card = f'''<article class="article-guide-card"><p class="detail-kicker">{guide}</p>
    <h2>{site.link(article, title)}</h2><p>{escape(summary)}</p>
    {site.link(article, label('阅读全文', 'Read the guide'), 'detail-card-link')}</article>'''
    site.write(directory, category, subtitle,
               f'<section class="article-guide"><h1>{category}</h1><p>{subtitle}</p>{card}</section>',
               lang, alternate_directory, crumbs, {'@type': 'CollectionPage', 'name': category},
               stylesheet='/article-guide.css')

    source = (ARTICLE_FOLDER / (lang + '.html')).read_text(encoding='utf-8')
    contents = ''.join('<li>' + site.link('#' + anchor, unescape(heading)) + '</li>'
                       for anchor, heading in re.findall(r'<h2 id="([a-z-]+)">([^<]+)</h2>', source))
    authorization = '/?' + urlencode({'type': 'technical',
                                       'application': label('SiTime 授权资料核验', 'SiTime authorization documents')}) + '#contact'
    resources = [
        (prefix + '/products/sit1602/', label('SiT1602 型号详情', 'SiT1602 product details')),
        (prefix + '/products/sit9121/', label('SiT9121 型号详情', 'SiT9121 product details')),
        (prefix + '/downloads/', label('SiTime 原厂规格书', 'SiTime manufacturer datasheets')),
        (authorization, label('索取 SiTime 授权资料', 'Request SiTime authorization documents')),
    ]
    links = ''.join('<li>' + site.link(url, text) + '</li>' for url, text in resources)
    query = urlencode({'type': 'inquiry', 'article': title})
    contact = site.link('/?' + query + '#contact', label('咨询样品、报价与交期', 'Ask about samples, pricing and lead times'), 'button')
    body = f'''<article class="article-guide">
    <header class="article-guide-heading">
      <p class="detail-kicker">{guide}</p><h1>{escape(title)}</h1><p class="detail-lead">{escape(summary)}</p>
    </header>
    <div class="article-guide-layout">
      <aside class="article-guide-side" aria-label="{label('文章导航与资料', 'Article navigation and resources')}">
        <nav aria-label="{label('本文目录', 'On this page')}"><h2>{label('本文目录', 'On this page')}</h2><ol>{contents}</ol></nav>
        <section><h2>{label('相关型号与资料', 'Related products and resources')}</h2><ul>{links}</ul></section>
      </aside>
      <div class="article-guide-sections">{source}
        <section class="article-guide-card"><h2>{label('联系芯聚电子', 'Contact SIMACITY')}</h2>{contact}</section>
      </div>
    </div></article>'''
    site.write(article, title, summary, body, lang, alternate_directory + SLUG + '/', crumbs + [(title, article)],
               {'@type': 'TechArticle', 'headline': title, 'description': summary,
                'inLanguage': 'en' if english else 'zh-CN', 'datePublished': '2026-12-11',
                'mainEntityOfPage': site.origin + article,
                'publisher': {'@id': site.origin + '/#organization'}},
               stylesheet='/article-guide.css')
    return {'title': title, 'directory': directory, 'article': article}
