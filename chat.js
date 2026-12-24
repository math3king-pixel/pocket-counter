// 로토무(AI 상담) 창 (index.html, party.html 공용). server.py나 api/chat.py가 답한다. 방문자가 자기 제미나이 키를 넣으면 브라우저가 구글로 바로 묻는다.
(()=>{
// 로토무 케이스 그림: 화면(336×H)을 감싼다. 뒤(몸통·발)와 앞(얼굴)으로 나눈다
const shell=H=>{const o='stroke="#2b1416" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"',
  B=`M-15 112C-18 86-36 66-60 40Q-71 27-56 17C-22-9 18-42 66-54Q100-61 128-61C131-90 138-114 147-131Q155-143 163-130C178-106 194-84 207-61Q238-61 270-54C318-42 358-9 392 17Q407 27 396 40C372 66 354 86 351 112L351 ${H-18}Q351 ${H+21} 310 ${H+21}L26 ${H+21}Q-15 ${H+21}-15 ${H-18}Z`,
  solid=(d,id)=>`<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="url(#rG)"/><g clip-path="url(#${id})" fill="none" filter="url(#rB)"><path d="${d}" stroke="#7c1a1c" stroke-opacity=".6" stroke-width="20" transform="translate(-5 -5)"/><path d="${d}" stroke="#ffc1ad" stroke-opacity=".75" stroke-width="9" transform="translate(5 6)"/></g><path d="${d}" fill="none" ${o}/>`;
  return `<svg class="rc" viewBox="0 0 336 ${H}" aria-hidden="true"><defs><linearGradient id="rG" gradientUnits="userSpaceOnUse" x1="-60" y1="-100" x2="400" y2="${H}"><stop offset="0" stop-color="#ee7265"/><stop offset=".5" stop-color="#dc5148"/><stop offset="1" stop-color="#c23c38"/></linearGradient><filter id="rB" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter></defs>
<g fill="#b33533" ${o}><ellipse cx="112" cy="${H+22}" rx="27" ry="16" transform="rotate(-8 112 ${H+22})"/><ellipse cx="224" cy="${H+22}" rx="27" ry="16" transform="rotate(8 224 ${H+22})"/></g>
${solid(B,"rC")}<g fill="#2b1416"><circle cx="-31" cy="24" r="4.5"/><circle cx="-14" cy="9" r="4.5"/><circle cx="367" cy="24" r="4.5"/><circle cx="350" cy="9" r="4.5"/></g></svg>`};
const face=`<svg class="rf" viewBox="0 0 176 100" aria-hidden="true">
<path d="M42 50a46 44 0 0 1 92 0z" fill="#221e21" stroke="#2b1416" stroke-width="4"/><path d="M42 50a46 44 0 0 0 92 0Q88 36 42 50z" fill="#86d0f5" stroke="#2b1416" stroke-width="4" stroke-linejoin="round"/>
<path d="M65 66Q88 76 111 66Q107 87 88 87Q69 87 65 66z" fill="#fff" stroke="#2b1416" stroke-width="3.4" stroke-linejoin="round"/><path d="M80 71.5l1 14.5M96 71.5l-1 14.5" stroke="#2b1416" stroke-width="2.4"/>
<g class="ey"><g transform="rotate(-17 38 44)"><ellipse cx="38" cy="44" rx="28" ry="35" fill="#fff" stroke="#2b1416" stroke-width="4.5"/><ellipse cx="41" cy="45" rx="13" ry="19" fill="#3563b5" stroke="#2b1416" stroke-width="3"/><path d="M11 45h14" stroke="#2b1416" stroke-width="3.5"/></g><g transform="rotate(17 138 44)"><ellipse cx="138" cy="44" rx="28" ry="35" fill="#fff" stroke="#2b1416" stroke-width="4.5"/><ellipse cx="135" cy="45" rx="13" ry="19" fill="#3563b5" stroke="#2b1416" stroke-width="3"/><path d="M151 45h14" stroke="#2b1416" stroke-width="3.5"/></g></g></svg>`;
const css=`.ai-b{position:fixed;right:16px;bottom:14px;z-index:40;border:0;background:none;padding:0;width:112px;cursor:pointer;color:var(--ink);display:grid;justify-items:center;animation:ro-f 3.2s ease-in-out infinite}
.ai-b img{width:112px;height:auto;display:block;filter:drop-shadow(0 6px 8px rgba(30,10,10,.3));transition:transform .2s}.ai-b:hover img{transform:rotate(-6deg) scale(1.05)}
.ai-b span{margin-top:-10px;position:relative;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:3px 13px;font-weight:700;font-size:13px;box-shadow:0 3px 10px rgba(20,25,40,.16)}
.ai{--p:#fff;--w:#f3f4f8;--i:#15181f;--g:#6d7380;--b:#fff;--l:#e3e5ec;position:fixed;right:88px;bottom:52px;z-index:41;width:286px;height:min(430px,calc(100dvh - 210px));color:var(--i);font-size:14px;line-height:1.55;animation:ai-up .42s cubic-bezier(.2,1.1,.4,1)}
:root[data-theme="dark"] .ai{--p:#1b1d24;--w:#0f1015;--i:#f1f2f6;--g:#9aa0ae;--b:#272a33;--l:#2a2d37}
.rc{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible;pointer-events:none;filter:drop-shadow(0 16px 22px rgba(10,14,30,.4))}.rf{position:absolute;left:50%;top:-44px;width:143px;margin-left:-71.5px;pointer-events:none;overflow:visible}
.ey{transform-origin:88px 44px;animation:ro-b 4.6s infinite}.think .rf{animation:ro-l .28s ease-in-out infinite alternate}
.ai-c{position:absolute;inset:0;display:flex;flex-direction:column;border:5px solid #17131a;border-radius:34px;background:var(--w);overflow:hidden}
.ai[hidden],.ai-b[hidden]{display:none}
.ai-s{position:relative;flex:none;display:flex;justify-content:space-between;align-items:center;height:36px;padding:2px 15px 0 17px;font-weight:700;font-size:14px;background:var(--p);}.ai-s svg{width:58px}
.ai header{flex:none;display:flex;align-items:center;gap:8px;padding:2px 8px 8px 2px;background:var(--p);border-bottom:1px solid var(--l)}
.ai header button{border:0;background:none;color:#d9363c;cursor:pointer;font:inherit;font-size:14px;font-weight:600;height:40px;padding:0 6px;white-space:nowrap;border-radius:10px}:root[data-theme="dark"] .ai header button{color:#ff7a7e}.ai header button svg{width:26px;display:block}
.ai-f{width:36px;height:36px;border-radius:50%;flex:none}.ai header div{flex:1;min-width:0;line-height:1.3}.ai header b{display:block;font-size:15.5px}.ai header small{color:var(--g);font-size:11.5px}
.ai-l{flex:1;min-height:0;overflow-y:auto;scrollbar-width:none;padding:12px 10px;display:flex;flex-direction:column;gap:10px;overscroll-behavior:contain}.ai-l::-webkit-scrollbar{display:none}
.ai-m{position:relative;max-width:80%;padding:9px 14px;border-radius:20px 20px 20px 6px;background:var(--b);align-self:flex-start;margin-left:38px;overflow-wrap:anywhere;box-shadow:0 1px 2px rgba(20,25,40,.08);animation:ai-pop .3s cubic-bezier(.2,1.3,.4,1)}.ai-m.a::before{content:"";position:absolute;left:-38px;bottom:0;width:30px;height:30px;border-radius:50%;background:url(img/rotom-face.webp) center/cover}
.ai-m.u{align-self:flex-end;margin-left:0;background:#dc3a40;color:#fff;border-radius:20px 20px 6px 20px}
.ai-m p{margin:0 0 6px}.ai-m p:last-child,.ai-m ul:last-child{margin-bottom:0}.ai-m ul{margin:0 0 6px;padding-left:18px}
.ai-d{display:flex;gap:5px;padding:7px 2px}.ai-d i{width:8px;height:8px;border-radius:50%;background:var(--g);animation:ai-dot 1s infinite}.ai-d i:nth-child(2){animation-delay:.15s}.ai-d i:nth-child(3){animation-delay:.3s}
.ai-q{display:flex;flex-direction:column;align-items:flex-end;gap:7px;margin-top:auto}.ai-q button{border:1.5px solid #dc3a40;background:var(--p);border-radius:20px;padding:8px 15px;font:inherit;font-size:14px;font-weight:600;cursor:pointer;color:inherit;text-align:left}
.ai form{flex:none;display:flex;align-items:center;gap:8px;margin:0;padding:7px 9px 4px;background:var(--p);border-top:1px solid var(--l)}.ai textarea{flex:1;min-width:0;resize:none;height:42px;border:1px solid var(--l);border-radius:21px;padding:8px 16px;font:inherit;font-size:16px;line-height:1.5;background:var(--w);color:inherit;scrollbar-width:none}.ai textarea:focus{outline:2px solid #dc3a40;outline-offset:0}
.ai form button{flex:none;display:grid;place-items:center;width:42px;height:42px;padding:0;border:0;border-radius:50%;color:#fff;background:#dc3a40;cursor:pointer}.ai form button svg{width:23px}.ai form button:disabled{opacity:.45}
.ai-n{flex:none;margin:0;padding:2px 12px 16px;background:var(--p);color:var(--g);font-size:10.5px;line-height:1.35;text-align:center;position:relative}.ai-n::after{content:"";position:absolute;left:50%;bottom:7px;width:104px;height:4px;margin-left:-52px;border-radius:3px;background:var(--i)}
.ai-key{position:absolute;inset:0;display:flex;flex-direction:column;gap:11px;padding:48px 18px 18px;background:var(--p);overflow-y:auto}.ai-key[hidden]{display:none}.ai-key b{font-size:17px}.ai-key p{margin:0;font-size:13px;line-height:1.5}.ai-key a{color:#d9363c;font-weight:700}:root[data-theme="dark"] .ai-key a{color:#ff7a7e}
.ai-key input{width:100%;box-sizing:border-box;height:44px;border:1px solid var(--l);border-radius:14px;padding:0 13px;font:inherit;font-size:16px;background:var(--w);color:inherit}.ai-key input:focus{outline:2px solid #dc3a40}
.ai-key div{display:flex;gap:8px}.ai-key button,.ai-m button{min-height:42px;border:1.5px solid #dc3a40;border-radius:21px;padding:0 15px;background:none;color:inherit;font:inherit;font-size:14px;font-weight:700;cursor:pointer}.ai-key button[data-x=save]{flex:1;background:#dc3a40;color:#fff}.ai-key button[hidden]{display:none}
@keyframes ro-b{0%,94%,100%{transform:none}97%{transform:scaleY(.08)}}@keyframes ro-l{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}@keyframes ro-f{50%{transform:translateY(-6px)}}@keyframes ai-up{from{transform:translateY(60px);opacity:0}}@keyframes ai-pop{from{transform:scale(.85);opacity:0}}@keyframes ai-dot{30%{transform:translateY(-5px)}60%{transform:none}}
@media (max-width:700px){.ai{inset:0;width:auto;height:100dvh}.ai-c{border:0;border-radius:0}.rc,.rf,.ai-s,.ai-n::after{display:none}.ai header{padding-top:10px}.ai-n{padding-bottom:8px}.ai-b,.ai-b img{width:92px}}
@media (prefers-reduced-motion:reduce){.ai-b,.ai,.ai-m,.ai-d i,.ey,.think .rf{animation:none}}`;
document.head.append(Object.assign(document.createElement("style"),{textContent:css}));
const wrap=document.createElement("div"),pic='src="img/rotom.webp" width="480" height="380" alt=""'; // 사용자가 준 로토무 도감 그림
wrap.innerHTML=`<button class="ai-b" type="button" aria-label="로토무에게 물어보기"><img ${pic}><span>로토무</span></button><section class="ai" role="dialog" aria-label="로토무" hidden><div class="ai-k"></div><div class="ai-c"><div class="ai-s" aria-hidden="true"><span></span><svg viewBox="0 0 66 14" fill="currentColor" aria-hidden="true"><path d="M0 10h3v4H0zM5 7h3v7H5zM10 4h3v10h-3zM15 0h3v14h-3z"/><path d="M31 13.5l2.6-3.1a4 4 0 0 0-5.2 0zM25.9 7.4a8 8 0 0 1 10.2 0l1.7-2a10.6 10.6 0 0 0-13.6 0zM22.6 3.5a13 13 0 0 1 16.8 0L41 1.6a15.6 15.6 0 0 0-20 0z"/><rect x="44.6" y=".6" width="18" height="12.8" rx="3.6" fill="none" stroke="currentColor" stroke-width="1.2" opacity=".5"/><rect x="46.6" y="2.6" width="12" height="8.8" rx="2"/><path d="M64 4.6c1.6.6 1.6 4.2 0 4.8z" opacity=".5"/></svg></div><header><button type="button" data-x="close" aria-label="닫기"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><img class="ai-f" src="img/rotom-face.webp" alt=""><div><b>로토무</b><small>AI 배틀 도우미</small></div><button type="button" data-x="key">내 키</button><button type="button" data-x="new">새 대화</button></header><div class="ai-l" aria-live="polite"></div><form><textarea maxlength="600" aria-label="질문" placeholder="메시지 보내기"></textarea><button aria-label="보내기"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5.5 11.5 12 5l6.5 6.5"/></svg></button></form><p class="ai-n">로토무는 AI라서 틀릴 수 있어요. 질문은 외부 AI로 전송되고 서비스 개선에 쓰일 수 있으니 개인정보는 쓰지 마세요.</p><div class="ai-key" role="group" aria-label="내 API 키" hidden><b>내 제미나이 키로 쓰기</b><p>안 넣어도 로토무를 쓸 수 있어요. 사이트의 무료 한도가 다 찼을 때 내 키를 넣으면 내 한도로 이어서 쓸 수 있어요.</p><input type="password" autocomplete="off" spellcheck="false" aria-label="제미나이 API 키" placeholder="API 키 붙여넣기"><p class="ai-ks" role="status"></p><div><button type="button" data-x="save">저장</button><button type="button" data-x="del">지우기</button><button type="button" data-x="back">닫기</button></div><p>키는 이 탭에만 두고 구글로만 보내요. 우리 서버로는 보내지 않고, 탭을 닫으면 지워져요. 결제가 연결된 키는 요금이 나올 수 있어요.</p><p><a href="https://aistudio.google.com/api-keys" target="_blank" rel="noopener">구글에서 키 만들기</a></p></div></div>${face}</section>`;
document.body.append(wrap);
const q=s=>wrap.querySelector(s),btn=q(".ai-b"),box=q(".ai"),list=q(".ai-l"),ta=q("textarea"),send=q("form button"),party=/party\.html$/.test(location.pathname);
let hist=[],ctl=null,key="";try{key=sessionStorage.getItem("gemini-key")||""}catch{}
const kp=q(".ai-key"),ki=kp.querySelector("input"),ks=q(".ai-ks"),small=q("header small");
const mark=()=>{small.textContent=key?"내 키 사용 중":"AI 배틀 도우미";q('[data-x="del"]').hidden=!key};mark();
const setKey=v=>{key=v;try{v?sessionStorage.setItem("gemini-key",v):sessionStorage.removeItem("gemini-key")}catch{}mark()};
const openKey=()=>{ki.value="";ks.textContent=key?"지금 내 키를 쓰고 있어요.":"";kp.hidden=false;ki.focus()};
// 자기 키로 묻기: 우리 서버에서는 질문에 맞는 자료만 받고, 키는 구글에만 보낸다
async function* mine(sig){
  const r=await fetch("api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({own:true,history:hist.slice(-9),...ctx()}),signal:sig});
  if(!r.ok){yield {err:"지금은 답할 수 없어. 조금 뒤에 다시 물어봐 로토!"};return}
  let full=false,wait=8e3;
  for(const {model,body} of await r.json()){
    const tm=new AbortController(),off=()=>tm.abort(),T=setTimeout(off,wait);wait=2e4;sig.addEventListener("abort",off);let g;
    try{g=await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:streamGenerateContent?alt=sse`,{method:"POST",headers:{"Content-Type":"application/json","x-goog-api-key":key},body:JSON.stringify(body),signal:tm.signal,referrerPolicy:"no-referrer"})}catch(e){if(sig.aborted)throw e;continue}finally{clearTimeout(T)}
    if(!g.ok){const t=await g.text();if(g.status===401||g.status===403||/API_KEY_INVALID|API key/i.test(t)){yield {err:"그 키로는 답을 받을 수 없어. 키를 다시 확인해 줘 로토!",key:1};return}full=full||g.status===429;continue}
    const rd=g.body.pipeThrough(new TextDecoderStream()).getReader();let buf="",got=false,fin="";
    for(;;){const {value,done}=await rd.read();if(done)break;buf+=value;const L=buf.split("\n");buf=L.pop();
      for(const l of L){if(!l.startsWith("data:"))continue;const c=JSON.parse(l.slice(5)).candidates?.[0];fin=c?.finishReason||fin;for(const p of c?.content?.parts||[])if(p.text&&!p.thought){got=true;yield {t:p.text}}}}
    if(got&&(fin==="STOP"||fin==="MAX_TOKENS"))return;yield {reset:1};
  }
  yield {err:full?"내 키의 한도도 다 찼어. 조금 뒤에 다시 물어봐 로토!":"지금은 답할 수 없어. 조금 뒤에 다시 물어봐 로토!"};
}
const dots='<div class="ai-d" role="img" aria-label="찾아보는 중"><i></i><i></i><i></i></div>',tick=()=>{q(".ai-s span").textContent=new Date().toLocaleTimeString("ko-KR",{hour:"numeric",minute:"2-digit",hour12:false})};tick();setInterval(tick,1e4);
const esc=s=>s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
// 말투: AI는 반말로 답하고, 문단 끝의 "로토!"는 여기서 붙인다(그래야 어떤 모델이 답해도 빠지지 않는다). 목록 줄에는 붙이지 않는다
const roto=(s,end)=>{const L=s.trimEnd().split("\n"),n=L.length-(end?0:1);for(let i=0;i<n;i++)if(!/^\s*([-*•]|\d+\.)\s/.test(L[i]))L[i]=L[i].replace(/([가-힣)])(\*\*)?[.!~]+(\*\*)?\s*$/,"$1$2$3 로토!");s=L.join("\n");return end&&!/로토!(\*\*)?$/.test(s)?s+(/[야어아해돼지봐줘](\*\*)?$/.test(s)?" 로토!":"\n\n더 궁금하면 또 물어봐 로토!"):s};
const md=s=>{let o="",ul=false;for(const l of esc(s).split("\n")){const b=/^\s*(?:[-*•]|\d+\.)\s+(.*)/.exec(l),t=(b?b[1]:l.replace(/^#+\s*/,"")).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>");if(b&&!ul){o+="<ul>";ul=true}if(!b&&ul){o+="</ul>";ul=false}o+=b?`<li>${t}</li>`:t.trim()?`<p>${t}</p>`:""}return o+(ul?"</ul>":"")};
// 지금 화면의 정보(파티 또는 보고 있는 포켓몬)를 함께 보낸다
function ctx(){
  if(party){const o=typeof res!=="undefined"&&res?res.rank[sel]:null;return {me:P.me,foe:P.foe,pick:o?[o.lead,...o.back]:[],plan:o?[...document.querySelectorAll("#out .row")].map(x=>x.innerText.replace(/\s+/g," ")).join("\n")+"\n승리 플랜: "+document.querySelector("#out .plan").innerText:""}}
  const m=/^#p(\d+)$/.exec(location.hash);return {cur:m?+m[1]:null};
}
function bubble(c,h){const d=document.createElement("div");d.className="ai-m "+c;d.innerHTML=h;list.append(d);list.scrollTop=1e9;return d}
function intro(){
  list.innerHTML="";const c=ctx(),full=party&&c.me.length&&c.foe.length,k=c.cur&&typeof R!=="undefined"&&R[c.cur]?R[c.cur].k:"";
  bubble("a",full?"<p>두 파티 다 봤어. 뭐든 물어봐 로토!</p>":party?"<p>나는 로토무야. 양쪽 파티를 넣고 물어보면 거기에 맞춰 알려줄게 로토!</p>":"<p>나는 로토무야. 카운터, 기술, 선출 뭐든 물어봐 로토!</p>");
  const L=full?["누구를 선출하는 게 좋아? 이유도 알려줘","선봉끼리 만나면 첫 턴에 뭘 해야 해?","상대에서 제일 위험한 포켓몬은 누구야?"]:party?["선출할 때 가장 먼저 봐야 할 건 뭐야?"]:[k?`${k} 상대할 때 뭘 조심해야 해?`:"마스카나는 어떻게 막아?",k?`${k} 카운터 중에 누가 제일 쓰기 쉬워?`:"하드 카운터가 뭐야?"];
  const d=document.createElement("div");d.className="ai-q";d.innerHTML=L.map(x=>`<button type="button">${esc(x)}</button>`).join("");list.append(d);
}
function stop(){const c=ctl;ctl=null;c?.abort();ctl=null;send.disabled=false;box.classList.remove("think")}
async function ask(t){
  t=t.trim();if(!t||ctl)return;
  q(".ai-q")?.remove();bubble("u",esc(t));hist.push({role:"user",text:t});ta.value="";send.disabled=true;box.classList.add("think");
  const b=bubble("a",dots),me=ctl=new AbortController();let txt="",err="",ask4=false;
  const show=end=>{const low=list.scrollHeight-list.scrollTop-list.clientHeight<60;b.innerHTML=(txt?md(roto(txt,end)):dots);if(low)list.scrollTop=1e9};
  const take=m=>{if(m.t)txt+=m.t;if(m.reset)txt="";if(m.err){err=m.err;ask4=!key||!!m.key}};
  try{
    if(key){for await(const m of mine(me.signal)){take(m);show()}}else{
    const r=await fetch("api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({history:hist.slice(-9),...ctx()}),signal:me.signal});
    if(r.status===429){err="질문이 많이 몰렸어. 조금 뒤에 다시 물어보거나, 네 키를 넣으면 바로 이어서 쓸 수 있어 로토!";ask4=true}
    else if(!r.ok)err="지금은 답할 수 없어. 조금 뒤에 다시 물어봐 로토!";
    else{const rd=r.body.pipeThrough(new TextDecoderStream()).getReader();let buf="";
      for(;;){const {value,done}=await rd.read();if(done)break;buf+=value;const L=buf.split("\n");buf=L.pop();
        for(const l of L){if(!l)continue;take(JSON.parse(l))}show()}}}
  }catch(e){if(me.signal.aborted)return;err="연결이 끊겼어. 인터넷을 확인하고 다시 물어봐 로토!";txt=""}
  if(err||!txt){hist.pop();b.innerHTML=`<p>${esc(err||"답을 못 받았어. 다시 물어봐 줘 로토!")}</p>${ask4?'<button type="button" data-x="key">내 키 넣기</button>':""}`;list.scrollTop=1e9;if(!ta.value)ta.value=t}else{show(true);hist.push({role:"ai",text:txt})}
  if(ctl===me)stop()
}
const fit=()=>{if(!box.hidden)q(".ai-k").innerHTML=shell(Math.round(box.clientHeight*336/box.clientWidth))};addEventListener("resize",fit);
btn.onclick=()=>{box.hidden=false;btn.hidden=true;fit();if(!hist.length)intro();ta.focus()};
box.addEventListener("click",e=>{const x=e.target.closest("[data-x]")?.dataset.x,c=e.target.closest(".ai-q button");
  if(x==="close"){box.hidden=true;btn.hidden=false;btn.focus()}else if(x==="new"){stop();hist=[];intro();ta.focus()}else if(x==="key")openKey();else if(x==="back"){kp.hidden=true;ta.focus()}else if(x==="del"){setKey("");openKey()}else if(x==="save")save();else if(c)ask(c.textContent)});
function save(){const v=ki.value.trim();if(!/^[\w.-]{20,200}$/.test(v)){ks.textContent="키 모양이 아니에요. 다시 복사해서 붙여넣어 주세요.";ki.focus();return}stop();setKey(v);ki.value="";kp.hidden=true;bubble("a","<p>네 키를 쓸게. 이제 물어봐 로토!</p>");ta.focus()}
ki.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();save()}});
box.addEventListener("keydown",e=>{if(e.key==="Escape"){box.hidden=true;btn.hidden=false;btn.focus()}});
ta.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey&&!e.isComposing){e.preventDefault();ask(ta.value)}});
q("form").addEventListener("submit",e=>{e.preventDefault();ask(ta.value)});
})();
