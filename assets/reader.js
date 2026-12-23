(()=>{'use strict';
const search=document.querySelector('#chapter-search');
if(search)search.addEventListener('input',()=>{const q=search.value.toLocaleLowerCase();document.querySelectorAll('aside a[data-chapter]').forEach(x=>x.hidden=!x.textContent.toLocaleLowerCase().includes(q));});
const peers=JSON.parse(document.querySelector('#language-anchors')?.textContent||'{}');
function updateLanguages(){const id=decodeURIComponent(location.hash.slice(1));document.querySelectorAll('[data-language]').forEach(a=>{const base=a.href.split('#')[0];a.href=base+(id&&peers[a.dataset.language]?.includes(id)?'#'+encodeURIComponent(id):'');});}
updateLanguages();addEventListener('hashchange',updateLanguages);
function jumpToHash(){const here=location.hash.slice(1);if(here)document.getElementById(decodeURIComponent(here))?.scrollIntoView({behavior:'instant',block:'start'});}
addEventListener('load',()=>{const ready=window.MathJax?.startup?.promise;if(ready)ready.then(jumpToHash);else jumpToHash();});
})();
/* 23 December 2026: this older web edition keeps the text of July 2026; a line above every page leads to the current one. */
(()=>{'use strict';
const R='https://kokunoyumeto.github.io/stacks-reader/',N={
zh:['本页是 2026 年 7 月的旧版文本。新版（依据 2026 年 12 月 17 日的修订）：','Stacks Project 阅读器',R+'zh-hans/'],
ja:['このページは2026年7月の旧版である。2026年12月17日の改訂による新しい版：','Stacks Project リーダー',R+'ja/'],
ko:['이 쪽은 2026년 7월의 옛 판이다. 2026년 12월 17일의 개정에 따른 새 판: ','Stacks Project 리더',R+'ko/'],
fr:["Cette page donne l'ancien texte de juillet 2026. L'édition à jour, d'après la révision du 17 décembre 2026 : ",'Lecteur du Stacks Project',R+'fr/'],
en:['This page shows an older state of the AI-integrated edition. Its own website: ','AI-integrated Stacks edition','https://kokunoyumeto.github.io/unofficial-stacks-project-ai-drafts/']};
const n=N[(document.documentElement.lang||'en').slice(0,2)]||N.en,p=document.createElement('p'),a=document.createElement('a');
p.style.cssText='margin:0;padding:.6em 1em;background:#fff3cd;color:#3a2f00;font-size:.95em';p.textContent=n[0];a.href=n[2];a.textContent=n[1];a.style.color='#0b4a8f';p.append(a);
document.body.prepend(p);
})();
