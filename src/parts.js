/* 공통 부품 */
const CN={f:'var(--dinc)',st:'75%'},mx=(...a)=>Object.assign({},...a),B=o=>mx(CN,{w:600},o||{});
const cut=(x,y,w,h,c)=>`M${x+c} ${y}H${x+w}V${y+h-c}L${x+w-c} ${y+h}H${x}V${y+c}Z`;
const plate=(x,y,w,h,c,fill,st)=>`<path d="${cut(x,y,w,h,c)}" fill="${fill}"${st?` stroke="${st}" stroke-width="2"`:''}/>`;
const screw=(x,y,c)=>`<circle cx="${x}" cy="${y}" r="7" fill="none" stroke="${c}" stroke-width="2"/><path d="M${x-4} ${y+4}l8 -8" stroke="${c}" stroke-width="2"/>`;
const hatch=(id,c,rot=45)=>`<defs><pattern id="${id}" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(${rot})"><rect width="9" height="18" fill="${c}"/></pattern></defs>`;
function hseg(s,x,y,w,h,k,o){
 const N=15,gap=o.gap||5,bw=(w-gap*(N-1))/N,sk=o.skew||0,g=s.el('g',{}),ps=[];
 for(let i=0;i<N;i++){const a=x+i*(bw+gap);ps.push(s.el('path',{d:`M${a+sk} ${y}h${bw}l${-sk} ${h}h${-bw}Z`},g))}
 s.live(g,'단계 게이지',()=>{const m=Math.round(pct(k)*N);ps.forEach((p,i)=>{p.setAttribute('fill',i<m?(o.tip&&i>=12?o.tip:o.c):o.bg);p.setAttribute('opacity',ANIM&&i===m-1?PULSE:1)})},[x,y,w+sk,h]);
}
function chev(s,x,y,w,h,k,o){
 const N=15,p=h/N,t=p-6,g=s.el('g',{}),ps=[];
 for(let i=0;i<N;i++){const b=y+h-i*p;ps.push(s.el('path',{d:`M${x} ${b}V${b-t}L${x+w/2} ${b-t-11}L${x+w} ${b-t}V${b}L${x+w/2} ${b-11}Z`},g))}
 s.live(g,'단계 게이지',()=>{const m=Math.round(pct(k)*N);ps.forEach((e,i)=>e.setAttribute('fill',i<m?(o.tip&&i>=12?o.tip:o.c):o.bg))},[x,y-11,w,h+11]);
}
/* 날씨: AIDA64용 내보내기에서는 끈다 */
const WX_ON=!(window.CFG&&window.CFG.weather===false);
const W={temp:null,code:null,day:true,text:'',sub:'',city:''};
const WTXT=c=>c<=1?'맑음':c===2?'구름 조금':c===3?'흐림':c<=48?'안개':c<=57?'이슬비':c<=67?'비':c<=77?'눈':c<=82?'소나기':c<=86?'눈':'뇌우';
function weather(s,x,cy,fg,mute,o){
 const KR={f:'"Malgun Gothic",sans-serif',w:700},g=s.el('g',{}),part=(t,h)=>{const e=s.el('g',{transform:t},g),c=s.el('g',{},e);c.innerHTML=h;e._in=c;return e};
 const base=`translate(${x+36} ${cy})`,rays=[0,45,90,135,180,225,270,315].map(a=>`<path d="M0 -24V-34" transform="rotate(${a})" stroke="${o.sun}" stroke-width="5" stroke-linecap="round"/>`).join('');
 const sun=`<circle r="16" fill="${o.sun}"/>`+rays,moon=`<path d="M10 -22A24 24 0 1 0 22 12A20 20 0 0 1 10 -22Z" fill="${o.moon}"/>`;
 const cloud=`<path d="M-26 22A15 15 0 0 1 -24 -8A20 20 0 0 1 13 -14A18 18 0 0 1 26 22Z" fill="${o.cloud}"/>`;
 const P={sun:part(base,sun),moon:part(base,moon),sunS:part(`translate(${x+50} ${cy-14}) scale(.72)`,sun),moonS:part(`translate(${x+50} ${cy-14}) scale(.8)`,moon),
  cloud:part(base,cloud),cloudW:part(`translate(${x+36} ${cy-10}) scale(.92)`,cloud),
  rain:part(base,[-14,2,18].map(a=>`<path d="M${a} 18l-7 18" stroke="${o.rain}" stroke-width="5" stroke-linecap="round"/>`).join('')),
  snow:part(base,[-16,2,20].map((a,i)=>`<circle cx="${a}" cy="${i%2?32:24}" r="5" fill="${o.snow}"/>`).join('')),
  fog:part(base,[20,30].map((y,i)=>`<path d="M${-24+i*8} ${y}h44" stroke="${o.cloud}" stroke-width="5" stroke-linecap="round"/>`).join('')),
  bolt:part(base,`<path d="M4 8L-10 28H0L-6 44L16 20H4L10 8Z" fill="${o.sun}"/>`)};
 const t=s.txt(x+86,cy+20,'',58,fg,B()),n=s.txt(x+206,cy-6,'',26,fg,KR),r=s.txt(x+206,cy+30,'',24,mute,{f:KR.f});
 [t,n,r].forEach(e=>g.appendChild(e));
 s.live(g,'날씨',()=>{
  const c=W.code,ok=Number.isFinite(W.temp)&&Number.isFinite(c),on=new Set();
  if(ok){if(c<=1)on.add(W.day?'sun':'moon');else if(c===2){on.add(W.day?'sunS':'moonS');on.add('cloud')}else if(c===3)on.add('cloud');
   else{on.add('cloudW');on.add(c<=48?'fog':c<=67||(c>=80&&c<=82)?'rain':c<=86?'snow':'bolt')}}
  for(const k in P)P[k].setAttribute('visibility',on.has(k)?'visible':'hidden');
  t.textContent=ok?Math.round(W.temp)+'°':'--';n.textContent=(W.city||'')+(ok?' '+(W.text||WTXT(c)):'');
  r.textContent=ok?(W.sub||''):'';
  [[n,26],[r,24]].forEach(([e,z])=>{if(e._t===e.textContent||!e.isConnected)return;e._t=e.textContent;e.setAttribute('font-size',z);let L=0;try{L=e.getComputedTextLength()}catch(_){}if(L>o.max)e.setAttribute('font-size',(z*o.max/L).toFixed(1))});
 },[x,cy-40,370,80]);
 /* 움직임: 해는 돌고, 달과 구름은 흔들리고, 비와 눈은 내리고, 번개는 번쩍인다 */
 const mv=(k,t,op)=>{P[k]._in.setAttribute('transform',t);P[k]._in.setAttribute('opacity',op===undefined?1:op)};
 FX.push(n=>{
  if(n===null){for(const k in P)mv(k,'');return}
  const sw=Math.sin(n/1400),rot='rotate('+((n/60)%360).toFixed(1)+')',f=(n/800)%1,f2=(n/2200)%1;
  mv('sun',rot);mv('sunS',rot);mv('moon','rotate('+(sw*6).toFixed(1)+')');mv('moonS','rotate('+(sw*6).toFixed(1)+')');
  const c='translate('+(sw*2.5).toFixed(2)+' 0)';mv('cloud',c);mv('cloudW',c);mv('fog','translate('+(-sw*4).toFixed(2)+' 0)');
  mv('rain','translate('+(-4*f).toFixed(2)+' '+(10*f-4).toFixed(2)+')',1-Math.abs(f-.4));
  mv('snow','translate('+(Math.sin(n/500)*3).toFixed(2)+' '+(9*f2-3).toFixed(2)+')',1-.7*f2);
  mv('bolt','',(n%2400<140||(n%2400>240&&n%2400<340))?.15:1);
 });
}
/* 효과: f(now)는 매 프레임, AIDA64 모드에서는 f(null) */
function flow(s,id){const e=s.svg.querySelector('#'+id);FX.push(n=>e.setAttribute('patternTransform','rotate(45) translate('+(n===null?0:(n/45)%18).toFixed(2)+' 0)'))}
function dot(s,x,y,w,hh,k,max,c){
 const g=s.el('g',{}),o=s.el('circle',{cx:x+w,fill:c,'fill-opacity':.28},g),i=s.el('circle',{cx:x+w,r:8,fill:c,stroke:'#fff','stroke-width':3},g);
 FX.push(n=>{g.setAttribute('opacity',n===null?0:1);if(n===null)return;const cy=y+hh-hh*Math.min(1,(S[k]||0)/max);o.setAttribute('cy',cy);i.setAttribute('cy',cy);o.setAttribute('r',10+12*((n/1000)%1));o.setAttribute('fill-opacity',.4*(1-(n/1000)%1))});
}
function badge(s,x,y,w,k,th,c){
 const g=s.el('g',{});s.el('path',{d:cut(x,y,w,42,10),fill:c},g);const t=s.txt(x+w/2,y+33,'HOT',32,'#fff',B({a:'c'}));g.appendChild(t);
 s.live(g,'경고등',()=>g.setAttribute('visibility',S[k]>=th?'visible':'hidden'),[x,y,w,42]);
 FX.push(n=>g.setAttribute('opacity',n===null?1:(Math.floor(n/420)%2?.25:1)));
}
/* 아래쪽 검은 정보 띠: [라벨, 항목, 크기비율] */
function strip(s,x0,x1,yl,yv,items,o){
 const n=items.length,p=(x1-x0)/n;
 items.forEach(([l,k,c],i)=>{s.txt(x0+i*p,yl,l,o.ls||26,o.mute,CN);s.data(x0+i*p,yv,k,o.vs||50,c||o.fg,B({unit:!k.endsWith('PWR')}))});
}

