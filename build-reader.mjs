/** Offline illustrated edition. Run after draw.py; requires Node 24 and marked@17.0.5. */
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { marked } = createRequire(import.meta.url)('marked');
const local = name => new URL(name, import.meta.url);
const text = name => readFileSync(local(name), 'utf8');
const data = (name, type='image/png') => `data:${type};base64,${readFileSync(local(name)).toString('base64')}`;
const md = text('README.md');
const lab = text('lab.html').split('<!-- OBSERVATORY -->')[1].split('<!-- /OBSERVATORY -->')[0]
  .replace(/'img\/[\w-]+\.png'/g, name => `'${data(name.slice(1,-1))}'`);
const prompt = md.split('## 10　')[1].split('```text\n')[1].split('```')[0].trim();
const titles = ['创作任务书','剪影与遮挡','明度与配色','材质与笔触','系列与变体','空间与昼夜','动作与帧差','界面与反馈','检查与交付','给 AI 的任务书'];
const nav = titles.map((label,i) => {
  const n = String(i+1).padStart(2,'0');
  return `<a href="#s${n}"><b>${n}</b>${label}</a>`;
}).join('');
const tile = md.match(/```html\n([\s\S]*?)```/)[1];
const download = `<a href="${data('draw.py','text/plain;charset=utf-8')}" download="draw.py">保存绘图源码 ↓</a>`;
let article = marked.parse(md)
  .replace(/<h1>.*?<\/h1>/, '<h1>从剪影到动作</h1>')
  .replace(/<p><img src="img\/day.png".*?<\/p>/, () => `<div id="demo">${lab}</div>`)
  .replace(/<p><img src="(img\/[\w-]+\.png)" alt="([^"]*)"><\/p>/g, (_,file,alt) => `<figure><button type="button" class="plate" aria-label="放大查看：${alt}"><img width="960" src="${data(file)}" alt="${alt}"></button></figure>`)
  .replace(/<p><em>(.*?)<\/em><\/p>/g, '<p class="caption">$1</p>')
  .replace(/<h2>(\d\d)　(.*?)<\/h2>/g, '<h2 id="s$1"><span>$1</span>$2</h2>')
  .replace(/<table>/g,'<div class="scroll" tabindex="0" role="region" aria-label="横向滚动表格"><table>').replace(/<\/table>/g,'</table></div>')
  .replace(/<code>(#[A-Fa-f0-9]{6})<\/code>/g, '<code class="hex"><i style="background:$1"></i>$1</code>')
  .replace(/<pre><code class="language-(\w+)">([\s\S]*?)<\/code><\/pre>/g,(_,lang,s) => {
    const isPrompt = s.startsWith('为 [题材]');
    const label = isPrompt?'可复制的创作任务书':lang==='text'?'位移表 · px':lang.toUpperCase();
    return (lang==='html'?`<div class="pressDemo">${tile}<span aria-live="polite">按下按钮，观察下沿的厚度。</span></div>`:'') +
      `<div class="snippet${isPrompt?' brief':''}"><div><span>${label}</span><button type="button" data-copy="block">复制</button></div><pre tabindex="0"><code>${s}</code></pre></div>`;
  }).replace(/<p><strong>使用方式[\s\S]*?<\/p>/, '<p class="note"><strong>试一试</strong>　点「递信」看一次完整动作，再把滑块拖到第 25、28、31 帧。切到「剪影」只看动作，切到「灰阶」检查焦点。下文的数字对应这里的实际帧号。</p>');
if (article.match(/(?:src|href)="(img\/|draw.py|lab.html)/) || !article.includes('id="s10"')) throw Error('Missing illustration or chapter');
const quote = value => JSON.stringify(value).replaceAll('<','\\u003c');
const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><title>像素美术手册 · 从剪影到动作</title>
<style>
:root{--paper:#fffaf0;--cream:#f6f0df;--ink:#202c40;--teal:#076a63;--sand:#d8d0b8;--red:#a34229;--muted:#5e645f;--mono:ui-monospace,SFMono-Regular,Consolas,monospace}*{box-sizing:border-box}html{scroll-padding-top:26px}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.92 system-ui,'PingFang SC','Microsoft YaHei',sans-serif}a{color:var(--teal);text-decoration-thickness:1px;text-underline-offset:4px}button{cursor:pointer}button,a{touch-action:manipulation}button:focus-visible,a:focus-visible,.scroll:focus-visible,pre:focus-visible{outline:3px solid #d36b36;outline-offset:3px}
.shell{max-width:1313px;display:grid;grid-template-columns:213px minmax(0,960px);gap:clamp(38px,5vw,76px);padding:0 32px;margin:0 auto}.rail{position:sticky;top:0;max-height:100vh;align-self:start;overflow:auto;padding:48px 12px 36px 0;scrollbar-width:thin}.home{display:flex;align-items:center;gap:10px;color:var(--ink);font-weight:850;font-size:18px;letter-spacing:.05em;text-decoration:none}.home svg{flex:none;width:32px;image-rendering:pixelated}.rail .sm{border-top:1px solid var(--sand);padding-top:21px;margin:28px 0 11px}.sm{font:700 11px/1.4 var(--mono);color:var(--teal);letter-spacing:.13em}.toc a{display:flex;align-items:center;gap:15px;padding:8px 0 8px 9px;font-size:14px;line-height:1.6;color:#3c4854;text-decoration:none;border-left:3px solid transparent}.toc b{font:600 12px var(--mono);color:#82775e}.toc a:hover,.toc a.now{color:var(--teal);background:#e8efe2}.toc a.now{border-left-color:var(--teal);font-weight:800}.toc a.now b{color:var(--teal)}.links{border-top:1px solid var(--sand);margin:22px 0 0;padding:18px 0 4px;display:flex;flex-direction:column;gap:9px;align-items:flex-start}.links button,.links a,.action{font-family:inherit;font-size:14px;font-weight:650;line-height:1.6;color:var(--teal);text-decoration:none;background:none;border:0;padding:4px 0}.links button:hover,.links a:hover,.action:hover{text-decoration:underline}.links .primary{color:#fffef1;background:var(--teal);padding:9px 15px;border-radius:5px;margin-bottom:3px}.hatch{height:9px;width:100%;background:repeating-linear-gradient(120deg,#dd7357 0 9px,transparent 9px 16px,#429688 16px 25px,transparent 25px 32px)}
main{min-width:0;padding:52px 0 80px}article{overflow-wrap:anywhere}h1,h2,h3{line-height:1.32;text-wrap:pretty}h1,h2{font-family:'Songti SC','STSong','Source Han Serif SC',serif;letter-spacing:.025em}h1{font-size:clamp(42px,4.1vw,61px);margin:10px 0 13px;color:var(--ink)}h1+p{font-size:17px;line-height:1.83;max-width:50em;margin:0 0 24px}h2{font-size:clamp(26px,2.25vw,35px);padding-top:30px;border-top:1px solid var(--sand);margin:67px 0 25px;display:flex;align-items:baseline;gap:.55em;scroll-margin-top:5px}h2 span{white-space:nowrap;flex:none;font:700 .69em var(--mono);color:var(--red)}h3{margin:37px 0 15px;font-size:21px;color:var(--teal)}p,ul,ol{margin:14px 0 20px}p,li{max-width:53em}ul,ol{padding-left:1.6em}li{padding-left:.22em;margin:.58em 0}li::marker{font-weight:750;color:var(--red)}strong{font-weight:760}blockquote,.note{background:#eef2e4;color:#304946;padding:14px 20px;margin:20px 0;border-left:4px solid #499885}blockquote p{margin:0}p.note{max-width:none}figure{margin:20px 0 10px}figure img{display:block;max-width:100%;height:auto;image-rendering:pixelated}p.caption{max-width:100%;font-size:14px;margin:15px 0 25px;color:var(--muted);line-height:1.8}#demo{scroll-margin-top:16px}
.scroll{overflow:auto;margin:21px 0 28px;border:1px solid var(--sand);scrollbar-width:thin}table{border-collapse:collapse;text-align:left;width:100%;min-width:525px;line-height:1.75;font-size:15px}th,td{padding:12px 15px;vertical-align:top;border-bottom:1px solid #e3dbc5}th{color:var(--paper);background:#28394b;padding-block:10px;white-space:nowrap}td+td{border-left:1px solid #e9e1cb}tr:last-child td{border-bottom:0}td:first-child{font-weight:650;min-width:7em;color:#31455a}tr:nth-child(even){background:#faf3e3}code{font:500 .89em/1.72 var(--mono);color:#7a3829;background:#f2e9d5;padding:2px 5px;border-radius:3px}code.hex{white-space:nowrap;display:flex;align-items:center;gap:5px;background:none;color:var(--ink);padding:0;font-size:12px}.hex i{width:18px;height:18px;border:1px solid #0002;flex:none}table:has(.hex) td{padding-inline:8px}
.snippet{background:#192838;color:#fff7db;margin:21px 0 28px;border-radius:7px;overflow:hidden}.snippet>div{padding:8px 17px 8px 21px;display:flex;justify-content:space-between;align-items:center;background:#23384b;color:#9de3ca;font:650 12px var(--mono);letter-spacing:.09em}.snippet button{font:600 13px system-ui;color:#ffefca;padding:5px 11px;border:1px solid #65808e;border-radius:4px;background:transparent}.snippet button:hover{background:#365465}.snippet pre{margin:0;padding:17px 21px 22px;overflow:auto;tab-size:4;scrollbar-color:#59727f #192838;font:14px/1.8 var(--mono)}pre code{color:inherit;background:none;font:inherit;padding:0;overflow-wrap:normal}.brief pre{white-space:pre-wrap;font:15px/1.93 system-ui}.brief code{overflow-wrap:anywhere}.pressDemo{padding:20px;display:flex;align-items:center;flex-wrap:wrap;gap:18px;background:#f7eaca}.pressDemo span{font-size:14px;color:#655044}.tail{border-top:1px solid var(--sand);padding:26px 0;margin-top:38px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}.tail .links{border:none;padding:0;margin:0;flex-direction:row;align-items:center;flex-wrap:wrap;gap:18px}.bar{height:3px;background:#218476;position:fixed;left:0;top:0;z-index:10}.mobile{display:none}.notice{position:fixed;z-index:12;left:50%;bottom:18px;transform:translateX(-50%);background:#163e40;color:white;padding:10px 19px;border-radius:5px;max-width:93vw;font-size:14px;white-space:nowrap}.notice:empty{display:none}
.plate{display:block;position:relative;width:100%;padding:0;border:0;cursor:zoom-in;background:none}.plate::after{position:absolute;bottom:0;right:0;content:'＋';display:grid;place-items:center;width:25px;height:25px;line-height:1;background:#192838ba;color:white;font-size:19px}.zoom{border:0;padding:0;max-width:min(94vw,1600px);max-height:92dvh;background:#192838;color:var(--paper);box-shadow:0 10px 70px #1118}.zoom::backdrop{background:#101826c9}.zoom header{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:10px 16px;line-height:1.45;font-size:14px}.zoom button{border:1px solid #9ba79c;border-radius:4px;background:none;color:var(--paper);padding:5px 12px;white-space:nowrap;font:inherit}.zoom .pan{overflow:auto;max-height:70dvh;max-width:94vw}.zoom img{display:block;max-width:none;image-rendering:pixelated}.zoom header span{flex:auto}.zoom img:not([src]){display:none}body:has(dialog[open]){overflow:hidden}
@media(max-width:960px){.shell{display:block;max-width:830px;padding:0 22px}.rail{display:none}.mobile{display:flex;position:sticky;top:0;z-index:8;background:var(--paper);padding:11px 20px;border-bottom:1px solid var(--sand);justify-content:space-between;align-items:center;gap:8px}.home{font-size:16px;gap:7px}.home svg{width:26px}.mobile select{max-width:45vw;min-width:78px;font:650 13px system-ui;background:#f7eedb;padding:7px;border:1px solid #ccc3ad;color:var(--ink);border-radius:5px}main{padding-top:31px}html{scroll-padding-top:67px}.mobile .action{font-size:13px}h2{margin-top:50px;padding-top:22px}p,li{max-width:none}}
@media(max-width:550px){.mobile{padding-inline:12px}.home{font-size:14px}.mobile select{max-width:32vw}.shell{padding:0 16px}body{font-size:15.5px}main{padding-top:24px}.sm{font-size:10px;letter-spacing:.075em}h1{font-size:39px;margin-top:8px}h1+p{font-size:15px;margin-bottom:20px}h2{font-size:24px}h3{font-size:19px}th,td{padding:10px 11px}table{font-size:14px}.snippet pre{padding:14px;font-size:13px}.brief pre{font-size:14px}blockquote,.note{padding:12px 14px}p.caption{font-size:13px}.tail .links{gap:12px}#demo{margin-inline:-16px}.home svg{width:22px}.pressDemo{gap:8px}}
@media(max-width:355px){.home svg{display:none}.mobile{gap:4px}.mobile .action{font-size:12px}.home{font-size:13px}.mobile select{font-size:12px;padding:5px}.shell{padding:0 12px}#demo{margin-inline:-12px}}
@media print{.rail,.mobile,.hatch,.links,.notice,.bar,.lab .seq,.lab .tools,.snippet button,.pressDemo,.tail{display:none!important}.shell{display:block;padding:0}body{font-size:11pt;background:white}main{padding:0}h2,h3{break-after:avoid}figure,tr,.lab{break-inside:avoid}.scroll,pre,.snippet{overflow:visible!important}table{min-width:0;font-size:9pt}th,td{padding:5px!important}.snippet pre{white-space:pre-wrap;font-size:8pt}.snippet,.snippet>div,th{color:#172436;background:#edf1ef}.hex i{print-color-adjust:exact}}
</style></head><body id="top">
<div class="bar"></div><div class="hatch"></div>
${(()=>{
 const home = '<a href="#top" class="home"><svg viewBox="0 0 20 16" aria-hidden="true" shape-rendering="crispEdges"><path fill="#203144" d="M0 1H20V15H0z"/><path fill="#f7d58b" d="M1 2H19V14H1z"/><path fill="#fff3cc" d="M1 2H19L10 10z"/><path fill="none" stroke="#9c482d" d="M1 3L10 10 19 3"/><path fill="#d64429" d="M8 7h5v5H8z"/><path fill="#ffb642" d="M9 8h2v1H9z"/></svg>像素美术手册</a>';
 const links = '<div class="links"><button class="primary" data-copy="brief">复制 AI 任务书</button><button data-copy="md">复制全文 Markdown</button>'+download+'</div>';
 return '<div class="mobile">'+home+'<select aria-label="跳至章节"><option value="top">目录</option>'+titles.map((v,i)=>'<option value="s'+String(i+1).padStart(2,'0')+'">'+(i+1)+' · '+v+'</option>').join('')+'</select><button class="action" data-copy="brief">复制任务书</button></div><div class="shell"><aside class="rail">'+home+'<div class="sm">CONTENTS &nbsp; / &nbsp; 目录</div><nav class="toc">'+nav+'</nav>'+links+'</aside><main><div class="sm">PIXEL ART &nbsp; / &nbsp; FIELD NOTES &nbsp; + &nbsp; 交互图解</div><article>'+article+'</article><footer class="tail">'+links+'<a href="#top" class="action">回到开头 ↑</a></footer></main></div>';
})()}
<div class="notice" role="status"></div>
<dialog aria-label="插图原尺寸查看" class="zoom"><header><span></span><button type="button" autofocus>关闭</button></header><div class="pan" tabindex="0"><img alt=""></div></dialog>
<script>
const full=${quote(md)}, brief=${quote(prompt)};
const zoom=document.querySelector('.zoom'), big=zoom.querySelector('img');
zoom.querySelector('button').onclick=()=>zoom.close();
zoom.onclick=e=>{if(e.target===zoom)zoom.close()};
for(const el of document.querySelectorAll('.plate')) el.onclick=()=>{
 const img=el.querySelector('img');big.src=img.src;big.alt=img.alt;
 big.width=img.naturalWidth*(img.naturalWidth<1050 && innerWidth>1120 ? 2 : 1);
 zoom.querySelector('header span').textContent=img.alt+(big.width>innerWidth*.94?' · 可横向滚动':'');
 zoom.showModal();zoom.querySelector('.pan').scrollTo(0,0);
};
const heads=[...document.querySelectorAll('h2')], toc=[...document.querySelectorAll('.toc a')];
const jump=document.querySelector('.mobile select'),bar=document.querySelector('.bar');
jump.onchange=()=>{location.hash=jump.value};
function update(){
 const i=heads.findLastIndex(h=>h.getBoundingClientRect().top<110);
 toc.forEach((a,j)=>a.classList.toggle('now',i===j));
 if(document.activeElement!==jump)jump.value=i<0?'top':heads[i].id;
 bar.style.width=(100*scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight))+'%';
}
addEventListener('scroll',update,{passive:true});addEventListener('resize',update);addEventListener('load',update);update();
let timer;const notice=document.querySelector('.notice');
function flash(msg){clearTimeout(timer);notice.textContent=msg;timer=setTimeout(()=>notice.textContent='',2100)}
async function copy(value){
 try{await navigator.clipboard.writeText(value);return true}catch{}
 const t=document.createElement('textarea');t.value=value;t.style='position:fixed;top:0;left:-100vw';document.body.append(t);t.select();
 try{return document.execCommand('copy')}catch{return false}finally{t.remove()}
}
document.addEventListener('click',async e=>{
 const btn=e.target.closest('[data-copy]'); if(!btn)return;
 const k=btn.dataset.copy,v=k==='md'?full:k==='brief'?brief:btn.closest('.snippet').querySelector('code').textContent;
 if(await copy(v)) flash(k==='md'?'已复制手册全文':k==='brief'?'已复制 AI 任务书':'已复制');
 else {const a=document.createElement('a');a.href='data:text/plain;charset=utf-8,'+encodeURIComponent(v);a.download=k==='md'?'README.md':'excerpt.txt';a.click();flash('无法写入剪贴板，已改为下载文本')}
});
document.querySelector('.pressDemo .tile').onclick=function(){this.disabled=true;this.textContent='已交付 ✓';this.nextElementSibling.textContent='已禁用，文字和颜色一起改变。';setTimeout(()=>{this.disabled=false;this.textContent='交付包裹';this.nextElementSibling.textContent='按下按钮，观察下沿的厚度。'},1800)};
</script></body></html>`;
writeFileSync(local('reader.html'), html);
console.log(`reader.html · ${Buffer.byteLength(html)} bytes`);
writeFileSync(local('index.html'), html);
