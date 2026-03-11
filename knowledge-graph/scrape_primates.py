"""
轻量级爬虫：抓取关于灵长类动物（primate）的网页并生成知识三元组（subject,predicate,object）。
默认使用维基百科为种子页面，但可通过 --seeds 指定多个 URL。

输出：triples.csv, triples.json, graph.graphml

运行示例：
python scrape_primates.py --seeds https://en.wikipedia.org/wiki/Primate --max-pages 30 --delay 1.5

注意：请遵守目标网站的 robots.txt 与使用条款。本脚本仅作学习/研究用途。
"""

import argparse
import csv
import json
import time
import random
from urllib.parse import urlparse, urljoin
import urllib.robotparser as robotparser

import requests
import re
from bs4 import BeautifulSoup
import networkx as nx
from tqdm import tqdm
from dateutil import parser as dateparser

HEADERS = {
    'User-Agent': 'banana-adventure-kg-bot/1.0 (+https://example.org)'
}


class SimpleCrawler:
    def __init__(self, seeds, max_pages=50, delay=1.0):
        self.seeds = seeds
        self.max_pages = max_pages
        self.delay = delay
        self.visited = set()
        self.to_visit = list(seeds)
        self.triples = []  # list of (s,p,o,source)
        self.graph = nx.MultiDiGraph()
        self.robots = {}

    def allowed(self, url):
        p = urlparse(url)
        base = f"{p.scheme}://{p.netloc}"
        if base not in self.robots:
            rp = robotparser.RobotFileParser()
            rp.set_url(urljoin(base, '/robots.txt'))
            try:
                rp.read()
            except Exception:
                rp = None
            self.robots[base] = rp
        rp = self.robots[base]
        if rp is None:
            return True
        return rp.can_fetch(HEADERS['User-Agent'], url)

    def fetch(self, url):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=12)
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            print(f"Fetch failed {url}: {e}")
            return None

    def extract_from_wikipedia(self, url, html):
        """针对 Wikipedia 页面做经验型抽取（infobox 与正文关键句）"""
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.find(id='firstHeading')
        subject = title.get_text(strip=True) if title else url

        # 提取信息框（infobox / taxobox）中的键值，支持多种 class
        info = {}
        infobox = None
        for cls in ['infobox biota', 'infobox', 'vertical-navbox', 'taxobox', 'infobox vcard']:
            infobox = soup.find('table', class_=lambda c: c and cls.split()[0] in c)
            if infobox:
                break
        if not infobox:
            # 更宽松匹配：任意 table 中含有 'Scientific name' 或 'Binomial name'
            for tbl in soup.find_all('table')[:6]:
                txt = tbl.get_text(' ', strip=True)
                if 'Scientific name' in txt or 'Binomial name' in txt or 'Genus' in txt:
                    infobox = tbl
                    break

        if infobox:
            for tr in infobox.find_all('tr'):
                # 支持 th/td 或 两个 td 的布局
                th = tr.find('th')
                td = tr.find('td')
                if not th and td:
                    # 有些表格使用第一个 td 作为 key, 第二个 td 为 value
                    tds = tr.find_all('td')
                    if len(tds) >= 2:
                        key = tds[0].get_text(' ', strip=True)
                        val = tds[1].get_text(' ', strip=True)
                    else:
                        continue
                elif th and td:
                    key = th.get_text(' ', strip=True)
                    # 收集链接和文本
                    val = ' '.join([x.get_text(' ', strip=True) for x in td.find_all(['a', 'span', 'div', 'li'])])
                    if not val:
                        val = td.get_text(' ', strip=True)
                else:
                    continue
                if key and val:
                    info[key] = val

        # 基于经验规则抽取常见字段
        mapping = {
            'Genus': 'genus',
            'Family': 'family',
            'Order': 'order',
            'Scientific name': 'scientific_name',
            'Binomial name': 'scientific_name',
            'Binomial': 'scientific_name',
            'Scientific classification': 'scientific_classification',
            'Genus': 'genus',
            'Family': 'family',
            'Order': 'order',
            'Class': 'class',
            'Phylum': 'phylum',
            'Kingdom': 'kingdom',
            'Conservation status': 'conservation_status',
            'Status': 'conservation_status',
            'Range': 'range',
            'Habitat': 'habitat'
        }

        for k, v in mapping.items():
            if k in info:
                self.add_triple(subject, v, info[k], url)

        # 如果关键信息缺失，尝试使用 Wikidata 作为回退数据源
        if ('scientific_name' not in [m for m in info.values()] or 'conservation_status' not in info) and True:
            # 查找页面中指向 Wikidata 的链接
            qlink = soup.find('a', href=re.compile(r'wikidata.org/wiki/Q'))
            qid = None
            if qlink:
                m = re.search(r'Q\d+', qlink['href'])
                if m:
                    qid = m.group(0)
            # 侧边栏链接 often has id 't-wikibase'
            if not qid:
                side = soup.find(id='t-wikibase')
                if side:
                    a = side.find('a', href=True)
                    if a:
                        m = re.search(r'Q\d+', a['href'])
                        if m:
                            qid = m.group(0)
            if qid:
                wd = self.fetch_wikidata(qid)
                if wd:
                    # labels
                    label = wd.get('labels', {}).get('en', {}).get('value')
                    if label:
                        self.add_triple(subject, 'wd_label', label, f'https://www.wikidata.org/wiki/{qid}')
                    # taxon rank / parent
                    claims = wd.get('claims', {})
                    # P225: taxon name
                    if 'P225' in claims:
                        name = claims['P225'][0].get('mainsnak', {}).get('datavalue', {}).get('value')
                        if name:
                            self.add_triple(subject, 'scientific_name', name, f'https://www.wikidata.org/wiki/{qid}')
                    # P105: taxon rank
                    if 'P105' in claims:
                        rank = claims['P105'][0].get('mainsnak', {}).get('datavalue', {}).get('value', {}).get('id')
                        if rank:
                            self.add_triple(subject, 'taxon_rank', rank, f'https://www.wikidata.org/wiki/{qid}')
                    # P171: parent taxon
                    if 'P171' in claims:
                        parent = claims['P171'][0].get('mainsnak', {}).get('datavalue', {}).get('value', {}).get('id')
                        if parent:
                            self.add_triple(subject, 'parent_taxon', parent, f'https://www.wikidata.org/wiki/{qid}')

        # 简要正文抽取：查找包含 habitat/diet/behavior 的段落
        paragraphs = soup.find_all('p')
        text_body = '\n'.join([p.get_text(' ', strip=True) for p in paragraphs[:6]])
        # diet
        diet_keywords = ['diet', 'feed', 'feeds', 'food', 'frugivore', 'herbivor', 'omnivore', 'insectivore', 'folivore']
        if any(k in text_body.lower() for k in diet_keywords):
            # 截取包含关键词的句子
            for sent in text_body.split('. '):
                if any(k in sent.lower() for k in diet_keywords):
                    self.add_triple(subject, 'diet_info', sent.strip(), url)
                    break
        # habitat
        habitat_keywords = ['habitat', 'habitats', 'found in', 'distributed', 'range', 'native to']
        if any(k in text_body.lower() for k in habitat_keywords):
            for sent in text_body.split('. '):
                if any(k in sent.lower() for k in habitat_keywords):
                    self.add_triple(subject, 'habitat_info', sent.strip(), url)
                    break
        # behaviour
        behaviour_keywords = ['behaviour', 'behavior', 'social', 'mating', 'foraging', 'tool']
        if any(k in text_body.lower() for k in behaviour_keywords):
            for sent in text_body.split('. '):
                if any(k in sent.lower() for k in behaviour_keywords):
                    self.add_triple(subject, 'behavior_info', sent.strip(), url)
                    break

        # 抽取页面内指向的相关条目（内部链接），作为 relatedTo 三元组
        for a in soup.select('#bodyContent a[href^="/wiki/"]')[:30]:
            href = a.get('href')
            if href and not ':' in href:  # 排除文件/帮助/分类等
                target = urljoin('https://en.wikipedia.org', href)
                label = a.get_text(' ', strip=True)
                if label:
                    self.add_triple(subject, 'relatedTo', label, target)

    def extract_from_iucn(self, url, html):
        """经验性解析 IUCN Red List 页面，抽取保护等级、分布、栖息地、威胁等"""
        soup = BeautifulSoup(html, 'html.parser')
        # 页面标题作为 subject
        title = soup.find('h1')
        subject = title.get_text(strip=True) if title else url

        # 保护等级（例如: Endangered, Vulnerable）尝试从关键节点或 meta 中读取
        try:
            status_node = soup.select_one('.status') or soup.find(text=lambda t: t and 'Red List category' in t)
            if status_node:
                status = status_node.get_text(strip=True) if hasattr(status_node, 'get_text') else str(status_node)
                self.add_triple(subject, 'conservation_status', status, url)
        except Exception:
            pass

        # 查找分布/范围/栖息地/威胁信息
        keys = {'Range': 'range', 'Habitat': 'habitat', 'Threats': 'threats', 'Population': 'population'}
        for heading in soup.select('h2, h3'):
            htxt = heading.get_text(' ', strip=True)
            for k, v in keys.items():
                if k.lower() in htxt.lower():
                    # 获取下一个 sib 段落作为内容
                    p = heading.find_next_sibling()
                    if p:
                        text = p.get_text(' ', strip=True)
                        self.add_triple(subject, v, text, url)

        # 抽取引用的保护措施或法律
        for li in soup.select('.threats li, .habitat li')[:20]:
            txt = li.get_text(' ', strip=True)
            if txt:
                self.add_triple(subject, 'detail', txt, url)

    def fetch_wikidata(self, qid):
        """Fetch a Wikidata entity JSON given a QID like 'Q4126704'"""
        api = f'https://www.wikidata.org/wiki/Special:EntityData/{qid}.json'
        try:
            r = requests.get(api, headers=HEADERS, timeout=10)
            r.raise_for_status()
            data = r.json()
            ent = data.get('entities', {}).get(qid)
            return ent
        except Exception:
            return None

    def fetch_wikidata_q_from_wikipedia_title(self, title, lang='en'):
        """Given a Wikipedia page title (URL-encoded), query MediaWiki API for the wikibase_item (QID)."""
        # title may be URL encoded like 'Macaca_mulatta'
        try:
            # decode underscores
            t = title.replace('_', ' ')
            api = f'https://{lang}.wikipedia.org/w/api.php'
            params = {
                'action': 'query',
                'prop': 'pageprops',
                'ppprop': 'wikibase_item',
                'titles': t,
                'format': 'json'
            }
            r = requests.get(api, params=params, headers=HEADERS, timeout=10)
            r.raise_for_status()
            j = r.json()
            pages = j.get('query', {}).get('pages', {})
            for pid, pdata in pages.items():
                pp = pdata.get('pageprops', {})
                if 'wikibase_item' in pp:
                    return pp['wikibase_item']
        except Exception:
            return None
        return None

    def query_gbif_species(self, name):
        """Query GBIF species/match endpoint for a scientific name."""
        try:
            api = 'https://api.gbif.org/v1/species/match'
            params = {'name': name}
            r = requests.get(api, params=params, headers=HEADERS, timeout=10)
            r.raise_for_status()
            return r.json()
        except Exception:
            return None

    def extract_from_gbif(self, url, html):
        """解析 GBIF 页面，抽取分类信息与分布概要"""
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.find('h1')
        subject = title.get_text(strip=True) if title else url

        # 分类表格或标签
        try:
            for row in soup.select('.taxon-kingdom, .taxon-family, .taxon-genus, .taxon-species'):
                key = row.get('class')[0] if row.get('class') else 'taxon'
                txt = row.get_text(' ', strip=True)
                if txt:
                    self.add_triple(subject, key, txt, url)
        except Exception:
            pass

        # 分布或 occurrence 概要
        for p in soup.select('.occurrence, .summary, .distribution')[:6]:
            txt = p.get_text(' ', strip=True)
            if txt:
                self.add_triple(subject, 'distribution', txt, url)

    def extract_from_eol(self, url, html):
        """解析 Encyclopedia of Life (EOL) 页面，抽取学名、摘要和属性"""
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.find('h1')
        subject = title.get_text(strip=True) if title else url

        # 摘要/overview
        overview = soup.select_one('.overview, .description, .trait')
        if overview:
            self.add_triple(subject, 'overview', overview.get_text(' ', strip=True), url)

        # 学名或 taxon name
        sci = soup.find(text=lambda t: t and 'Scientific name' in t)
        if sci:
            self.add_triple(subject, 'scientific_name', sci.parent.get_text(' ', strip=True) if sci.parent else str(sci), url)

        # 属性表
        for tr in soup.select('.attribute-table tr')[:20]:
            tds = tr.find_all('td')
            if len(tds) >= 2:
                k = tds[0].get_text(' ', strip=True)
                v = tds[1].get_text(' ', strip=True)
                self.add_triple(subject, k, v, url)

    def add_triple(self, s, p, o, source):
        self.triples.append((s, p, o, source))
        # 对于简单的关系，加入 graph
        try:
            # 使用对象字符串作为节点
            self.graph.add_node(s)
            self.graph.add_node(o)
            self.graph.add_edge(s, o, key=p, label=p)
        except Exception:
            pass

    def crawl(self):
        pbar = tqdm(total=self.max_pages, desc='Crawling')
        while self.to_visit and len(self.visited) < self.max_pages:
            url = self.to_visit.pop(0)
            if url in self.visited:
                continue
            if not self.allowed(url):
                print(f"Blocked by robots.txt: {url}")
                # 作为回退：如果是 Wikipedia 页面，尝试通过 MediaWiki API 获取对应的 Wikidata QID 并抓取 wikidata
                try:
                    parsed = urlparse(url)
                    if 'wikipedia.org' in parsed.netloc:
                        title = parsed.path.split('/')[-1]
                        if title:
                                wd_q = self.fetch_wikidata_q_from_wikipedia_title(title)
                                if wd_q:
                                    wd = self.fetch_wikidata(wd_q)
                                    if wd:
                                        # 将一些来自 Wikidata 的信息加入 triples
                                        label = wd.get('labels', {}).get('en', {}).get('value')
                                        if label:
                                            self.add_triple(label, 'source', f'Wikidata:{wd_q}', url)
                                        claims = wd.get('claims', {})
                                        if 'P225' in claims:
                                            name = claims['P225'][0].get('mainsnak', {}).get('datavalue', {}).get('value')
                                            if name:
                                                self.add_triple(label or title, 'scientific_name', name, f'https://www.wikidata.org/wiki/{wd_q}')
                                else:
                                    # 备用：通过 GBIF API 尝试匹配学名并加入分类信息
                                    try:
                                        decoded = title.replace('_', ' ')
                                        gb = self.query_gbif_species(decoded)
                                        if gb and gb.get('canonicalName'):
                                            cname = gb.get('canonicalName')
                                            self.add_triple(decoded, 'gbif_canonicalName', cname, 'https://api.gbif.org')
                                            for k in ('kingdom','phylum','class','order','family','genus','species'):
                                                if gb.get(k):
                                                    self.add_triple(cname, k, gb.get(k), 'https://api.gbif.org')
                                            if gb.get('usageKey'):
                                                self.add_triple(cname, 'gbif_key', str(gb.get('usageKey')), 'https://api.gbif.org')
                                    except Exception:
                                        pass
                except Exception:
                    pass
                continue
            html = self.fetch(url)
            if not html:
                continue
            # 按域名决定使用的解析器
            netloc = urlparse(url).netloc.lower()
            try:
                if 'wikipedia.org' in netloc:
                    self.extract_from_wikipedia(url, html)
                elif 'iucnredlist.org' in netloc or 'iucn.org' in netloc:
                    self.extract_from_iucn(url, html)
                elif 'gbif.org' in netloc:
                    self.extract_from_gbif(url, html)
                elif 'eol.org' in netloc or 'encyclopediaoflife.org' in netloc:
                    self.extract_from_eol(url, html)
                else:
                    # 对于其它站点，可放通用解析策略：抓取 title + 前几段
                    soup = BeautifulSoup(html, 'html.parser')
                    title = soup.title.get_text(strip=True) if soup.title else url
                    paras = [p.get_text(' ', strip=True) for p in soup.find_all('p')[:6]]
                    intro = ' '.join(paras)
                    if intro:
                        self.add_triple(title, 'intro', intro, url)
            except Exception as e:
                print(f"Extract error {url}: {e}")

            self.visited.add(url)
            pbar.update(1)

            # 从页面中发现更多链接（仅同域或维基内）
            soup = BeautifulSoup(html, 'html.parser')
            for a in soup.find_all('a', href=True):
                href = a['href']
                if href.startswith('http'):
                    parsed = urlparse(href)
                    if 'wikipedia.org' in parsed.netloc or parsed.netloc == urlparse(url).netloc:
                        if href not in self.visited and href not in self.to_visit:
                            self.to_visit.append(href)
                elif href.startswith('/wiki/'):
                    full = urljoin('https://en.wikipedia.org', href)
                    if full not in self.visited and full not in self.to_visit:
                        self.to_visit.append(full)

            # 礼貌延迟
            time.sleep(self.delay + random.random() * 0.5)
        pbar.close()

    def save_outputs(self, out_prefix='triples'):
        csv_file = f"{out_prefix}.csv"
        json_file = f"{out_prefix}.json"
        graph_file = f"{out_prefix}.graphml"

        # CSV
        with open(csv_file, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f)
            w.writerow(['subject', 'predicate', 'object', 'source'])
            for s, p, o, src in self.triples:
                w.writerow([s, p, o, src])

        # JSON
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump([{'s': s, 'p': p, 'o': o, 'source': src} for s, p, o, src in self.triples], f, ensure_ascii=False, indent=2)

        # GraphML (NetworkX)
        try:
            nx.write_graphml(self.graph, graph_file)
        except Exception as e:
            print('Graph export failed:', e)

        print('Saved:', csv_file, json_file, graph_file)


def parse_args():
    parser = argparse.ArgumentParser(description='Scrape primate pages and build a simple KG')
    parser.add_argument('--seeds', nargs='+', help='Seed URLs', required=False)
    parser.add_argument('--max-pages', type=int, default=50)
    parser.add_argument('--delay', type=float, default=1.0)
    return parser.parse_args()


def main():
    args = parse_args()
    seeds = args.seeds or [
        'https://en.wikipedia.org/wiki/Primate',
        'https://en.wikipedia.org/wiki/List_of_primates'
    ]
    crawler = SimpleCrawler(seeds=seeds, max_pages=args.max_pages, delay=args.delay)
    print('Seeds:', seeds)
    crawler.crawl()
    crawler.save_outputs('knowledge_graph_primate')


if __name__ == '__main__':
    main()
