"""Read-only static validation of every generated document and local link."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import collections,hashlib,json,re,sys

ROOT=Path(__file__).resolve().parent
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.ids=[];self.links=[];self.math=0;self.h1=0;self.lang=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a' and a.get('href'):self.links.append(a['href'])
        if tag in ['script','link']:
            value=a.get('src') or a.get('href')
            if value:self.links.append(value)
        if tag=='html':self.lang=a.get('lang')
        if tag=='h1':self.h1+=1
        if tag=='span' and 'math' in a.get('class','').split():self.math+=1

def main():
    site=Path(sys.argv[1]).resolve();pages={};errors=[];external=set();local_count=0;inventory=[]
    for p in sorted(site.rglob('*')):
        if not p.is_file() or '.git' in p.relative_to(site).parts:continue
        raw=p.read_bytes();rel=p.relative_to(site).as_posix()
        inventory.append({'path':rel,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest().upper()})
        if p.suffix in ['.html','.json','.js','.css']:
            text=raw.decode('utf-8')
            if re.search(r'[A-Z]:[\\/](?:Users|stacks_fr)|Bearer\s+[A-Za-z0-9]|ghp_[A-Za-z0-9]',text):errors.append([rel,'private-path-or-credential-pattern'])
        if p.suffix=='.html':
            parser=Page();parser.feed(text);pages[p]=parser
            duplicates=[k for k,n in collections.Counter(parser.ids).items() if n>1]
            if duplicates:errors.append([rel,'duplicate-id',duplicates[:10]])
            if parser.h1!=1:errors.append([rel,'h1-count',parser.h1])
            if not parser.lang:errors.append([rel,'missing-language'])
    target_cache={};id_sets={p:set(parser.ids) for p,parser in pages.items()};exists_cache={}
    for p,parser in pages.items():
        for href in parser.links:
            u=urlsplit(href)
            if u.scheme or u.netloc:
                if u.scheme in ['http','https']:external.add(href)
                continue
            cache_key=(p.parent,u.path)
            if cache_key not in target_cache:target_cache[cache_key]=(p.parent/unquote(u.path)).resolve() if u.path else p
            target=target_cache[cache_key] if u.path else p
            local_count+=1
            if not target.is_relative_to(site):errors.append([str(p.relative_to(site)),'escape',href]);continue
            if target not in exists_cache:exists_cache[target]=target.exists()
            if not exists_cache[target]:errors.append([str(p.relative_to(site)),'missing-file',href]);continue
            if u.fragment and target in pages and unquote(u.fragment) not in id_sets[target]:
                errors.append([str(p.relative_to(site)),'missing-anchor',href])
    build=json.loads((ROOT/'BUILD_VALIDATION.json').read_bytes())
    for r in build['chapters']:
        p=site/r['locale']/(r['stem']+'.html')
        if p not in pages:errors.append([str(p),'missing-chapter']);continue
        if pages[p].math!=r['math_nodes']:errors.append([str(p),'math-node-loss',pages[p].math,r['math_nodes']])
    receipt={'status':'PASS' if not errors else 'FAIL','html_pages':len(pages),'chapters':len(build['chapters']),'local_links_checked':local_count,'files':len(inventory),'bytes':sum(x['bytes'] for x in inventory),'errors':errors,'external_urls':sorted(external),'full_math_render_audit':False,'limitations':'Static full-corpus checks plus bounded browser sampling; not a linguistic re-audit or full human review.'}
    (ROOT/'SITE_VALIDATION.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT/'SITE_MANIFEST.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in receipt.items() if k not in ['external_urls','errors']}));print('Errors:',len(errors));print(json.dumps(errors[:30],ensure_ascii=False))
    return bool(errors)
if __name__=='__main__':sys.exit(main())
