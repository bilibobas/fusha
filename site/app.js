const $=s=>document.querySelector(s),TABS={news:"Новости",videos:"Видео",music:"Музыка",fav:"Избранное"};
const Store={k:"arabic-hub.fav.v1",all(){try{return JSON.parse(localStorage.getItem(this.k)||"{}")}catch{return{}}},save(f){localStorage.setItem(this.k,JSON.stringify(f))}};
let D={},tab="news",q="";const A={};let S=null;
const AR=/[\u0600-\u06FF]+/g,nk=w=>w.replace(/\u0640/g,"");
const wrap=(t,an)=>an?esc(t).replace(AR,w=>an.words[nk(w)]?`<span class="w" data-w="${nk(w)}">${w}</span>`:w):esc(t);
function panel(it,an){const s=S&&S.id===it.id&&an&&an.words[S.w];if(!s)return"";
 return `<div class="wp"><b class="ar" lang="ar" style="font-size:1.4rem;line-height:1.8">${esc(s.voc)}</b>
 <span>Словарная форма: <span lang="ar">${esc(s.lemma)}</span>${s.ru?` — ${esc(s.ru)} <i>(машинный перевод слова)</i>`:""}</span>
 <span>Часть речи: ${esc(s.pos)}${s.root?` · корень: <span lang="ar">${esc(s.root)}</span>`:""}</span>
 ${s.tags.length?`<span>${esc(s.tags.join(", "))}</span>`:""}
 <i>${s.alts>1?`Вариантов разбора: ${s.alts}. Показан самый частотный без учёта контекста, возможна ошибка.`:"Вариант разбора один."}</i></div>`}
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const fmt=d=>d?new Date(d).toLocaleDateString("ru-RU",{day:"numeric",month:"long",year:"numeric"}):"";
function card(it,inFav){const f=Store.all(),saved=!!f[it.id];let media="";const an=A[it.id]||it.analysis;
 if(it.type==="video")media=`<div class="vid" data-y="${esc(it.youtube_id)}"><img src="${esc(it.image)}" alt=""><button data-play>Смотреть</button></div>`;
 else if(it.image)media=`<img loading="lazy" src="${esc(it.image)}" alt="">`;
 if(it.preview)media+=`<audio controls preload="none" src="${esc(it.preview)}"></audio>`;
 const ru=it.title_ru?`<p class="ru">${esc(it.title_ru)}${it.machine_translated?' <span class="meta">(машинный перевод)</span>':""}</p>`:"";
 const meta=[it.artist,it.source,it.genre,fmt(it.published_at)].filter(Boolean).map(esc).join(" · ");
 return `<article data-id="${esc(it.id)}"><p class="ar" lang="ar">${wrap(it.title_ar||it.title,an)}</p>${ru}${media}${it.summary_ar?`<p class="sum" lang="ar">${wrap(it.summary_ar,an)}</p>`:""}${panel(it,an)}
 <div class="meta">${meta}</div><div class="act"><a href="${esc(it.url)}" target="_blank" rel="noopener">Оригинал</a>
 ${it.has_analysis&&!an?"<button data-an>Разбор слов</button>":""}<button data-fav>${saved?"★ В избранном":"☆ Сохранить"}</button></div>
 ${inFav?`<textarea data-note placeholder="Заметка">${esc(f[it.id]?.note)}</textarea>`:""}</article>`}
function render(){document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("on",b.dataset.t===tab));
 let items=tab==="fav"?Object.values(Store.all()).sort((a,b)=>b.added_at.localeCompare(a.added_at)):D[tab]||[];
 if(q)items=items.filter(i=>JSON.stringify([i.title_ar,i.title,i.title_ru,i.artist,i.note]).toLowerCase().includes(q));
 const tools=tab==="fav"?`<div class="act"><button id="exp">Экспорт JSON</button><label><button onclick="this.nextElementSibling.click()">Импорт JSON</button><input id="imp" type="file" accept=".json" hidden></label></div>`:"";
 $("#list").innerHTML=tools+(items.length?items.slice(0,200).map(i=>card(i,tab==="fav")).join(""):`<p class="empty">${tab==="fav"?"Пока пусто. Нажмите «Сохранить» на любом материале.":"Материалов пока нет. Запустите обновление в GitHub Actions."}</p>`);}
$("#tabs").innerHTML=Object.entries(TABS).map(([k,v])=>`<button data-t="${k}">${v}</button>`).join("");
$("#tabs").onclick=e=>{if(e.target.dataset.t){tab=e.target.dataset.t;render()}};
$("#q").oninput=e=>{q=e.target.value.toLowerCase();render()};
$("#theme").onclick=()=>{const d=document.documentElement,n=d.dataset.theme==="dark"?"light":"dark";d.dataset.theme=n;localStorage.setItem("theme",n)};
document.documentElement.dataset.theme=localStorage.getItem("theme")||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light");
$("#list").onclick=async e=>{const a=e.target.closest("article"),t=e.target;if(t.dataset.play){const v=t.closest(".vid");v.outerHTML=`<iframe src="https://www.youtube.com/embed/${v.dataset.y}?autoplay=1&hl=ar&cc_lang_pref=ar&cc_load_policy=1" allow="autoplay;encrypted-media;fullscreen" allowfullscreen></iframe>`}
 if(t.dataset.an&&a){const id=a.dataset.id;A[id]=await fetch(`data/analysis/${id}.json`).then(r=>r.json()).catch(()=>null);render()}
 if(t.classList.contains("w")&&a){S={id:a.dataset.id,w:t.dataset.w};render()}
 if(t.dataset.fav&&a){const id=a.dataset.id,f=Store.all();if(f[id]){delete f[id];Store.save(f);return render()}
  const it=(D[tab]||[]).find(i=>i.id===id),an=A[id]||(it.has_analysis?await fetch(`data/analysis/${id}.json`).then(r=>r.json()).catch(()=>null):null);
  const g=Store.all();g[id]={...it,analysis:an||undefined,added_at:new Date().toISOString(),note:""};Store.save(g);render()}
 if(t.id==="exp"){const l=document.createElement("a");l.href=URL.createObjectURL(new Blob([JSON.stringify(Store.all(),null,1)],{type:"application/json"}));l.download="arabic-hub-favorites.json";l.click()}};
$("#list").onchange=e=>{if(e.target.dataset.note!==undefined){const f=Store.all(),id=e.target.closest("article").dataset.id;f[id].note=e.target.value;Store.save(f)}
 if(e.target.id==="imp"){e.target.files[0].text().then(t=>{Store.save({...Store.all(),...JSON.parse(t)});render()}).catch(()=>alert("Не удалось прочитать файл"))}};
Promise.all(["news","videos","music","metadata"].map(n=>fetch(`data/${n}.json`).then(r=>r.json()).catch(()=>null))).then(([n,v,m,meta])=>{D={news:n||[],videos:v||[],music:m||[]};
 const t=Object.values(meta?.new||{}).reduce((a,b)=>a+b,0);
 $("#stat").textContent=`${fmt(new Date())}`+(meta?` · обновлено ${fmt(meta.updated_at)} · новых: ${t}`:"");render()});
