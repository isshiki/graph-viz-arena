#!/usr/bin/env python3
"""package-lock.json から関係グラフ用データを生成する。

使い方:
  1) 空ディレクトリで対象パッケージを解決する（ダウンロード不要）
       npm install --package-lock-only vis-network force-graph cytoscape sigma@3 d3 echarts graphology \
                    3d-force-graph react-force-graph cytoscape-fcose cytoscape-dagre cytoscape-cola \
                    cytoscape-popper graphology-library vis-timeline
  2) このスクリプトを実行
       python3 tools/build-graph-from-lock.py <package-lock.jsonのパス> <出力先ディレクトリ>

出力:
  graph-data.json      … 正本データ（純粋なJSON）
  graph-data.js        … プレビュー用（const GRAPH_DATA / BASE_URL）
  graph-data-1x.js / -10x.js / -100x.js … スケールテスト用（window.GRAPH_DATA_SCALED）
"""
import json, random, sys, os

LOCK = sys.argv[1] if len(sys.argv) > 1 else 'package-lock.json'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
BASE_URL = 'https://www.npmjs.com/package/'

# ルートパッケージ → エコシステム分類
FAMILY = {
    'vis-network': 'vis', 'vis-timeline': 'vis',
    'force-graph': 'force-graph', '3d-force-graph': 'force-graph', 'react-force-graph': 'force-graph',
    'cytoscape': 'cytoscape', 'cytoscape-fcose': 'cytoscape', 'cytoscape-dagre': 'cytoscape',
    'cytoscape-cola': 'cytoscape', 'cytoscape-popper': 'cytoscape',
    'sigma': 'sigma', 'graphology': 'sigma', 'graphology-library': 'sigma',
    'd3': 'd3', 'echarts': 'echarts',
}
COLOR = {
    'vis': '#c9a24b', 'force-graph': '#c96a5b', 'cytoscape': '#5b8fb5',
    'sigma': '#8a5bb5', 'd3': '#5bb573', 'echarts': '#b55b8f', '共有': '#8a8a8a',
}

lock = json.load(open(LOCK, encoding='utf-8'))
pkgs = {}   # name -> version
deps = {}   # name -> set(dep names)
for path, meta in lock['packages'].items():
    if path == '':
        continue
    name = path.split('node_modules/')[-1]
    if name in pkgs:
        continue  # 別バージョンの重複は先勝ち
    pkgs[name] = meta.get('version', '')
    d = set()
    for key in ('dependencies', 'peerDependencies'):
        d |= set((meta.get(key) or {}).keys())
    deps[name] = d
# 実在するパッケージへのエッジのみ
edges = []
for src, targets in deps.items():
    for t in sorted(targets):
        if t in pkgs:
            edges.append({'from': src, 'to': t})

# エコシステム判定（各ルートからBFS到達）
reach = {}
for root, fam in FAMILY.items():
    if root not in pkgs:
        continue
    seen, stack = set(), [root]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(t for t in deps.get(cur, ()) if t in pkgs)
    for n in seen:
        reach.setdefault(n, set()).add(fam)

roots = set(FAMILY.keys()) & set(pkgs.keys())
direct = set()
for r in roots:
    direct |= {t for t in deps.get(r, ()) if t in pkgs}

nodes = []
for name, ver in sorted(pkgs.items()):
    fams = reach.get(name, set())
    fam = list(fams)[0] if len(fams) == 1 else '共有'
    ntype = 'ルート' if name in roots else ('直接依存' if name in direct else '間接依存')
    nodes.append({
        'id': name, 'label': name, 'title': f'{name}@{ver}',
        'type': ntype, 'group': fam,
        'visibility': 'npm', 'status': 'v' + ver, 'audience': 'public',
        'url': name + '/',
        'color': COLOR.get(fam, '#8a8a8a'),
    })

data = {'nodes': nodes, 'edges': edges}
print(f'{len(nodes)} nodes / {len(edges)} edges')

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'graph-data.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, 'graph-data.js'), 'w', encoding='utf-8') as f:
    f.write('// tools/build-graph-from-lock.py により自動生成（npm依存関係グラフ）\n')
    f.write('const GRAPH_DATA = ')
    json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    f.write(f';\nconst BASE_URL = "{BASE_URL}";\n')

# スケールテスト用（×1はフル属性、コピーは最小属性）
random.seed(42)
for factor, suffix in ((1, '1x'), (10, '10x'), (100, '100x')):
    out_nodes, out_edges = [], []
    for k in range(factor):
        suf = '' if k == 0 else f'-c{k}'
        for n in nodes:
            m = {'id': n['id'] + suf, 'color': n['color']}
            if k == 0:
                m['label'] = n['label']
            out_nodes.append(m)
        for e in edges:
            out_edges.append({'from': e['from'] + suf, 'to': e['to'] + suf})
        if k > 0:  # コピー間を疎に接続
            for _ in range(10):
                out_edges.append({'from': random.choice(nodes)['id'] + suf,
                                  'to': random.choice(nodes)['id']})
    fname = os.path.join(OUT, f'graph-data-{suffix}.js')
    with open(fname, 'w', encoding='utf-8') as f:
        f.write('window.GRAPH_DATA_SCALED = ')
        json.dump({'nodes': out_nodes, 'edges': out_edges}, f, ensure_ascii=False, separators=(',', ':'))
        f.write(';\n')
    print(fname, len(out_nodes), 'nodes', len(out_edges), 'edges')
