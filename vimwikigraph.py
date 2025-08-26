import os
import re
import tempfile
import subprocess
from collections import defaultdict

fmt = """
digraph md_links {
fontname="Helvetica,Arial,sans-serif";
node[fontname="Helvetica,Arial,sans-serif" color = "#00ff22" fontcolor="#f8f8f8"];
edge[fontname="Helvetica,Arial,sans-serif" color = "cyan" fontcolor="#f8f8f8"];
layout=twopi;
graph[ranksep=3,overlap=voronoi bgcolor="#1e1e2e"];
"""

def collect_md_graph(directory):
    link_pattern = re.compile(r'\[[^[]+\]\((.*)\)')
    graph = defaultdict(set)

    # Получаем список всех MD-файлов
    md_files = []
    for root, _, files in os.walk(directory):
        for fname in files:
            if fname.endswith('.md'):
                md_files.append(os.path.join(root, fname))

    # Индекс для быстрого поиска файлов по имени
    file_index = {os.path.relpath(f, directory): f for f in md_files}

    for fpath in md_files:
        rel_fpath = os.path.relpath(fpath, directory)
        with open(fpath, encoding='utf-8') as f:
            content = f.read()
            # Находим все ссылки на md-файлы
            links = link_pattern.findall(content)
            for link in links:
                # Приводим ссылку к относительному виду
                norm_link = os.path.normpath(link) + '.md'
                # Проверяем, что файл существует
                if norm_link in file_index:
                    graph[rel_fpath].add(norm_link)

    return graph

def export_graph_to_svg(graph, svg_path):
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf8",suffix=".dot",delete=False) as f:
        f.write(fmt)
        for src, targets in graph.items():
            src_node = f'"{src}"'
            for tgt in targets:
                tgt_node = f'"{tgt}"'
                f.write(f"    {src_node} -> {tgt_node};\n")
        f.write("}\n")
        tfname = f.name
    if tfname:
        subprocess.run(["dot","-Tsvg","-o"+svg_path,tfname])


md_graph = collect_md_graph('/home/dpl/Documents/ygghosts')
export_graph_to_svg(md_graph, 'md_links_graph.svg')

