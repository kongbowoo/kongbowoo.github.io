(()=>{'use strict';
const links=[['首页','Home','/','⌂'],['研究','Research','/#research','⌕'],['项目','Projects','/lab/','▦'],['知识库','Knowledge','/knowledge/','▤'],['专利','Patents','/patents/','§']];
function init(){
let en=false;try{en=localStorage.getItem('lang')==='en'}catch(e){}
const path=location.pathname.replace(/index\.html$/,'');
const legacy=document.getElementById('lang');
const nav=document.createElement('nav');nav.className='tech-nav';
const brand=document.createElement('a');brand.href='/';brand.className='brand';brand.textContent="John's Tech Lab";nav.append(brand);
const footer=document.createElement('footer');footer.className='tech-footer';const foot=document.createElement('nav');foot.className='footer-nav';footer.append(foot);
const pairs=[];for(const item of links){for(const parent of [nav,foot]){const a=document.createElement('a');a.href=item[2];const label=document.createElement('span');if(parent===foot){const icon=document.createElement('span');icon.className='footer-icon';icon.setAttribute('aria-hidden','true');icon.textContent=item[3];a.append(icon)}a.append(label);parent.append(a);pairs.push({a,label,item})}}
const switches=[];function languageControl(cls){const g=document.createElement('div');g.className='language-toggle '+cls;g.setAttribute('role','group');g.setAttribute('aria-label','Language / 语言');for(const [code,value] of [['CN',false],['EN',true]]){const b=document.createElement('button');b.type='button';b.textContent=code;b.setAttribute('aria-label',value?'English':'简体中文');b.addEventListener('click',()=>setLanguage(value));g.append(b);switches.push({b,value})}return g}
nav.append(languageControl(''));foot.append(languageControl('footer-language'));
const toggle=document.createElement('button');toggle.type='button';toggle.className='nav-toggle';toggle.textContent='☰';toggle.setAttribute('aria-expanded','false');toggle.addEventListener('click',()=>{const open=nav.classList.toggle('is-open');toggle.setAttribute('aria-expanded',String(open));toggle.textContent=open?'×':'☰'});nav.append(toggle);
const main=document.querySelector('main');if(main){main.id=main.id||'main-content';const skip=document.createElement('a');skip.className='skip-link';skip.href='#'+main.id;skip.dataset.zh='跳至正文';skip.dataset.en='Skip to content';document.body.prepend(skip)}
document.body.prepend(nav);document.body.append(footer);
function sync(){document.documentElement.lang=en?'en':'zh-CN';document.querySelectorAll('[data-zh][data-en]').forEach(x=>{x.textContent=x.dataset[en?'en':'zh']});document.querySelectorAll('[data-placeholder-zh]').forEach(x=>x.placeholder=x.dataset[en?'placeholderEn':'placeholderZh']);pairs.forEach(({a,label,item})=>{label.textContent=item[en?1:0];const active=item[2]==='/'?path==='/'&&!location.hash:item[2]==='/#research'?path==='/'&&location.hash==='#research':path===item[2];a.classList.toggle('active',active);if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});switches.forEach(({b,value})=>b.setAttribute('aria-pressed',String(value===en)));nav.setAttribute('aria-label',en?'Main navigation':'主导航');foot.setAttribute('aria-label',en?'Footer navigation':'页尾导航');toggle.setAttribute('aria-label',en?'Toggle menu':'展开或关闭菜单');document.dispatchEvent(new CustomEvent('site-language',{detail:{en}}))}
function setLanguage(value){if(legacy&&((document.documentElement.lang==='en')!==value))legacy.click();en=value;try{localStorage.setItem('lang',en?'en':'zh')}catch(e){}sync()}
setLanguage(en);window.addEventListener('hashchange',sync);nav.addEventListener('click',e=>{if(e.target.closest('a')&&nav.classList.contains('is-open')){nav.classList.remove('is-open');toggle.setAttribute('aria-expanded','false');toggle.textContent='☰'}});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();