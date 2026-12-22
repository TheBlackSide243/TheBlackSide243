"""Renders a README the way GitHub does (its own markdown API) into _preview-<name>.html next to it.

python -I preview.py <folder with the repos> <repo> [README name ...]
"""
import os
import re
import subprocess
import sys

ROOT, repo = sys.argv[1], sys.argv[2]
names = sys.argv[3:] or [n for n in sorted(os.listdir(f'{ROOT}/{repo}')) if n.lower().startswith('readme')]
CSS = ('body{background:#0d1117;color:#e6edf3;font:16px/1.5 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;margin:0;padding:24px}'
       'article{width:846px;max-width:100%;margin:0 auto}a{color:#4493f8;text-decoration:none}img{max-width:100%;vertical-align:middle;border:0;box-sizing:content-box}'
       'p,table,pre,ul,ol,blockquote{margin:0 0 16px}h1,h2,h3{margin:24px 0 16px;font-weight:600;line-height:1.25}'
       'h1{font-size:2em}h2{font-size:1.5em}h1,h2{padding-bottom:.3em;border-bottom:1px solid #3d444db3}h3{font-size:1.25em}'
       'code{background:#656c7633;padding:.2em .4em;border-radius:6px;font:85% ui-monospace,Consolas,monospace}'
       'pre{background:#151b23;padding:16px;border-radius:6px;overflow:auto}pre code{background:none;padding:0}'
       'table{border-collapse:collapse;display:block;width:max-content;max-width:100%;overflow:auto}td,th{border:1px solid #3d444d;padding:6px 13px}'
       'tr:nth-child(2n){background:#151b23}ul,ol{padding-left:2em}li+li{margin-top:.25em}'
       'blockquote{padding:0 1em;color:#9198a1;border-left:.25em solid #3d444d}hr{height:.25em;background:#3d444d;border:0;margin:24px 0}'
       'sub{font-size:75%}')
for name in names:
    path = f'{ROOT}/{repo}/{name}'
    html = subprocess.run(['gh', 'api', 'markdown', '-f', 'mode=gfm', '-F', f'text=@{path}'], capture_output=True, check=True).stdout.decode('utf-8')
    html = re.sub(r'\b(href|src)="\.\./\.\./', rf'\1="https://github.com/TheBlackSide243/{repo}/', html)
    out = f'{ROOT}/{repo}/_preview-{name}.html'
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'<!doctype html><meta charset="utf-8"><title>{repo} · {name}</title><style>{CSS}</style><article>{html}</article>\n')
    print(out, len(html))
