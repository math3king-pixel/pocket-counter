// 기술 상성 설명 (index.html, party.html 공용). 자료는 tech.py가 만든다.
const Tech=(()=>{
let T,B,Q,S,N,ready;
const load=()=>ready??=Promise.all([fetch("tech.json").then(r=>r.json()),fetch("match.bin").then(r=>r.arrayBuffer()),fetch("tech.bin").then(r=>r.arrayBuffer()),fetch("setup.json").then(r=>r.json())]).then(([t,b,q,s])=>{T=t.r;T.blade=t.blade;B=new Uint8Array(b);Q=new Uint8Array(q);S=s;N=Object.keys(s).length}).catch(e=>{ready=null;throw e});
const jo=(w,a,b)=>{const m=w.replace(/\([^)]*\)$/,""),c=m.charCodeAt(m.length-1);return c>=0xAC00&&c<=0xD7A3?((c-0xAC00)%28?a:b):b};
const w=(x,a,b)=>x+jo(x,a,b);
const ro=x=>{const c=x.charCodeAt(x.length-1);return x+(c>=0xAC00&&c<=0xD7A3&&![0,8].includes((c-0xAC00)%28)?"으로":"로")};
const POW=["수면가루","버섯포자","저리가루"],NAP=["수면가루","버섯포자","최면술"],BOOST=["칼춤","용의춤","나쁜음모","명상","나비춤","벌크업","철벽","껍질깨기","똬리틀기","저주","코스믹파워","고속이동","배북","망각술","코튼가드","기어체인지","녹기"];
/* i가 j를 상대할 때 알아 둘 것. [{k:"warn"|"tip", p:중요도, t:문장}] */
function notes(i,j,max=3){
  if(!T||i===j||!T[i]||!T[j])return [];
  const me=T[i],yo=T[j],o=[],c=(i-1)*N+j-1,r=(j-1)*N+i-1,add=(k,p,t)=>o.push({k,p,t});
  const d=B[2*N*N+c],back=B[2*N*N+r],mi=B[3*N*N+c],mb=B[3*N*N+r],my=mi===255?"":me.m[mi],his=mb===255?"":yo.m[mb],lo=Q[c],f=Q[N*N+c],fb=Q[N*N+r],vr=f>>4?yo.v[(f>>4)-1]:null;
  const has=(p,n)=>(p.s.find(x=>x[0]===n)||[0,0])[1],item=(p,n)=>(p.i.find(x=>x[0]===n)||[0,0])[1],ab=(p,...n)=>n.find(x=>p.a.includes(x));
  const A=me.k,Y=yo.k,fast=S[i].v-S[j].v,fin=(p,...n)=>n.find(x=>p.a2.includes(x)),mold=fin(me,"틀깨기"),pc=v=>v>=255?"255% 이상":`약 ${v}%`;
  const sash=item(yo,"기합의띠"),sturdy=fin(yo,"옹골참")&&!mold,skin=fin(yo,"탈")&&!mold,multi=f&4;
  const guard=(sash>=15||sturdy||skin)&&!multi,sure=lo>=108&&!guard;                      // 어떤 형태든 한 번에 쓰러뜨림
  const locked=me.bulk?" 다만 돌격조끼를 들면 변화기술을 쓸 수 없습니다.":me.ch?" 다만 구애 도구를 들면 그 기술에 묶입니다.":"";
  const prank=ab(yo,"짓궂은마음")&&me.dk;
  // 1. 한 번에 쓰러지는가
  if(d>=100&&lo<100&&vr)add("warn",80,`${w(Y,"이","가")} ${vr[0]}(${vr[1]}%)이면 ${w(my,"이","가")} ${pc(lo)}라 한 번에 쓰러지지 않습니다.`);
  else if(d>=100&&d<108&&!guard)add("warn",55,`${w(my,"은","는")} 평균 ${d}%라 피해가 낮게 나오면 ${w(Y,"이","가")} 버팁니다.`);
  // 2. 기합의띠·옹골참으로 버틴 뒤의 역전
  const blade=T.blade.r===i,bk=blade?T.blade.d[j-1][0]:back,bm=blade&&T.blade.d[j-1][1]!==255?yo.m[T.blade.d[j-1][1]]:his,first=fast<0?back:0;
  if(d>=100&&!multi&&(sash>=15||sturdy)&&my){
    const how=sash>=15?`기합의띠(${sash}%)`:"특성 옹골참",dead=bm&&(first<100?first+bk>=100:false),pr=f&8&&S[i].pr[0],hp=fb&8&&S[j].pr[0];
    let t=`${ro(my)} 쓰러뜨릴 것 같아도 ${w(Y,"은","는")} ${how}${sash>=15?"로":"으로"} 한 번 버팁니다.`;
    if(dead)t+=blade?` 공격한 킬가르도는 블레이드폼이라 방어가 낮아져서, 이어지는 ${bm}(${pc(bk)})에 오히려 내가 쓰러집니다.`:first?` 먼저 ${his}(${pc(back)})를 맞은 상태라 한 번 더 맞으면 오히려 내가 쓰러집니다.`:` 이어지는 ${bm}(${pc(bk)})에 오히려 내가 쓰러집니다.`;
    if(blade&&dead&&has(me,"킹실드"))t+=` 킹실드(${has(me,"킹실드")}%)로 방패폼으로 돌아간 뒤 마무리하세요.`;
    else if(pr)t+=` HP가 1 남으면 선공기 ${ro(pr[0])} 마무리하세요.`;
    if(pr&&hp&&fast<0&&dead)t+=` 단, 상대도 선공기 ${w(hp[0],"이","가")} 있고 더 빠릅니다.`;
    add("warn",dead?95:60,t);
  }else if(multi&&lo>=100&&(sash>=15||sturdy))add("tip",50,`${w(my,"은","는")} 여러 번 때려서 ${sash>=15?"기합의띠":"옹골참"}를 뚫습니다.`.replace("옹골참를","옹골참을"));
  if(blade&&bk>=100&&back<100&&!(d>=100&&sash>=15))add("warn",85,`방패폼으로는 ${his}(${pc(back)})를 한 번 버티지만, 공격해서 블레이드폼이 된 뒤에 맞으면 ${bm}(${pc(bk)})에 쓰러집니다.${has(me,"킹실드")?" 킹실드로 방패폼으로 돌아갈 턴을 계산하세요.":""}`);
  if(T.blade.r===j&&lo<100&&my)add("tip",60,`킬가르도는 공격한 뒤 블레이드폼일 때 방어가 낮습니다. 킹실드(${has(yo,"킹실드")}%)로 방패폼에 돌아가기 전에 때리세요.`);
  if(mold&&my&&fin(yo,"탈"))add("tip",62,"특성 틀깨기라 탈을 무시합니다. 탈을 벗길 필요 없이 바로 공격하세요.");
  else if(skin&&my&&!multi&&A==="갸라도스")add("tip",62,"메가진화하면 특성이 틀깨기가 되어 탈을 무시합니다. 메가진화하면서 공격하세요. 메가진화하지 않으면 탈이 첫 공격을 막습니다.");
  else if(skin&&my&&!multi)add("warn",58,`특성 탈이 첫 공격을 막습니다. ${has(yo,"칼춤")>=15?`그 틈에 칼춤(${has(yo,"칼춤")}%)을 쓸 수 있으니 `:""}연속기나 약한 기술로 먼저 벗기거나, 틀깨기 특성을 가진 포켓몬으로 공격하세요.`);
  // 3. 상태이상과 방해 기술
  if(!sure&&!prank){
    const cure=item(me,"리샘열매")||0,ways=[];
    const nap=NAP.map(n=>[n,has(yo,n)]).find(x=>x[1]>=15&&!(POW.includes(x[0])&&me.im.includes("가루")));
    const y=has(yo,"하품");
    if((y>=15||nap)&&!me.im.includes("잠듦")){
      if(me.mist&&me.g)ways.push(`미스트필드를 넣었다면 먼저 깔아서 막을 수 있습니다${has(me,"미스트필드")?`(${has(me,"미스트필드")}%)`:"(채용률 상위 10개 밖의 기술)"}.${locked}`);
      else if(has(me,"도발")>=5&&!yo.im.includes("도발"))ways.push(`도발(${has(me,"도발")}%)로 막을 수 있습니다.${locked}`);
      else if(has(me,"대타출동")>=5)ways.push(`대타출동(${has(me,"대타출동")}%) 뒤에 있으면 걸리지 않습니다.`);
      if(cure)ways.push(`리샘열매(${cure}%)가 있으면 한 번은 깹니다.`);
      const pv=S[i].pv[0];if(!ways.length&&pv&&y>=15)ways.push(`${ro(pv[0])} 빠져나오면 졸음이 풀립니다.`);
      const why=lo<100?`${my?`${ro(my)}는 ${lo===d?pc(d):`약 ${lo}~${Math.min(d,255)}%`}라 `:""}한 번에 못 쓰러뜨리니`:"한 번 버티면";
      add("warn",90,y>=15?`${why} 하품(${y}%)에 걸리기 쉽습니다. 다음 턴 끝에 잠들고, 교체하면 풀립니다.${ways.length?" "+ways.join(" "):" 잠들기 전에 뺄 동료를 정해 두세요."}`:`${nap[0]}(${nap[1]}%)에 잠들면 그대로 당할 수 있습니다.${ways.length?" "+ways.join(" "):""}`);
    }
    const wis=has(yo,"도깨비불");if(wis>=15&&me.ph&&!me.im.includes("화상"))add("warn",72,`도깨비불(${wis}%)에 걸리면 물리 공격이 절반이 됩니다.${me.mist&&me.g?" 미스트필드로 막을 수 있습니다.":""}`);
    const tx=has(yo,"맹독");if(tx>=20&&lo<70&&!me.im.includes("독"))add("warn",62,`맹독(${tx}%)에 걸리면 오래 버틸수록 손해입니다. 길게 끌지 마세요.`);
    const pa=has(yo,"전기자석파");if(pa>=20&&!me.im.includes("마비"))add("warn",fast>0?66:45,`전기자석파(${pa}%)에 마비되면 스피드가 절반이 됩니다${fast>0?". 먼저 움직이는 장점이 사라집니다":""}.`);
    const sd=has(yo,"씨뿌리기");if(sd>=20&&!me.im.includes("씨")&&lo<100)add("warn",60,`씨뿌리기(${sd}%)를 맞으면 매 턴 체력을 빼앗깁니다. 교체하면 풀립니다.`);
  }
  // 4. 도발·앙코르
  const pas=yo.s.filter(x=>x[1]>=30&&!/^(방어|판별|킹실드|니들가드|토치카)$/.test(x[0])),sum=pas.reduce((a,x)=>a+x[1],0),mt=has(me,"도발");
  if(mt>=5&&sum>=100&&!yo.im.includes("도발")&&!(ab(me,"짓궂은마음")&&yo.dk)&&d<150){
    const names=pas.slice(0,3).map(x=>x[0]).join("·");
    add("tip",back<35?92:64,`도발(${mt}%)을 넣었다면 ${Y}의 ${w(names,"을","를")} 막습니다. ${back===0?"자주 쓰는 공격도 나에게 통하지 않으니 상대는 교체할 수밖에 없습니다.":back<35?`남는 공격도 ${his} ${pc(back)} 정도라 상대는 빼기 쉽습니다.`:`남는 공격 ${his}(${pc(back)})만 조심하면 됩니다.`}${fast<0?" 상대가 더 빠르면 한 번은 먼저 쓸 수 있습니다.":""}${me.bulk||me.ch?locked:""}`);
  }
  const mine=me.s.filter(x=>x[1]>=30&&!/^(방어|판별|킹실드|니들가드|토치카)$/.test(x[0])),ms=mine.reduce((a,x)=>a+x[1],0),ht=has(yo,"도발"),he=has(yo,"앙코르");
  if(!sure&&!prank&&ht>=15&&ms>=100&&!me.im.includes("도발"))add("warn",back<35?70:76,`도발(${ht}%)을 맞으면 ${w(mine.slice(0,3).map(x=>x[0]).join("·"),"을","를")} 못 씁니다.${d<35?" 때릴 기술도 약하니 바로 교체를 생각하세요.":""}`);
  if(!sure&&!prank&&he>=15&&mine[0]&&!me.im.includes("앙코르"))add("warn",68,`${w(mine[0][0],"을","를")} 쓴 다음 앙코르(${he}%)를 맞으면 그 기술만 반복하게 됩니다.`);
  // 5. 특성·도구
  const sb=me.s.find(x=>BOOST.includes(x[0])&&x[1]>=25);
  if(sb&&fin(yo,"천진"))add("warn",74,`특성 천진은 내 능력 상승을 무시합니다. ${w(sb[0],"은","는")} 의미가 없습니다.`);
  const up=ab(yo,"오기","승기");if(ab(me,"위협")&&up)add("warn",78,`내가 나올 때 위협을 걸면 상대 특성 ${w(up,"이","가")} 발동해 오히려 공격이 크게 오릅니다.`.replace("공격이",up==="승기"?"특수공격이":"공격이"));
  const wp=item(yo,"약점보험");if(wp>=15&&f&1&&lo<100&&my)add("warn",82,`${ro(my)} 약점을 찌르고 한 번에 못 쓰러뜨리면 약점보험(${wp}%)이 발동해 공격·특수공격이 크게 오릅니다.`);
  const hl=item(yo,"울퉁불퉁멧"),rs=fin(yo,"까칠한피부","철가시");if(f&2&&my&&(hl>=18||rs))add("warn",lo<100?52:40,`${w(my,"은","는")} 직접 닿는 기술이라 때릴 때마다 ${rs?`특성 ${ro(rs)}`:`울퉁불퉁멧(${hl}%) 때문에`} 내 체력도 깎입니다.`);
  const db=has(yo,"길동무");if(db>=8&&d>=100)add("warn",56,`길동무(${db}%)를 쓴 턴에 쓰러뜨리면 나도 함께 쓰러집니다.`);
  const sc=item(yo,"구애스카프");if(sc>=12&&S[j].i!=="구애스카프"&&fast>0&&S[j].v*1.5>S[i].v&&back>=50)add("warn",70,`평소에는 내가 빠르지만, 상대가 구애스카프(${sc}%)면 먼저 ${his}(${pc(back)})를 맞습니다.`);
  const tr=has(yo,"트릭")||has(yo,"바꿔치기");if(tr>=15&&ms>=80&&!sure)add("warn",50,`트릭(${tr}%)으로 구애 도구를 떠넘기면 한 기술만 쓰게 됩니다.`.replace("트릭",has(yo,"트릭")?"트릭":"바꿔치기"));
  return o.sort((a,b)=>b.p-a.p).slice(0,max);
}
return {load,notes};
})();
