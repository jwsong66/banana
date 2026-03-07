#!/usr/bin/env python3
"""
基于 MediaWiki API 的爬虫（更稳健、友好）：
- 使用 action=parse?prop=text 获取渲染后的 HTML，再用 BeautifulSoup 提取标题、首段、infobox 中的科学名、分布、栖息地与保护级别等信息。
- 支持从种子文件读取或使用内置种子。
- 输出 CSV 和 TTL。

用法：
python backend/scraper_wikipedia_api.py --seeds backend/seeds_zh.txt --lang zh --out-csv data/primates_wiki_api_zh.csv --out-ttl ontology/primates_wiki_api_zh.ttl
"""

import requests
from bs4 import BeautifulSoup
import argparse
import os
import csv
import time
from rdflib import Graph, Namespace, Literal, RDF
from rdflib.namespace import XSD, RDFS
from urllib.parse import urljoin

HEADERS = { 'User-Agent': 'banana-adventure-bot/1.0 (+https://example.org)' }

DEFAULT_SEEDS = [
    '川金丝猴',
    '滇金丝猴',
    '猕猴',
    '台湾猕猴',
    '恒河猴'
]

OUT_CSV_DEFAULT = 'data/primates_wiki_api.csv'
OUT_TTL_DEFAULT = 'ontology/primates_wiki_api.ttl'

RATE = 1.0


def fetch_parsed_html(title, lang='zh'):
    api = f'https://{lang}.wikipedia.org/w/api.php'
    params = {
        'action': 'parse',
        'page': title,
        'prop': 'text',
        'format': 'json'
    }
    s = requests.Session()
    r = s.get(api, params=params, headers=HEADERS, timeout=30)
    r.raise_for_status()
    j = r.json()
    if 'error' in j:
        raise Exception(j['error'])
    return j['parse']['text']['*']


def parse_infobox_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    info = {}
    # title
    title_tag = soup.find('h1', id='firstHeading')
    info['page_title'] = title_tag.get_text(strip=True) if title_tag else ''
    # first paragraph
    p = soup.select_one('p')
    info['summary'] = p.get_text(strip=True) if p else ''
    # infobox
    infobox = soup.find('table', class_=lambda c: c and 'infobox' in c)
    sci = ''
    cons = ''
    if infobox:
        i_tag = infobox.find('i')
        if i_tag:
            sci = i_tag.get_text(strip=True)
        for tr in infobox.find_all('tr'):
            th = tr.find('th')
            td = tr.find('td')
            if not th or not td:
                continue
            key = th.get_text(strip=True).lower()
            val = td.get_text(' ', strip=True)
            if '保护' in key or '濒危' in key or 'conservation' in key:
                cons = val
            if '分布' in key or '产地' in key or '范围' in key:
                info['distribution'] = val
            if '栖息地' in key or '生境' in key:
                info['habitat'] = val
    info['scientific_name'] = sci
    info['conservation_status'] = cons
    # fallback: try to find sections
    return info


def save_csv(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fields = ['page_title','scientific_name','summary','distribution','habitat','conservation_status','source_title','source_lang']
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k,'') for k in fields})


def save_ttl(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    g = Graph()
    NS = Namespace('http://example.org/primates/')
    g.bind('prim', NS)
    for r in rows:
        sid = (r.get('scientific_name') or r.get('page_title') or 'unknown').strip()
        subj = NS[slugify(sid)]
        g.add((subj, RDF.type, NS.Species))
        if r.get('page_title'):
            g.add((subj, RDFS.label, Literal(r.get('page_title'))))
        if r.get('scientific_name'):
            g.add((subj, NS.scientificName, Literal(r.get('scientific_name'))))
        if r.get('distribution'):
            g.add((subj, NS.distribution, Literal(r.get('distribution'))))
        if r.get('habitat'):
            g.add((subj, NS.habitat, Literal(r.get('habitat'))))
        if r.get('conservation_status'):
            g.add((subj, NS.conservationStatus, Literal(r.get('conservation_status'))))
        if r.get('source_title'):
            g.add((subj, NS.source, Literal(f"{r.get('source_lang')}:{r.get('source_title')}")))
    g.serialize(destination=path, format='turtle')


def slugify(s):
    import re
    s = s or ''
    s = s.strip()
    s = re.sub(r'[^0-9a-zA-Z\u4e00-\u9fff]+', '_', s)
    return s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seeds', help='种子文件，每行一个维基页面标题（非 URL）')
    parser.add_argument('--lang', default='zh', help='维基语言，例如 zh 或 en')
    parser.add_argument('--out-csv', default=OUT_CSV_DEFAULT)
    parser.add_argument('--out-ttl', default=OUT_TTL_DEFAULT)
    parser.add_argument('--delay', type=float, default=RATE)
    args = parser.parse_args()

    seeds = list(DEFAULT_SEEDS)
    if args.seeds and os.path.exists(args.seeds):
        with open(args.seeds, 'r', encoding='utf-8') as f:
            for line in f:
                t = line.strip()
                if not t:
                    continue
                # accept either full URL or title
                if t.startswith('http'):
                    # extract title
                    parts = t.split('/wiki/')
                    if len(parts) > 1:
                        title = parts[1]
                        title = requests.utils.unquote(title)
                        seeds.append(title)
                else:
                    seeds.append(t)

    rows = []
    for title in seeds:
        try:
            html = fetch_parsed_html(title, lang=args.lang)
            info = parse_infobox_from_html(html)
            info['source_title'] = title
            info['source_lang'] = args.lang
            rows.append(info)
            print('Fetched:', args.lang, title, '->', info.get('scientific_name') or info.get('page_title'))
        except Exception as e:
            print('Error fetching', title, e)
        time.sleep(args.delay)

    save_csv(rows, args.out_csv)
    save_ttl(rows, args.out_ttl)
    print('Saved CSV:', args.out_csv)
    print('Saved TTL:', args.out_ttl)

if __name__ == '__main__':
    main()
