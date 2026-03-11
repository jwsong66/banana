#!/usr/bin/env python3
"""
Wikipedia 爬虫：抓取与中国境内灵长类相关的公开信息，输出 CSV 与 TTL 供知识图谱导入。
注意：运行前请确保遵守目标网站的 robots.txt 与使用条款；本脚本为示例性的抓取工具，默认对 wikipedia.org 友好但仍会限速。

输出：
- data/primates_wikipedia.csv
- ontology/primates_wikipedia.ttl

用法：
python backend/scraper_wikipedia_primates_cn.py

可通过修改 SEED_PAGES 列表或传入 --seeds 文件来自定义要抓取的 Wikipedia 页面。
"""

import requests
from bs4 import BeautifulSoup
import csv
import time
import argparse
import re
import os
from rdflib import Graph, Namespace, Literal, RDF
from rdflib.namespace import XSD, RDFS
from urllib.parse import urljoin, urlparse

HEADERS = {
    'User-Agent': 'banana-adventure-bot/1.0 (+https://example.org)'
}

SEED_PAGES = [
    'https://en.wikipedia.org/wiki/Golden_snub-nosed_monkey',
    'https://en.wikipedia.org/wiki/Rhesus_macaque',
    'https://en.wikipedia.org/wiki/Taiwan_macaque',
    'https://en.wikipedia.org/wiki/Northern_pigtail_macaque',
    'https://en.wikipedia.org/wiki/Assam_macaque',
    'https://en.wikipedia.org/wiki/Capped_langur',
    'https://en.wikipedia.org/wiki/Gibbon',
    'https://en.wikipedia.org/wiki/Snub-nosed_monkey'  # catch-all
]

OUT_CSV = os.path.join('data', 'primates_wikipedia.csv')
OUT_TTL = os.path.join('ontology', 'primates_wikipedia.ttl')

RATE_SECONDS = 1.0  # 抓取间隔，避免对服务器造成压力


def slugify(s: str) -> str:
    s = s or ''
    s = s.strip()
    s = re.sub(r"[^0-9a-zA-Z]+", '_', s)
    return s.lower()


def fetch_page(url: str) -> str:
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.text


def parse_infobox(html: str) -> dict:
    soup = BeautifulSoup(html, 'html.parser')
    info = {}

    # 标题
    title_tag = soup.find(id='firstHeading')
    info['page_title'] = title_tag.get_text(strip=True) if title_tag else ''

    # 简要第一段作为描述
    p = soup.select_one('p')
    info['summary'] = p.get_text(strip=True) if p else ''

    # 寻找生物信息框（taxobox / infobox biota）
    infobox = soup.find('table', class_=lambda c: c and 'infobox' in c)
    sci_name = None
    cons_status = None
    if infobox:
        # 科学名通常在斜体 i 标签
        i_tag = infobox.find('i')
        if i_tag:
            sci_name = i_tag.get_text(strip=True)

        # 遍历行查找 Conservation status, Habitat, Distribution
        for row in infobox.find_all('tr'):
            th = row.find('th')
            td = row.find('td')
            if not th or not td:
                continue
            key = th.get_text(strip=True).lower()
            val = td.get_text(' ', strip=True)
            if 'conservation' in key and not cons_status:
                cons_status = val
            if 'habitat' in key:
                info['habitat'] = val
            if 'distribution' in key or 'range' in key:
                info['distribution'] = val

    info['scientific_name'] = sci_name or ''
    info['conservation_status'] = cons_status or ''

    # 进一步从正文中查找 Habitat/Distribution 段落
    def find_section_text(soup, names):
        for header in soup.find_all(['h2', 'h3']):
            header_text = header.get_text().lower()
            for name in names:
                if name in header_text:
                    # 下一个兄弟元素可能是段落
                    nxt = header.find_next_sibling()
                    texts = []
                    while nxt and nxt.name in ['p', 'ul', 'ol']:
                        texts.append(nxt.get_text(' ', strip=True))
                        nxt = nxt.find_next_sibling()
                    return ' '.join(texts).strip()
        return ''

    if 'habitat' not in info or not info.get('habitat'):
        info['habitat'] = find_section_text(soup, ['habitat', 'habitats'])
    if 'distribution' not in info or not info.get('distribution'):
        info['distribution'] = find_section_text(soup, ['distribution', 'range', 'geographic range'])

    return info


def save_csv(rows, path=OUT_CSV):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fields = ['page_title', 'scientific_name', 'summary', 'distribution', 'habitat', 'conservation_status', 'source_url']
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, '') for k in fields})
    print('Saved CSV:', path)


def save_ttl(rows, path=OUT_TTL):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    g = Graph()
    NS = Namespace('http://example.org/primates/')
    g.bind('prim', NS)

    for r in rows:
        subj = NS[slugify(r.get('scientific_name') or r.get('page_title'))]
        g.add((subj, RDF.type, NS.Species))
        if r.get('page_title'):
            g.add((subj, RDFS.label, Literal(r.get('page_title'), datatype=XSD.string)))
        if r.get('scientific_name'):
            g.add((subj, NS.scientificName, Literal(r.get('scientific_name'), datatype=XSD.string)))
        if r.get('distribution'):
            g.add((subj, NS.distribution, Literal(r.get('distribution'), datatype=XSD.string)))
        if r.get('habitat'):
            g.add((subj, NS.habitat, Literal(r.get('habitat'), datatype=XSD.string)))
        if r.get('conservation_status'):
            g.add((subj, NS.conservationStatus, Literal(r.get('conservation_status'), datatype=XSD.string)))
        if r.get('source_url'):
            g.add((subj, NS.source, Literal(r.get('source_url'), datatype=XSD.anyURI)))

    g.serialize(destination=path, format='turtle')
    print('Saved TTL:', path)


def main():
    parser = argparse.ArgumentParser(description='爬取 Wikipedia 上的灵长类页面并导出 CSV/TTL')
    parser.add_argument('--seeds', help='包含要抓取页面 URL 的文件（每行一个 URL）')
    parser.add_argument('--out-csv', default=OUT_CSV)
    parser.add_argument('--out-ttl', default=OUT_TTL)
    parser.add_argument('--delay', type=float, default=RATE_SECONDS)
    args = parser.parse_args()

    seeds = list(SEED_PAGES)
    if args.seeds:
        if os.path.exists(args.seeds):
            with open(args.seeds, 'r', encoding='utf-8') as f:
                for line in f:
                    u = line.strip()
                    if u:
                        seeds.append(u)
        else:
            print('Seeds file not found:', args.seeds)
            return

    rows = []
    for url in seeds:
        try:
            domain = urlparse(url).netloc
            # 基本 robots 检查（示例，未作深度解析）
            robots_url = urljoin(f'https://{domain}', '/robots.txt')
            try:
                rr = requests.get(robots_url, headers=HEADERS, timeout=10)
                if rr.status_code == 200 and '/wiki/' in rr.text and 'Disallow: /wiki/' in rr.text:
                    print('robots.txt 禁止抓取 /wiki/，跳过:', domain)
                    continue
            except Exception:
                pass

            html = fetch_page(url)
            info = parse_infobox(html)
            info['source_url'] = url
            rows.append(info)
            print('Fetched:', url, '->', info.get('scientific_name') or info.get('page_title'))
        except Exception as e:
            print('Error fetching', url, e)
        time.sleep(args.delay)

    save_csv(rows, path=args.out_csv)
    save_ttl(rows, path=args.out_ttl)
    print('Done. 你可以使用 `backend/map_csv_to_ontology.py` 将 CSV 转为项目的本体/TTL 结构或直接导入 Neo4j。')


if __name__ == '__main__':
    main()
