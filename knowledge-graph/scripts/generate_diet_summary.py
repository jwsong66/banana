import csv
import os
from collections import defaultdict

scripts_dir = os.path.dirname(__file__)
kg_dir = os.path.dirname(scripts_dir)
repo_root = os.path.dirname(kg_dir)

in_path = os.path.join(repo_root, 'knowledge_graph_primate.csv')
out_dir = os.path.join(kg_dir, 'snippets')
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, 'diet_primary_summary.csv')

subjects = defaultdict(lambda: {'diet_primary': None, 'diet_source': None, 'scientific_name': None, 'image': None, 'gbif_key': None})

with open(in_path, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for r in reader:
        s = r['subject']
        pred = r['predicate']
        obj = r['object']
        src = r.get('source','')
        if pred == 'diet_primary':
            cur = subjects[s]
            # prefer merged source when present
            if cur['diet_primary'] is None:
                cur['diet_primary'] = obj
                cur['diet_source'] = src
            else:
                if src == 'merged' and cur['diet_source'] != 'merged':
                    cur['diet_primary'] = obj
                    cur['diet_source'] = src
        elif pred == 'scientific_name':
            subjects[s]['scientific_name'] = obj
        elif pred == 'image':
            subjects[s]['image'] = obj
        elif pred == 'gbif_key':
            subjects[s]['gbif_key'] = obj

# write summary CSV
with open(out_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['subject','scientific_name','diet_primary','diet_source','image','gbif_key'])
    for s, info in sorted(subjects.items()):
        writer.writerow([
            s,
            info.get('scientific_name') or '',
            info.get('diet_primary') or '',
            info.get('diet_source') or '',
            info.get('image') or '',
            info.get('gbif_key') or ''
        ])

print('Wrote:', out_path)
