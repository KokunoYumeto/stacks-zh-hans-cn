(()=>{'use strict';
const search=document.querySelector('#chapter-search');
if(search)search.addEventListener('input',()=>{const q=search.value.toLocaleLowerCase();document.querySelectorAll('aside a[data-chapter]').forEach(x=>x.hidden=!x.textContent.toLocaleLowerCase().includes(q));});
const peers=JSON.parse(document.querySelector('#language-anchors')?.textContent||'{}');
function updateLanguages(){const id=decodeURIComponent(location.hash.slice(1));document.querySelectorAll('[data-language]').forEach(a=>{const base=a.href.split('#')[0];a.href=base+(id&&peers[a.dataset.language]?.includes(id)?'#'+encodeURIComponent(id):'');});}
updateLanguages();addEventListener('hashchange',updateLanguages);
function jumpToHash(){const here=location.hash.slice(1);if(here)document.getElementById(decodeURIComponent(here))?.scrollIntoView({behavior:'instant',block:'start'});}
addEventListener('load',()=>{const ready=window.MathJax?.startup?.promise;if(ready)ready.then(jumpToHash);else jumpToHash();});
})();
