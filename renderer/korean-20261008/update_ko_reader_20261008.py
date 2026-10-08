"""Reconcile the existing Korean HTML reader with the released two-chapter repair.

No translation is authored here. All source bytes are bound to the public release.
"""
from __future__ import annotations
import argparse, collections, hashlib, html, importlib.util, json, re, subprocess
from html.parser import HTMLParser
from pathlib import Path

BASE = 'f90daee5768b4d5491b30b0b782b9eeb586e7322'
COMMIT = 'c1f8c18618052cdffaa84837f379c900f8129a63'
REPO_URL = 'https://github.com/KokunoYumeto/stacks-ko-kr'
RELEASE = REPO_URL + '/releases/tag/ko-kr-2026.10.08-source-fidelity-r1'
SOURCE = REPO_URL + '/blob/' + COMMIT + '/editions/2026-10-08-source-fidelity/src/'
REVIEW = REPO_URL + '/blob/' + COMMIT + '/editions/2026-10-08-source-fidelity/review/README.ko.md'
EXPECTED = {'curves': '4325B0BC44B824EA2FCE6D7D063DD2CB0E0803C08D2ECFFE66ABEA03F5D47BCD',
            'etale-cohomology': '33302632C8DEBECFD08E0BBAD9CEED318EFCC33D35DA1B3CF5241D84B5578AF0'}
NOTICE = ('<section class="notice" id="korean-source-fidelity-update"><strong>2026년 10월 8일 공개본 반영.</strong> '
          '제53장과 제59장의 웹 본문은 공개된 수정본 LaTeX와 일치하도록 다시 생성했습니다. '
          '나머지 114장의 본문은 그대로입니다. 공식 원문의 오류 제안과 수학적 추가 내용은 번역 본문에 섞지 않습니다. '
          '이는 두 장의 한정된 수정이며, 전체 번역의 새로운 검토나 전문가 검토 완료를 뜻하지 않습니다. '
          '<a href="' + REVIEW + '">수정 근거와 검토 기록</a>.</section>')
FOOTER = ('초기 번역: OpenAI Codex — GPT-5.6 Sol, Ultra effort. '
          '이번 공개본의 한정된 교정 통합 및 웹판 갱신: OpenAI Codex — GPT-6 Astra, Ultra effort. '
          '전문가의 인간 검토는 이루어졌다고 주장하지 않습니다.<br>'
          '지원하지 않는 TeX 구조는 코드로 표시합니다. 수식과 판면의 기준 자료는 공개 PDF와 LaTeX입니다. '
          '<a href="reader-ko-source-20261008.zip">웹판과 전체 편집 가능 소스 ZIP</a>. '
          '기존 다국어 소스 묶음에는 갱신 전 본문이 포함될 수 있으므로 이 묶음을 사용하십시오.')

def sha(raw): return hashlib.sha256(raw).hexdigest().upper()
def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw if isinstance(raw, bytes) else raw.encode('utf-8'))
def jraw(obj): return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode()
def math_nodes(node):
    if isinstance(node, list): return [a for x in node for a in math_nodes(x)]
    if isinstance(node, dict):
        if node.get('t') == 'Math': return [node['c'][1]]
        return [a for x in node.values() for a in math_nodes(x)]
    return []

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.math, self.current = [], [], [], None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'): self.ids.append(a['id'])
        if tag == 'a' and a.get('href'): self.links.append(a['href'])
        if tag == 'span' and 'math' in a.get('class', '').split():
            assert self.current is None
            self.current = []
    def handle_data(self, data):
        if self.current is not None: self.current.append(data)
    def handle_endtag(self, tag):
        if tag == 'span' and self.current is not None:
            value = ''.join(self.current)
            assert value[:2] in ('\\(', '\\[') and value[-2:] in ('\\)', '\\]')
            self.math.append(value[2:-2]); self.current = None

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--edition', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    archived = not (a.repo/'.git').exists()
    if archived:
        baseline=json.loads((a.repo/'BASELINE_FILES.json').read_bytes())
        assert baseline['commit']==BASE
        for item in baseline['files']:
            assert sha((a.repo/item['path']).read_bytes())==item['sha256'], item['path']
    else:
        assert subprocess.check_output(['git','-C',str(a.repo),'rev-parse','HEAD'], text=True).strip() == BASE
    receipt = json.loads((a.edition / 'PUBLIC_RECEIPT.json').read_bytes())
    assert receipt['status'] == 'PUBLIC_BYTE_VERIFIED' and receipt['github']['commit'] == COMMIT
    spec = importlib.util.spec_from_file_location('renderer', a.repo / 'renderer/build_multilingual.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    editions = json.loads((a.repo / 'editions.json').read_bytes())
    inputs = json.loads((a.repo / 'renderer/inputs/editions.json').read_bytes())
    old = inputs['ko']; rows = old['chapters']; anchors = {}; identities = []
    # Read committed bytes; a Windows checkout can expand LF to CRLF.
    paths=['renderer/inputs/ko/'+row['stem']+'.tex' for row in rows]
    paths+=['ko/'+row['stem']+'.html' for row in rows]+['ko/index.html','ko/bibliography.html']
    bound_inputs = {name:(a.repo/name).read_bytes() for name in paths} if archived else m.blobs(a.repo,BASE,paths)
    tags = {label: tag for tag, label in (line.split(',',1) for line in (m.AUTH/'tags/tags').read_text().splitlines() if line and not line.startswith('#'))}
    for row in rows:
        stem = row['stem']; prior = bound_inputs['renderer/inputs/ko/'+stem+'.tex']
        assert sha(prior) == row['reader_source_sha256'], stem
        raw = (a.edition/'src'/f'{stem}.tex').read_bytes()
        if stem in EXPECTED: assert sha(raw) == EXPECTED[stem], stem
        else: assert raw == prior, ('unexpected source change', stem)
        identities.append({'stem':stem,'bytes':len(raw),'sha256':sha(raw),'changed':raw != prior})
        for label in m.labels_of(raw, stem):
            assert label not in anchors
            anchors[label] = {'stem':stem,'tag':tags.get(label)}
    assert len(rows) == 116 and sum(x['changed'] for x in identities) == 2
    checks = []
    for row in rows:
        stem = row['stem']
        before = bound_inputs['ko/'+stem+'.html'].decode()
        text = before
        old_article = re.search(r'<article class="chapter-body">(.*?)</article>', before, re.S)
        assert old_article
        if stem in EXPECTED:
            raw = (a.edition/'src'/f'{stem}.tex').read_bytes()
            stats = {'math':0,'fallbacks':[],'unresolved_references':[]}
            ready = m.prepare(raw.decode('utf-8-sig'),stem,'ko',anchors,stats)
            result = subprocess.run([m.PANDOC,'-f','latex+raw_tex','-t','json'],input=ready.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=m.ROOT,timeout=120,check=True)
            ast = json.loads(result.stdout)
            expected = [re.sub(r'\\hypertarget\{([^{}]+)\}\{\}', '', v) for v in math_nodes(ast)]
            ast = m.transform_ast(ast,stats)
            assert expected == math_nodes(ast)
            body = subprocess.check_output([m.PANDOC,'-f','json','-t','html5','--mathjax','--wrap=none','--shift-heading-level-by=1'],input=json.dumps(ast,ensure_ascii=False).encode(),timeout=120).decode().replace('\r\n','\n')
            parsed = Page(); parsed.feed(body)
            assert collections.Counter(expected) == collections.Counter(parsed.math)
            labels = {k for k,v in anchors.items() if v['stem'] == stem}
            assert not (labels-set(parsed.ids)), (stem, labels-set(parsed.ids))
            assert not stats['unresolved_references'], stats['unresolved_references']
            for label in labels:
                if anchors[label]['tag']:
                    body = body.replace('<span id="'+label+'"></span>', '<a class="tag" id="'+label+'" href="#'+label+'">['+anchors[label]['tag']+']</a>')
            text = text[:old_article.start(1)] + body + text[old_article.end(1):]
            new_sections = re.findall(r'<h([2-4]) id="([^"]+)">(.*?)</h\1>',body,re.S)
            toc = '<details class="toc"><summary>'+m.I18N['ko']['section']+'</summary>'+''.join('<a href="#'+i+'">'+re.sub('<[^>]+>','',t)+'</a><br>' for _,i,t in new_sections)+'</details>'
            text, count = re.subn(r'<details class="toc">.*?</details>',lambda _:toc,text,count=1,flags=re.S); assert count == 1
            def peers(match):
                data=json.loads(match[1]); data['ko']=m.labels_of(raw,stem)
                return '<script type="application/json" id="language-anchors">'+json.dumps(data).replace('<','\\u003c')+'</script>'
            text,count=re.subn(r'<script type="application/json" id="language-anchors">(.*?)</script>',peers,text,count=1,flags=re.S); assert count == 1
            checks.append({'stem':stem,'source_sha256':sha(raw),'labels':len(labels),'math_nodes':len(expected),'ordered_math_ast_exact':True,'html_formula_multiset_exact':True,'unresolved_references':[],'fallback_count':len(stats['fallbacks']),'pandoc_warnings':result.stderr.decode()[:2000]})
            save(a.out/'renderer/inputs/ko'/f'{stem}.tex',raw)
        else:
            assert re.search(r'<article class="chapter-body">(.*?)</article>',text,re.S)[1] == old_article[1]
        text = text.replace(old['repository']+'/blob/'+old['commit']+'/'+row['path'],SOURCE+stem+'.tex')
        text = text.replace(old['release'],RELEASE).replace(old['review'],REVIEW)
        text = text.replace('<main id="reading">','<main id="reading">'+NOTICE,1)
        text,n=re.subn(r'<footer>.*?</footer>',lambda _:'<footer>'+FOOTER+'</footer>',text,count=1,flags=re.S); assert n == 1
        save(a.out/'ko'/f'{stem}.html',text)
    downloads='<div class="tools">'+''.join('<a href="'+f['url']+'">'+label+'</a>' for f,label in zip(receipt['github']['files'][:3],['누적 PDF','누적 LaTeX 파일','전체 편집 가능 소스 ZIP']))+'<a href="https://zenodo.org/records/23233972">Zenodo 영구 보존본</a><a href="reader-ko-source-20261008.zip">웹판 소스 ZIP</a></div>'
    for name in ['index','bibliography']:
        text=bound_inputs['ko/'+name+'.html'].decode()
        text=text.replace(old['release'],RELEASE).replace(old['review'],REVIEW)
        text=text.replace('<main id="reading">','<main id="reading">'+NOTICE+(downloads if name=='index' else ''),1)
        text,n=re.subn(r'<footer>.*?</footer>',lambda _:'<footer>'+FOOTER+'</footer>',text,count=1,flags=re.S); assert n == 1
        save(a.out/'ko'/f'{name}.html',text)
    for data in [editions,inputs]:
        ko=data['ko']; ko['historical_commit']=ko['commit']; ko['commit']=COMMIT; ko['release']=RELEASE; ko['review']=REVIEW
        ko['reader_source_archive']='ko/reader-ko-source-20261008.zip'
        if 'input_sha256' in ko: ko['historical_input_sha256']=ko.pop('input_sha256')
        for row in ko['chapters']:
            identity=next(x for x in identities if x['stem']==row['stem'])
            row['path']='editions/2026-10-08-source-fidelity/src/'+row['stem']+'.tex'
            row['target']={'path':row['path'],'bytes':identity['bytes'],'sha256':identity['sha256']}
            row['reader_source_sha256']=identity['sha256']
    save(a.out/'editions.json',jraw(editions)); save(a.out/'renderer/inputs/editions.json',jraw(inputs))
    pages={}
    for path in sorted((a.out/'ko').glob('*.html')):
        parsed=Page(); parsed.feed(path.read_text(encoding='utf-8'))
        assert len(parsed.ids)==len(set(parsed.ids)), ('duplicate HTML ids',path.name)
        pages[path.name]=parsed
    bad=[]
    for name,page in pages.items():
        for link in page.links:
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:',link) or link.startswith('../') or link.endswith('.zip'): continue
            path,sep,frag=link.partition('#'); path=path or name
            if path not in pages or (frag and frag not in pages[path].ids): bad.append([name,link])
    assert not bad,bad[:10]
    report={'status':'PASS','source_commit':COMMIT,'prior_reader_commit':BASE,'chapters_regenerated':checks,'unchanged_chapter_bodies':114,'source_units':identities,'html_pages':len(pages),'internal_navigation_errors':bad,'source_mutations':0,'scope':'Two released chapters regenerated; remaining chapter bodies unchanged. Not a new language or expert audit.','files':[{'path':p.relative_to(a.out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(a.out.rglob('*')) if p.is_file() and p.name!='BUILD_VALIDATION.json']}
    save(a.out/'BUILD_VALIDATION.json',jraw(report))
    print(json.dumps({k:report[k] for k in ['status','chapters_regenerated','unchanged_chapter_bodies','html_pages','internal_navigation_errors']},ensure_ascii=False))

if __name__=='__main__': main()
