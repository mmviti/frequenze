/* Frequenze · base comune (v1). Si carica con <script src=".../comune/frequenze.js"></script>
   prima dello script della pagina. Espone l'oggetto globale FQ.
   - Footer: inserito da solo in fondo al <body>. La radice del sito si legge da
     <body data-fq-root="../">; data-fq-foot="fixed" lo fissa in basso (atlante).
   - Helper per le storie: FQ.el, FQ.tx, FQ.$, FQ.$$, FQ.hov, FQ.scaletta, FQ.fmtD, FQ.yf. */
(function(){
 const NS='http://www.w3.org/2000/svg';
 const FQ={};
 FQ.$=s=>document.querySelector(s);FQ.$$=s=>[...document.querySelectorAll(s)];
 FQ.el=(t,a={},p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e};
 FQ.tx=(p,x,y,s,a={})=>{const t=FQ.el('text',Object.assign({x,y},a),p);t.textContent=s;return t};
 FQ.yf=d=>{const [y,m,g]=String(d).split('-').map(Number);return y+((m||6.5)-1)/12+((g||15)-1)/365};
 const M=['','gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
 FQ.fmtD=d=>{if(!d)return '';const [y,m,g]=String(d).split('-');return (g?(+g)+' ':'')+(m?M[+m]+' ':'')+y};
 let tip;
 FQ.hov=(node,html)=>{if(!tip){tip=document.createElement('div');tip.className='fq-tip';tip.setAttribute('role','tooltip');document.body.appendChild(tip)}
  node.addEventListener('mousemove',e=>{tip.innerHTML=typeof html==='function'?html():html;tip.style.opacity=1;const w=tip.offsetWidth;tip.style.left=Math.min(e.clientX+14,innerWidth-w-8)+'px';tip.style.top=(e.clientY+14)+'px'});
  node.addEventListener('mouseleave',()=>tip.style.opacity=0)};
 /* Scaletta: crea un link per ogni main>section[data-t] dentro #nav, evidenzia la traccia in vista,
    gestisce il menu su telefono (#mnu). */
 FQ.scaletta=(navSel='#nav',btnSel='#mnu')=>{const nav=FQ.$(navSel),btn=FQ.$(btnSel),secs=FQ.$$('main>section[data-t]');
  secs.forEach((s,i)=>{const a=document.createElement('a');a.className='t';a.href='#'+s.id;a.innerHTML=`<span>${s.id==='fonti'?'—':String(i+1).padStart(2,'0')}</span><span>${s.dataset.t}</span>`;a.onclick=()=>{nav.classList.remove('open');btn&&btn.setAttribute('aria-expanded','false')};nav.appendChild(a)});
  if(btn)btn.onclick=()=>{const o=nav.classList.toggle('open');btn.setAttribute('aria-expanded',o)};
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)FQ.$$(navSel+' a.t').forEach(a=>a.classList.toggle('on',a.hash==='#'+e.target.id))}),{rootMargin:'-45% 0px -50% 0px'});secs.forEach(s=>io.observe(s))};
 function footer(){if(document.querySelector('.fq-foot'))return;const r=document.body.dataset.fqRoot??'';
  const f=document.createElement('footer');f.className='fq-foot'+(document.body.dataset.fqFoot==='fixed'?' fixed':'');f.setAttribute('aria-label','Frequenze');
  f.innerHTML=`<b>FREQUENZE</b><a href="${r||'./'}">Atlante</a><a href="${r}fonti/">Fonti</a><a href="${r}risorse/">Risorse</a><a href="${r}il-progetto/">Il progetto</a><a href="${r}chi-sono/">Chi sono</a>`;document.body.appendChild(f)}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',footer);else footer();
 window.FQ=FQ;
})();
