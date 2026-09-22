"""Small static adapter for the existing frozen Stacks reader inputs.

No authoring source is modified. Pandoc handles prose; exact source and formula
identities, labels and fallback constructs are recorded independently.
"""
from pathlib import Path
import argparse, collections, hashlib, html, json, re, shutil, subprocess, time
ROOT = Path(__file__).resolve().parent
AUTH = ROOT / 'authority'
PANDOC = shutil.which('pandoc') or str(Path.home() / 'AppData/Local/Pandoc/pandoc.exe')
I18N = json.loads((ROOT / 'locales.json').read_bytes())
LIBRARY_URL = 'https://kokunoyumeto.github.io/program-matematika-indonesia/library/'
LIBRARY_LABELS = {'zh': '数学资料库（英文界面）', 'ja': '数学ライブラリ（英語）', 'ko': '수학 자료실(영어)', 'fr': 'Bibliothèque mathématique (interface anglaise)', 'en': 'Mathematics Library'}
UPSTREAM = 'a04446e57ec1fbc252a871afcec7752fb2807b14'
VERBATIM = re.compile('\\\\begin\\{verbatim\\*?\\}.*?\\\\end\\{verbatim\\*?\\}|\\\\verb\\*?([^A-Za-z\\s]).*?\\1', re.S)

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def jwrite(p, x):
    p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])

def blobs(repo, commit, paths):
    p = subprocess.run(['git', '-C', str(repo), 'cat-file', '--batch'], input=''.join((f'{commit}:{x}\n' for x in paths)).encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    out = {}
    pos = 0
    for path in paths:
        end = p.stdout.index(b'\n', pos)
        head = p.stdout[pos:end].split()
        assert len(head) == 3 and head[1] == b'blob', (path, head)
        n = int(head[2])
        pos = end + 1
        out[path] = p.stdout[pos:pos + n]
        pos += n + 1
    assert pos == len(p.stdout)
    return out

def comments(text):
    saved = []

    def keep(m):
        saved.append(m[0])
        return f'KEPTVERBATIMBLOCK{len(saved) - 1}END'
    text = VERBATIM.sub(keep, text)
    text = re.sub('\\\\begin\\{(?:comment|reference|history|slogan)\\}.*?\\\\end\\{(?:comment|reference|history|slogan)\\}', '', text, flags=re.S)
    text = re.sub('(?<!\\\\)%[^\\n]*', '', text)
    return re.sub('KEPTVERBATIMBLOCK(\\d+)END', lambda m: saved[int(m[1])], text)

def key(stem, label):
    return label if label.startswith(stem + '-') else stem + '-' + label

def body_text(text):
    saved = []

    def keep(m):
        saved.append(m[0])
        return f'KEPTVERBATIMBLOCK{len(saved) - 1}END'
    text = VERBATIM.sub(keep, text)
    if '\\begin{document}' in text:
        text = text.split('\\begin{document}', 1)[1].split('\\end{document}', 1)[0]
    text = re.sub('KEPTVERBATIMBLOCK(\\d+)END', lambda m: saved[int(m[1])], text)
    return comments(text)

def labels_of(raw, stem):
    text = VERBATIM.sub('', body_text(raw.decode('utf-8-sig')))
    return [key(stem, x) for x in re.findall('\\\\label\\{([^{}]+)\\}', text)]

def editions():
    data = json.loads((ROOT / 'inputs/editions.json').read_bytes())
    for lang, e in data.items():
        for r in e['chapters']:
            raw = (ROOT / 'inputs' / lang / (r['stem'] + '.tex')).read_bytes()
            assert sha(raw) == r['reader_source_sha256']
            r['raw'] = raw
    return data

def prepare(text, stem, lang, anchors, stats):
    text = body_text(text)
    saved = []

    def keep(m):
        saved.append(m[0])
        return f'KEPTVERBATIMBLOCK{len(saved) - 1}END'
    text = VERBATIM.sub(keep, text)
    text = re.sub('\\\\(?:title|chapter|author|date|address|email)\\{[^\\n]*\\}', '', text)
    text = re.sub('\\\\(?:input|include)\\{(preamble|chapters|bibliography)\\}', '', text)
    text = re.sub('\\\\(?:maketitle|tableofcontents|phantomsection|noindent|medskip|smallskip|bigskip|clearpage|newpage|appendix)\\b', '', text)
    text = re.sub('\\\\setcounter\\{[^{}]*\\}\\{[^{}]*\\}', '', text)
    text = re.sub('\\\\label\\{([^{}]+)\\}', lambda m: '\\hypertarget{' + key(stem, m[1]) + '}{}', text)
    text = re.sub('\\\\begin\\{(' + '|'.join(I18N[lang]['env']) + ')\\}', lambda m: '\\begin{quote}\\textbf{' + I18N[lang]['env'][m[1]] + '}\\par ', text)
    text = re.sub('\\\\end\\{(' + '|'.join(I18N[lang]['env']) + ')\\}', '\\\\end{quote}', text)
    text = re.sub('\\\\cite(?:\\[([^\\]]*)\\])?\\{([^{}]+)\\}', lambda m: '; '.join(('\\href{bibliography.html#' + c.strip() + '}{[' + c.strip() + (', ' + m[1] if m[1] else '') + ']}' for c in m[2].split(','))), text)

    def reference(m):
        label = m[1]
        canonical = label if label in anchors else key(stem, label)
        if canonical in anchors:
            target = anchors[canonical]
            display = target['tag'] or canonical
            return '\\href{' + target['stem'] + '.html#' + canonical + '}{' + display + '}'
        stats['unresolved_references'].append(label)
        return '\\texttt{' + label + '}'
    text = re.sub('\\\\(?:eqref|ref)\\{([^{}]+)\\}', reference, text)
    text = re.sub('\\\\(?:index|addcontentsline|markboth)\\{[^{}]*\\}(?:\\{[^{}]*\\}){0,2}', '', text)
    return re.sub('KEPTVERBATIMBLOCK(\\d+)END', lambda m: saved[int(m[1])], text)

def transform_ast(node, stats):
    if isinstance(node, list):
        return [transform_ast(x, stats) for x in node]
    if not isinstance(node, dict):
        return node
    kind = node.get('t')
    c = node.get('c')
    if kind in ['RawInline', 'RawBlock'] and c[0] in ['tex', 'latex']:
        raw = c[1]
        numeral = re.fullmatch('\\s*\\\\romannumeral\\s*([1-9][0-9]*)\\s*', raw)
        if numeral:
            n = int(numeral[1])
            value = ''
            for amount, roman in [(1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]:
                value += roman * (n // amount)
                n %= amount
            return {'t': 'Str', 'c': value} if kind == 'RawInline' else {'t': 'Para', 'c': [{'t': 'Str', 'c': value}]}
        prose = re.fullmatch('\\s*\\\\text\\{([^{}]*)\\}\\s*', raw)
        if prose:
            return {'t': 'Str', 'c': prose[1]} if kind == 'RawInline' else {'t': 'Para', 'c': [{'t': 'Str', 'c': prose[1]}]}
        if re.fullmatch('\\s*\\\\(?:small|large|normalsize|footnotesize|hfil|leavevmode|break|begingroup|endgroup|centering)\\s*|\\s*\\\\emergencystretch\\s*=\\s*[-\\d.]+(?:em|pt|cm)\\s*|\\s*\\\\enlargethispage\\{[-\\d.]+(?:em|pt|cm)\\}\\s*|\\s*\\\\sectionmark\\{[^{}]*\\}\\s*', raw):
            return {'t': 'RawInline' if kind == 'RawInline' else 'RawBlock', 'c': ['html', '']}
        if re.fullmatch('\\s*\\\\(?:par|hfill|vfill|newline|linebreak|label|bibliographystyle|bibliography).*', raw, re.S):
            return {'t': 'RawInline' if kind == 'RawInline' else 'RawBlock', 'c': ['html', '']}
        stats['fallbacks'].append(raw)
        return {'t': 'RawInline' if kind == 'RawInline' else 'RawBlock', 'c': ['html', '<code class="source-fallback">' + html.escape(raw) + '</code>' if kind == 'RawInline' else '<pre class="source-fallback">' + html.escape(raw) + '</pre>']}
    if kind == 'Math':
        raw = c[1]
        stats['math'] += 1
        ids = re.findall('\\\\hypertarget\\{([^{}]+)\\}\\{\\}', raw)
        raw = re.sub('\\\\hypertarget\\{([^{}]+)\\}\\{\\}', '', raw)
        mathnode = {'t': 'Math', 'c': [c[0], raw]}
        if ids:
            return {'t': 'Span', 'c': [['', [], []], [{'t': 'RawInline', 'c': ['html', ''.join(('<span id="' + html.escape(x) + '"></span>' for x in ids))]}, mathnode]]}
        return mathnode
    return {k: transform_ast(v, stats) for k, v in node.items()}

def render(text, stem, lang, anchors):
    stats = {'math': 0, 'fallbacks': [], 'unresolved_references': []}
    ready = prepare(text, stem, lang, anchors, stats)
    p = subprocess.run([PANDOC, '-f', 'latex+raw_tex', '-t', 'json'], input=ready.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT, timeout=120)
    if p.returncode:
        raise RuntimeError((lang, stem, p.stderr.decode()[:2000]))
    ast = transform_ast(json.loads(p.stdout), stats)
    q = subprocess.run([PANDOC, '-f', 'json', '-t', 'html5', '--mathjax', '--wrap=none', '--shift-heading-level-by=1'], input=json.dumps(ast, ensure_ascii=False).encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120, check=True)
    return (q.stdout.decode(), stats, p.stderr.decode())

def macros():
    text = (AUTH / 'preamble.tex').read_text()
    found = {}
    for line in text.splitlines():
        m = re.fullmatch('\\\\def\\\\([A-Za-z]+)\\{(.*)\\}', line.strip())
        if m:
            found[m[1]] = m[2]
    return found

def library_link(lang):
    return '<a class="library-return" href="' + LIBRARY_URL + '">' + LIBRARY_LABELS[lang] + '</a>'

def library_landing():
    labels = ' / '.join(('<span lang="' + I18N[lang]['lang'] + '">' + LIBRARY_LABELS[lang] + '</span>' for lang in ['en', 'zh', 'ja', 'ko', 'fr']))
    return '<nav class="tools"><a class="library-return" href="' + LIBRARY_URL + '">' + labels + '</a></nav>'

def header(lang, stem, all_editions, prefix='../'):
    ui = I18N[lang]
    links = []
    for code, e in all_editions.items():
        exists = any((c['stem'] == stem for c in e['chapters'])) if stem else False
        route = f'{prefix}{code}/{stem}.html' if exists else f'{prefix}{code}/index.html'
        links.append(f'''<a data-language="{code}" data-chapter="{(stem if exists else '')}" class="{('current' if code == lang else '')}" href="{route}" lang="{I18N[code]['lang']}">{I18N[code]['name']}</a>''')
    return '<header><a class="brand" href="' + prefix + 'index.html">Stacks / ∞</a><nav class="languages">' + ''.join(links) + library_link(lang) + '</nav></header>'

def page(lang, title, body, sidebar, stem, all_editions, math=True):
    ui = I18N[lang]
    config = {'loader': {'load': ['ui/lazy', '[custom]/xypic.js'], 'paths': {'custom': 'https://cdn.jsdelivr.net/gh/sonoisa/XyJax-v3@3.0.1/build/'}}, 'tex': {'packages': {'[+]': ['xypic']}, 'macros': macros(), 'maxBuffer': 100000}, 'options': {'enableMenu': True}, 'svg': {'fontCache': 'global'}}
    script = '<script>window.MathJax=' + json.dumps(config) + ';</script><script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg-full.js"></script>' if math else ''
    peers = {code: labels_of(r['raw'], stem) for code, e in all_editions.items() for r in e['chapters'] if r['stem'] == stem}
    script += '<script type="application/json" id="language-anchors">' + json.dumps(peers).replace('<', '\\u003c') + '</script>'
    return '<!doctype html><html lang="' + ui['lang'] + '"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + html.escape(title) + ' · Stacks</title><link rel="stylesheet" href="../assets/reader.css"><script defer src="../assets/reader.js"></script>' + script + '</head><body data-chapter="' + stem + '"><a class="skip" href="#reading">' + ui['read'] + '</a>' + header(lang, stem, all_editions) + '<div class="layout"><aside>' + sidebar + '</aside><main id="reading">' + body + '<footer>' + ui['credit'] + '<br>' + ui['projection'] + '</footer></main></div></body></html>'

def sidebar(e, ui, stem):
    return '<a href="index.html"><strong>' + ui['contents'] + '</strong></a><input id="chapter-search" type="search" aria-label="' + ui['search'] + '" placeholder="' + ui['search'] + '">' + ''.join(('<a data-chapter href="' + r['stem'] + '.html"' + (' aria-current="page"' if r['stem'] == stem else '') + '><span class="chapter-number">' + str(r['chapter']).zfill(3) + '</span>' + html.escape(r['title']) + '</a>' for r in e['chapters']))

def bibliography():
    result = {}
    for filename in ['my.bib', 'english.bib']:
        p = subprocess.run([PANDOC, '-f', 'bibtex', '-t', 'csljson'], input=(AUTH / filename).read_bytes(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        for r in json.loads(p.stdout):
            result[r['id']] = r
    return result

def bibliography_html(records):
    parts = []
    for ident, r in sorted(records.items(), key=lambda kv: kv[0].lower()):
        authors = '; '.join(((a.get('given', '') + ' ' + a.get('family', a.get('literal', ''))).strip() for a in r.get('author', [])))
        title = re.sub('<[^>]+>', '', r.get('title', ''))
        date = (r.get('issued', {}).get('date-parts') or [[]])[0]
        desc = ' · '.join((x for x in [authors, title, r.get('container-title', ''), str(date[0]) if date else '', r.get('volume', ''), r.get('page', '')] if x))
        url = r.get('URL') or ('https://doi.org/' + r['DOI'] if r.get('DOI') else '')
        parts.append('<p class="bib" id="' + html.escape(ident) + '"><strong>[' + html.escape(ident) + ']</strong> ' + html.escape(desc) + (' <a href="' + html.escape(url, quote=True) + '">↗</a>' if url else '') + '</p>')
    return ''.join(parts)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--sample', action='store_true')
    ap.add_argument('--navigation-only', action='store_true')
    ap.add_argument('--repair-fallbacks', action='store_true')
    args = ap.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / 'assets').mkdir(exist_ok=True)
    for n in ['reader.css', 'reader.js']:
        shutil.copyfile(ROOT / n, out / 'assets' / n)
    ed = editions()
    bib = bibliography()
    tags = {label: tag for tag, label in (line.split(',', 1) for line in (AUTH / 'tags/tags').read_text().splitlines() if line and (not line.startswith('#')))}
    inventory = {}
    validations = []
    prior = {}
    if args.repair_fallbacks:
        prior = {(r['locale'], r['stem']): r for r in json.loads((ROOT / 'BUILD_VALIDATION.json').read_bytes())['chapters']}
    for lang, e in ed.items():
        ui = I18N[lang]
        folder = out / lang
        folder.mkdir(exist_ok=True)
        anchors = {}
        for r in e['chapters']:
            for canonical in labels_of(r['raw'], r['stem']):
                assert canonical not in anchors, (lang, canonical)
                anchors[canonical] = {'stem': r['stem'], 'tag': tags.get(canonical)}
        rows = e['chapters']
        for i, r in enumerate(rows):
            if args.navigation_only:
                chapter_path = folder / (r['stem'] + '.html')
                existing = chapter_path.read_bytes().decode('utf-8')
                updated, count = re.subn('<footer>.*?</footer>', lambda m: '<footer>' + ui['credit'] + '<br>' + ui['projection'] + '</footer>', existing, flags=re.S)
                assert count == 1, (lang, r['stem'], 'footer-count', count)
                if 'class="library-return"' not in updated:
                    updated, count = re.subn('</nav></header>', lambda m: library_link(lang) + m[0], updated)
                    assert count == 1, (lang, r['stem'], 'header-count', count)
                if updated != existing:
                    chapter_path.write_bytes(updated.encode('utf-8'))
                continue
            if args.repair_fallbacks and prior[lang, r['stem']]['fallback_count'] == 0:
                assert (folder / (r['stem'] + '.html')).is_file()
                validations.append(prior[lang, r['stem']])
                continue
            if args.sample and r['stem'] not in ['introduction', 'brauer', 'categories']:
                continue
            started = time.monotonic()
            raw = r['raw']
            text = raw.decode('utf-8-sig')
            rendered, stats, warnings = render(text, r['stem'], lang, anchors)
            for ident, item in anchors.items():
                if item['stem'] == r['stem'] and item['tag']:
                    token = 'id="' + ident + '"'
                    rendered = rendered.replace('<span ' + token + '></span>', '<a class="tag" ' + token + ' href="#' + ident + '">[' + item['tag'] + ']</a>')
            expected = {k for k, v in anchors.items() if v['stem'] == r['stem']}
            present = set(re.findall('\\bid="([^"]+)"', rendered))
            missing = expected - present
            if missing:
                raise RuntimeError(('missing anchors', lang, r['stem'], sorted(missing)[:30]))
            source = e['repository'] + '/blob/' + e['commit'] + '/' + r['path']
            original = tags.get(r['stem'] + '-section-phantom')
            tools = '<div class="tools"><a href="' + source + '">' + ui['source'] + '</a><a href="' + e['release'] + '">' + ui['downloads'] + '</a><a href="' + e['review'] + '">' + ui['choices'] + '</a><a href="https://stacks.math.columbia.edu/' + ('tag/' + original if original else '') + '">' + ui['upstream'] + '</a></div>'
            pager = '<nav class="pager">' + (f'''<a href="{rows[i - 1]['stem']}.html">← {ui['previous']}</a>''' if i else '<span></span>') + (f'''<a href="{rows[i + 1]['stem']}.html">{ui['next']} →</a>''' if i + 1 < len(rows) else '') + '</nav>'
            sections = re.findall('<h([2-4]) id="([^"]+)">(.*?)</h\\1>', rendered, re.S)
            toc = '<details class="toc"><summary>' + ui['section'] + '</summary>' + ''.join(('<a href="#' + a + '">' + re.sub('<[^>]+>', '', t) + '</a><br>' for _, a, t in sections)) + '</details>' if sections else ''
            body = '<div class="eyebrow">' + ui['name'] + ' / ' + str(r['chapter']).zfill(3) + '</div><h1>' + html.escape(r['title']) + '</h1>' + tools + '<details class="notice"><summary>' + re.split('[。.]', ui['notice'])[0] + '</summary><p>' + ui['notice'] + '</p></details>' + pager + toc + '<article class="chapter-body">' + rendered + '</article>' + pager
            (folder / (r['stem'] + '.html')).write_text(page(lang, r['title'], body, sidebar(e, ui, r['stem']), r['stem'], ed), encoding='utf-8')
            validations.append({'locale': lang, 'stem': r['stem'], 'source_bytes': len(raw), 'source_sha256': sha(raw), 'source_url': source, 'expected_labels': len(expected), 'missing_labels': sorted(missing), 'math_nodes': stats['math'], 'fallback_count': len(stats['fallbacks']), 'fallback_examples': stats['fallbacks'][:5], 'unresolved_references': sorted(set(stats['unresolved_references'])), 'pandoc_warnings': warnings[:2000]})
            jwrite(ROOT / 'BUILD_PROGRESS.json', {'chapters': validations, 'complete': False})
            print(lang, r['stem'], len(expected), stats['math'], len(stats['fallbacks']), round(time.monotonic() - started, 2), flush=True)
        home = '<div class="eyebrow">' + ui['name'] + ' / ' + str(len(rows)) + '</div><h1>' + ui['title'] + '</h1><p class="lead">' + ui['intro'] + '</p><p class="notice">' + ui['notice'] + '</p><div class="tools"><a href="introduction.html">' + ui['read'] + ' →</a><a href="' + e['release'] + '">' + ui['downloads'] + '</a><a href="' + e['review'] + '">' + ui['choices'] + '</a></div><ol class="contents">' + ''.join(('<li><a href="' + r['stem'] + '.html"><span class="chapter-number">' + str(r['chapter']).zfill(3) + '</span>' + html.escape(r['title']) + '</a></li>' for r in rows)) + '</ol>'
        (folder / 'index.html').write_text(page(lang, ui['title'], home, sidebar(e, ui, ''), '', ed, False), encoding='utf-8')
        (folder / 'bibliography.html').write_text(page(lang, ui['bibliography'], '<h1>' + ui['bibliography'] + '</h1>' + bibliography_html(bib), sidebar(e, ui, ''), '', ed), encoding='utf-8')
        inventory[lang] = {k: v for k, v in e.items() if k != 'chapters'}
        inventory[lang]['chapters'] = [{k: v for k, v in r.items() if k != 'raw'} for r in rows]
    landing = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Stacks · Read in your language</title><link rel="stylesheet" href="assets/reader.css"></head><body><main class="landing"><div class="eyebrow">Stacks / ∞</div>' + library_landing() + '<h1>Read in your language.<br>阅读 · 読む · 읽기 · Lire</h1><div class="cards">'
    for lang, e in ed.items():
        if lang == 'en':
            landing += '<a class="card" href="https://stacks.math.columbia.edu/"><h2>English · Official</h2><p>The official, continuously maintained Stacks Project. Separate from these unofficial editions.</p><span>Read upstream →</span></a>'
        ui = I18N[lang]
        landing += '<a class="card" href="' + lang + '/index.html" lang="' + ui['lang'] + '"><h2>' + ui['name'] + '</h2><p>' + ui['intro'] + '</p><span>' + ui['read'] + ' →</span></a>'
    landing += '</div><footer><a href="https://kokunoyumeto.github.io/program-matematika-indonesia/en/courses/D100/reader/">Algebraic Geometry Bridge · English</a> · <a href="https://kokunoyumeto.github.io/program-matematika-indonesia/">Program matematika</a><p><a href="reader-editable-source.zip">HTML + LaTeX source / 网页与源码 / ウェブ・ソース / 웹·소스 / Sources web</a> · <a href="renderer/README.md">Rebuild / 重建 / 再生成 / 재생성 / Reconstruire</a> · <a href="renderer/authority/COPYING">GFDL</a></p><p>Unofficial reader / 非官方阅读器 / 非公式リーダー / 비공식 읽기 / Lecteur non officiel.</p><p>Translations / 翻译 / 翻訳 / 번역 / Traductions : OpenAI Codex — GPT-5.6 Sol.</p><p>HTML reader / 网页阅读器 / ウェブリーダー / 웹 리더 / Lecteur HTML : OpenAI Codex — GPT-6 Astra, Ultra effort.</p></footer></main></body></html>'
    (out / 'index.html').write_text(landing, encoding='utf-8')
    (out / '.nojekyll').write_text('')
    jwrite(out / 'editions.json', inventory)
    if not args.navigation_only:
        jwrite(ROOT / ('SAMPLE_VALIDATION.json' if args.sample else 'BUILD_VALIDATION.json'), {'chapters': validations, 'sample': args.sample, 'source_mutations': 0})
    print('DONE', len(validations), flush=True)
if __name__ == '__main__':
    main()
