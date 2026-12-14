(function(){
var b=document.querySelector('.burger'),m=document.getElementById('menu');
function set(o){m.classList.toggle('open',o);b.setAttribute('aria-expanded',o)}
if(b){b.addEventListener('click',function(){set(!m.classList.contains('open'))});
m.addEventListener('click',function(e){if(e.target.closest('a'))set(false)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&m.classList.contains('open')){set(false);b.focus()}})}
document.querySelectorAll('[data-copy]').forEach(function(x){x.addEventListener('click',function(){navigator.clipboard.writeText(x.dataset.copy).then(function(){x.textContent='Link copiado'},function(){x.textContent=x.dataset.copy})})});
var bar=document.querySelector('.consent'),mem=null;
function get(){try{return localStorage.getItem('consent')}catch(e){return mem}}
function save(v){mem=v;try{localStorage.setItem('consent',v)}catch(e){}}
var loaded=false;
function load(){if(loaded)return;loaded=true;var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=AW-819923653';document.head.appendChild(s);
window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config','AW-819923653',{allow_ad_personalization_signals:false})}
document.addEventListener('click',function(e){var a=e.target.closest('a[href*="wa.me/55"]');if(a&&loaded)gtag('event','conversion',{send_to:'AW-819923653/F95qCMPGt7odEMWV_IYD'})},true);
if(bar){var c=get();if(c==='sim')load();else if(!c)bar.hidden=false;
document.addEventListener('click',function(e){var t=e.target.closest('[data-consent]');if(t){var was=get();save(t.dataset.consent);bar.hidden=true;if(t.dataset.consent==='sim')load();else if(was==='sim')location.reload()}
if(e.target.closest('[data-cookies]'))bar.hidden=false})}
})();