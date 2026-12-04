/* 움직이는 부품. FX 함수는 매 프레임 f(now), 애니메이션을 끄면 f(null) */
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const mix=(a,b,t)=>{const x=rgb(a),y=rgb(b);return 'rgb('+x.map((v,i)=>Math.round(lerp(v,y[i],clamp(t,0,1)))).join(',')+')'};

/* 칸 게이지 + 빛 물결: 부하가 클수록 물결이 빠르다 */
function seg(s,x,y,w,h,k,o){
 const N=o.n||24,gap=o.gap||4,bw=(w-gap*(N-1))/N,sk=o.skew||0,g=s.el('g',{}),ps=[];let ph=0;
 for(let i=0;i<N;i++){const a=x+i*(bw+gap);ps.push(s.el('path',{d:`M${(a+sk).toFixed(1)} ${y}h${bw.toFixed(1)}l${-sk} ${h}h${(-bw).toFixed(1)}Z`},g))}
 s.live(g,'게이지',()=>{
  const v=pct(k)||0,m=v*N;ph+=DT*(.35+v*1.1);const head=(ph%1)*(N*1.25);
  ps.forEach((p,i)=>{const on=i<Math.round(m),tip=o.tip&&i>=N*(o.tipAt||.8);
   p.setAttribute('fill',on?(tip?o.tip:o.c2?mix(o.c,o.c2,i/N):o.c):o.bg);
   p.setAttribute('opacity',on&&ANIM?(.66+.34*Math.max(0,1-Math.abs(head-i)/(N*.14))).toFixed(2):1)});
 },[x,y,w+sk,h]);
}
/* 돌아가는 팬: 속도는 RPM */
function rotor(s,cx,cy,r,k,max,c,c2,o={}){
 const g=s.el('g',{transform:`translate(${cx} ${cy})`});let a=0,h='';
 for(let i=0;i<7;i++)h+=`<path transform="rotate(${i*360/7})" d="M${r*.12} ${-r*.16}C${r*.5} ${-r*.3} ${r*.62} ${-r*.62} ${r*.34} ${-r*.9}C${r*.12} ${-r*.86} ${-r*.12} ${-r*.5} ${-r*.02} ${-r*.2}Z" fill="${c}"/>`;
 s.el('circle',{r:r+5,fill:o.bg||'none',stroke:c2,'stroke-width':3},g);
 const b=s.el('g',{},g);b.innerHTML=h;s.el('circle',{r:r*.2,fill:c2},g);
 const arc=s.el('circle',{r:r+5,fill:'none',stroke:o.hot||c,'stroke-width':4,pathLength:100,transform:'rotate(-90)'},g);
 s.live(arc,'팬',()=>arc.setAttribute('stroke-dasharray',clamp((S[k]||0)/max*100,0,100).toFixed(1)+' 200'));
 FX.push(n=>{if(n===null)return;const v=S[k]||0;a=(a+DT*(v>30?60+v/max*620:0))%360;b.setAttribute('transform','rotate('+a.toFixed(1)+')')});
}
/* 반응로: 바깥 고리, 안쪽 고리, 서로 반대로 도는 테두리, 궤도 입자, 맥동하는 중심 */
function reactor(s,cx,cy,R,o){
 const pt=(r,a)=>{a=a*Math.PI/180;return (cx+r*Math.cos(a)).toFixed(1)+' '+(cy+r*Math.sin(a)).toFixed(1)};
 const core=s.el('circle',{cx,cy,r:R*.62,fill:o.core}),halo=s.el('circle',{cx,cy,r:R*.62,fill:'none',stroke:o.c,'stroke-width':3});
 const r1=s.el('circle',{cx,cy,r:R+12,fill:'none',stroke:o.c,'stroke-width':5,'stroke-dasharray':'3 15',opacity:.8});
 const r2=s.el('circle',{cx,cy,r:R*.69,fill:'none',stroke:o.dim,'stroke-width':4,'stroke-dasharray':`${R*.5} ${R*.22}`});
 const ring=(r,w,N,k,c1,c2,max)=>{const g=s.el('g',{}),ps=[];for(let i=0;i<N;i++){const a=-90+360/N*i+.9,b=-90+360/N*(i+1)-.9;ps.push(s.el('path',{d:'M'+pt(r,a)+'A'+r+' '+r+' 0 0 1 '+pt(r,b),fill:'none','stroke-width':w},g))}
  let ph=0;s.live(g,'고리',()=>{const v=clamp((S[k]||0)/max,0,1),m=Math.round(v*N);ph+=DT*(.2+v*.6);const hd=(ph%1)*N*1.2;ps.forEach((p,i)=>{p.setAttribute('stroke',i<m?mix(c1,c2,i/N):o.bg);p.setAttribute('opacity',i<m&&ANIM?(.65+.35*Math.max(0,1-Math.abs(hd-i)/(N*.12))).toFixed(2):1)})},[cx-r,cy-r,2*r,2*r])};
 ring(R-6,R*.14,48,o.k1,o.c,o.hot,o.max||110);ring(R*.79,R*.055,60,o.k2,o.k2c,o.k2c,100);
 const orb=[...Array(9)].map((_,i)=>s.el('circle',{r:i%3?3:5,fill:i%2?o.c:o.spark}));let a=0;
 FX.push(n=>{
  if(n===null){orb.forEach(e=>e.setAttribute('opacity',0));[r1,r2].forEach(e=>e.removeAttribute('transform'));return}
  const v=clamp((S[o.k2]||0)/100,0,1),t=clamp(((S[o.k1]||0)-50)/50,0,1);a+=DT*(30+v*150);
  r1.setAttribute('transform',`rotate(${(a*.5).toFixed(1)} ${cx} ${cy})`);r2.setAttribute('transform',`rotate(${(-a*.8).toFixed(1)} ${cx} ${cy})`);
  orb.forEach((e,i)=>{const b=(a*(1+i*.07)+i*40)*Math.PI/180,r=R*.69+Math.sin(n/500+i*1.7)*R*.035;e.setAttribute('cx',(cx+r*Math.cos(b)).toFixed(1));e.setAttribute('cy',(cy+r*Math.sin(b)).toFixed(1));e.setAttribute('opacity',1)});
  const p=.5+.5*Math.sin(n/(520-t*330));halo.setAttribute('r',(R*.62+p*5).toFixed(1));halo.setAttribute('opacity',(.25+.65*p).toFixed(2));halo.setAttribute('stroke',mix(o.c,o.hot,t));
 });
}
/* 관로를 흐르는 데이터 */
function stream(s,d,o){
 s.el('path',{d,fill:'none',stroke:o.base,'stroke-width':o.w||3,'stroke-linejoin':'round'});
 const a=s.el('path',{d,fill:'none',stroke:o.c,'stroke-width':(o.w||3)+2,'stroke-dasharray':'22 74','stroke-linecap':'round'}),b=s.el('path',{d,fill:'none',stroke:o.c2||o.c,'stroke-width':o.w||3,'stroke-dasharray':'5 151','stroke-linecap':'round'});let p=0;
 FX.push(n=>{[a,b].forEach(e=>e.setAttribute('opacity',n===null?0:1));if(n===null)return;p+=DT*(50+(o.f?o.f():0)*420);a.setAttribute('stroke-dashoffset',((o.rev?1:-1)*p%96).toFixed(1));b.setAttribute('stroke-dashoffset',((o.rev?1:-1)*p*1.7%156).toFixed(1))});
}
/* 스레드별 이퀄라이저 + 떨어지는 꼭대기 */
function equalizer(s,x,y,w,h,o){
 const N=16,gap=o.gap||4,bw=(w-gap*(N-1))/N,cur=Array(N).fill(0),pk=Array(N).fill(0),g=s.el('g',{}),B1=[],P1=[];
 for(let i=0;i<N;i++){const a=(x+i*(bw+gap)).toFixed(1);s.el('rect',{x:a,y,width:bw.toFixed(1),height:h,fill:o.bg},g);B1.push(s.el('rect',{x:a,width:bw.toFixed(1)},g));P1.push(s.el('rect',{x:a,width:bw.toFixed(1),height:4,fill:o.peak},g))}
 s.live(g,'이퀄라이저',()=>{const n=ARR.cores.length;
  for(let i=0;i<N;i++){const v=n?clamp((ARR.cores[Math.floor(i*n/N)]||0)/100,0,1):0;cur[i]=ANIM?lerp(cur[i],v,clamp(DT*5,0,1)):v;
   const wob=ANIM?Math.sin(NOW/170+i*1.9)*.018*(.4+cur[i]):0,t=clamp(cur[i]+wob,.02,1);pk[i]=Math.max(t,pk[i]-DT*.28);if(!ANIM)pk[i]=t;
   B1[i].setAttribute('y',(y+h-h*t).toFixed(1));B1[i].setAttribute('height',(h*t).toFixed(1));B1[i].setAttribute('fill',mix(o.c,o.hot,(t-.35)*1.6));P1[i].setAttribute('y',(y+h-h*pk[i]-4).toFixed(1))}
 },[x,y,w,h]);
}
/* 메모리 칩: 쓰는 만큼 켜지고 반짝인다 */
function cells(s,x,y,w,h,cols,rows,k,o){
 const g=s.el('g',{}),gap=o.gap||4,cw=(w-gap*(cols-1))/cols,ch=(h-gap*(rows-1))/rows,ps=[];
 for(let c=0;c<cols;c++)for(let r=0;r<rows;r++)ps.push([s.el('rect',{x:(x+c*(cw+gap)).toFixed(1),y:(y+r*(ch+gap)).toFixed(1),width:cw.toFixed(1),height:ch.toFixed(1)},g),Math.sin(c*12.9+r*78.2)*43758.5%6.28]);
 s.live(g,'메모리 칸',()=>{const m=Math.round((pct(k)||0)*ps.length);ps.forEach(([e,f],i)=>{e.setAttribute('fill',i<m?mix(o.c,o.c2||o.c,i/ps.length):o.bg);e.setAttribute('opacity',i<m&&ANIM?(.62+.38*Math.sin(NOW/420+f*3)).toFixed(2):1)})},[x,y,w,h]);
}
/* 위아래로 갈라지는 네트워크 그래프와 흐르는 화살표 */
function netgraph(s,x,y,w,h,o){
 const id=s.svg.id||'n',ci='net'+Math.round(x)+Math.round(y);s.el('rect',{x,y,width:w,height:h},s.el('clipPath',{id:ci},s.el('defs',{})));
 s.el('rect',{x,y,width:w,height:h,fill:o.bg});const g=s.el('g',{'clip-path':'url(#'+ci+')'}),m=y+h/2;
 const up=s.el('path',{fill:o.up},g),dn=s.el('path',{fill:o.down},g);
 const scale=a=>Math.log10(1+Math.max(0,a)),path=(k,dir)=>{const pts=H[k].map((v,i)=>(x+w*(i-PH)/47).toFixed(1)+' '+(m+dir*(2+(h/2-6)*Math.min(1,scale(v||0)/5))).toFixed(1));return 'M'+(x-20)+' '+m+'L'+pts.join('L')+'L'+(x+w+20)+' '+m+'Z'};
 s.live(g,'네트워크',()=>{dn.setAttribute('d',path('DOWN',-1));up.setAttribute('d',path('UP',1))},[x,y,w,h]);
 const ar=[];for(let i=0;i<6;i++)for(const d of[1,-1])ar.push([s.el('path',{d:d>0?'M-6 -7L6 0L-6 7Z':'M6 -7L-6 0L6 7Z',fill:d>0?o.down:o.up},g),d,i/6]);let pd=0,pu=0;
 FX.push(n=>{ar.forEach(([e])=>e.setAttribute('opacity',n===null?0:.9));if(n===null)return;pd+=DT*(.05+scale(S.DOWN||0)*.13);pu+=DT*(.05+scale(S.UP||0)*.13);
  ar.forEach(([e,d,f])=>{const t=((d>0?pd:pu)+f)%1;e.setAttribute('transform',`translate(${(d>0?x+t*w:x+w-t*w).toFixed(1)} ${m+(d>0?-h/2+12:h/2-12)})`);e.setAttribute('opacity',(Math.sin(t*Math.PI)*.9).toFixed(2))})});
}
/* 초 눈금 60칸 */
function seconds(s,x,y,w,h,c,bg,hot){
 const g=s.el('g',{}),p=w/60,ps=[...Array(60)].map((_,i)=>s.el('rect',{x:(x+i*p).toFixed(1),y:i%15?y+h*.3:y,width:(p*.55).toFixed(1),height:i%15?h*.7:h},g));
 s.live(g,'초',()=>{const n=new Date().getSeconds();ps.forEach((e,i)=>{e.setAttribute('fill',i<n?c:i===n?hot:bg);e.setAttribute('opacity',i===n&&ANIM?PULSE:1)})},[x,y,w,h]);
}
/* 드라이브별 사용량 */
function drives(s,x,y,w,o){
 const N=6,p=w/N,it=[...Array(N)].map((_,i)=>{const a=x+i*p,g=s.el('g',{}),n=s.txt(a,y,'',20,o.mute,CN),v=s.txt(a+p-16,y,'',25,o.fg,B({a:'r'})),r=s.el('rect',{x:a,y:y+16,width:p-16,height:14,fill:o.bg},g),b=s.el('rect',{x:a,y:y+16,height:14},g),q=s.el('rect',{y:y+16,width:10,height:14,fill:o.spark},g);return {g,n,v,b,q,a,r}});
 s.live(it[0].g,'드라이브',()=>it.forEach((t,i)=>{const d=ARR.drives[i],on=!!d;t.g.setAttribute('visibility',on?'visible':'hidden');t.n.textContent=on?d[0]:'';t.v.textContent=on?Math.round(d[1])+'%':'';
  if(on){const L=(p-16)*d[1]/100;t.b.setAttribute('width',L.toFixed(1));t.b.setAttribute('fill',d[1]>=90?o.hot:o.c);const io=clamp(((S.DREAD||0)+(S.DWRITE||0))/200,0,1),f=((NOW/(2600-io*1900)+i*.17)%1);t.q.setAttribute('x',(t.a+f*Math.max(0,L-10)).toFixed(1));t.q.setAttribute('opacity',ANIM?(Math.sin(f*Math.PI)*.9).toFixed(2):0)}}),[x,y-24,w,56]);
}
/* 그래프 아래에서 떠오르는 입자: 값이 높을수록 많고 빠르다 */
function embers(s,x,y,w,h,k,max,c,N=26){
 const ci='em'+Math.round(x)+Math.round(y)+k;s.el('rect',{x,y,width:w,height:h},s.el('clipPath',{id:ci},s.el('defs',{})));
 const g=s.el('g',{'clip-path':'url(#'+ci+')'}),ps=[...Array(N)].map((_,i)=>({e:s.el('circle',{r:1.8+i%4*.9,fill:c},g),x:Math.random(),t:Math.random(),v:.5+Math.random()}));
 FX.push(n=>{g.setAttribute('opacity',n===null?0:1);if(n===null)return;const v=clamp((S[k]||0)/max,0,1),top=h*Math.max(.12,v);
  ps.forEach((p,i)=>{p.t+=DT*p.v*(.12+v*.5);if(p.t>1){p.t-=1;p.x=Math.random()}p.e.setAttribute('cx',(x+w*p.x+Math.sin(n/600+i)*6).toFixed(1));p.e.setAttribute('cy',(y+h-top*p.t).toFixed(1));p.e.setAttribute('opacity',i/N<.25+v?(Math.sin(p.t*Math.PI)*.9).toFixed(2):0)})});
}
/* 과열 테두리: 기준을 넘으면 빨간 선이 판 둘레를 돈다 */
function alarm(s,d,k,th,c){
 const e=s.el('path',{d,fill:'none',stroke:c,'stroke-width':5,pathLength:100,'stroke-dasharray':'14 11'});let p=0;
 s.live(e,'과열 테두리',()=>e.setAttribute('visibility',S[k]>=th?'visible':'hidden'));
 FX.push(n=>{if(n===null)return;p+=DT*30;e.setAttribute('stroke-dashoffset',(-p%25).toFixed(1))});
}
/* 시작할 때 열리는 격납고 문 */
function doors(s,c,hid,accent){
 const L=s.el('g',{}),R=s.el('g',{});
 L.innerHTML=`<rect x="-40" width="1010" height="720" fill="${c}"/><rect x="930" width="40" height="720" fill="url(#${hid})"/><rect x="600" y="352" width="310" height="16" fill="${accent}"/>`;
 R.innerHTML=`<rect x="970" width="1000" height="720" fill="${c}"/><rect x="970" width="40" height="720" fill="url(#${hid})"/><rect x="1030" y="352" width="310" height="16" fill="${accent}"/>`;
 let t0=null;
 FX.push(n=>{const off=n===null;let t=1;if(!off){if(t0===null)t0=n;t=(n-t0-350)/1000}
  [L,R].forEach(e=>e.setAttribute('visibility',t>=1?'hidden':'visible'));if(t>=1)return;const q=t<=0?0:t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
  L.setAttribute('transform','translate('+(-1010*q).toFixed(1)+' 0)');R.setAttribute('transform','translate('+(1010*q).toFixed(1)+' 0)')});
}
/* 작은 항목: 위 라벨, 아래 값 */
function stat(s,x,y,l,k,o){s.txt(x,y,l,o.ls||22,o.mute,mx(CN,{a:o.a||'l'}));s.data(x,y+(o.dy||38),k,o.vs||38,o.c||o.fg,B({a:o.a||'l',unit:!k.endsWith('PWR')}))}

/* 프로미스나인(flover) 4잎 클로버 SVG 경로 */
function cloverPath(r){
 let d='';
 for(let i=0;i<4;i++){
  const a=(i*90+45)*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a),px=-sa,py=ca;
  const P=(u,v)=>(u*ca+v*px).toFixed(2)+' '+(u*sa+v*py).toFixed(2);
  d+=`M0 0C${P(r*.30,-r*.24)},${P(r*.78,-r*.48)},${P(r*.96,-r*.16)}Q${P(r*.84,0)},${P(r*.96,r*.16)}C${P(r*.78,r*.48)},${P(r*.30,r*.24)},0 0Z`;
 }
 return d;
}

/* 배경 반짝이는 별빛 파티클 (10Hz 경량 업데이트) */
function starfield(s,x,y,w,h,cols,N=20){
 const g=s.el('g',{}),ps=[];
 const rnd=i=>Math.abs(Math.sin(i*12.9898+78.233)*43758.5453)%1;
 for(let i=0;i<N;i++){
  const sx=x+rnd(i*3+1)*w,sy=y+rnd(i*3+2)*h,r=2.4+rnd(i*3+3)*4.2,c=cols[i%cols.length],ph=rnd(i*5)*6.28;
  const e=i%3===0
   ?s.el('path',{d:`M0 ${-r}L${(r*.24).toFixed(1)} ${(-r*.24).toFixed(1)}L${r} 0L${(r*.24).toFixed(1)} ${(r*.24).toFixed(1)}L0 ${r}L${(-r*.24).toFixed(1)} ${(r*.24).toFixed(1)}L${-r} 0L${(-r*.24).toFixed(1)} ${(-r*.24).toFixed(1)}Z`,transform:`translate(${sx.toFixed(1)} ${sy.toFixed(1)})`,fill:c},g)
   :s.el('circle',{cx:sx.toFixed(1),cy:sy.toFixed(1),r:(r*.38).toFixed(1),fill:c},g);
  ps.push([e,ph,.7+rnd(i*7)*.9]);
 }
 let last=-1e9;
 FX.push(n=>{
  if(n!==null){if(n-last<95)return;last=n}
  ps.forEach(([e,ph,sp])=>e.setAttribute('opacity',n===null?.24:(.12+.38*(.5+.5*Math.sin(n/650*sp+ph))).toFixed(2)));
 });
}

/* 배경 플로버 클로버 꽃잎 (정적 장식) */
function floverDrift(s,x,y,w,h,cols,N=10){
 const g=s.el('g',{}),rnd=i=>Math.abs(Math.sin(i*37.719+19.13)*19283.41)%1;
 for(let i=0;i<N;i++){
  const r=7+rnd(i*4+1)*8,cx=x+rnd(i*4+2)*w,cy=y+rnd(i*4+3)*h,rot=rnd(i*7)*360;
  s.el('path',{d:cloverPath(r),fill:cols[i%cols.length],opacity:.14,transform:`translate(${cx.toFixed(1)} ${cy.toFixed(1)}) rotate(${rot.toFixed(0)})`},g);
 }
}

/* 네온 사인웨이브 리본 (경로 1회 생성 + 대시 펄스 이동) */
function neonRibbon(s,y0,amp,freq,c1,c2,k){
 const g=s.el('g',{}),gr=s.grad(c1,c2,{x1:0,y1:y0-amp,x2:1920,y2:y0+amp});
 let d='';
 for(let x=0;x<=1920;x+=48)d+=(x?'L':'M')+x+' '+(y0+Math.sin(x/1920*Math.PI*2*freq)*amp).toFixed(1);
 s.el('path',{d,fill:'none',stroke:gr,'stroke-width':3,'stroke-opacity':.15,'stroke-linecap':'round'},g);
 const p=s.el('path',{d,fill:'none',stroke:gr,'stroke-width':3.5,'stroke-opacity':.45,'stroke-dasharray':'64 176','stroke-linecap':'round'},g);
 let ph=0;
 FX.push(n=>{
  if(n===null){p.setAttribute('opacity',.18);return}
  p.setAttribute('opacity',1);ph=(ph+DT*(55+clamp((S[k]||0)/100,0,1)*220))%240;
  p.setAttribute('stroke-dashoffset',(-ph).toFixed(1));
 });
}

/* 둥근 캡슐형 세그먼트 게이지 + 진주빛 광택 */
function petalSeg(s,x,y,w,h,k,o){
 const N=o.n||22,gap=o.gap||4,bw=(w-gap*(N-1))/N,g=s.el('g',{}),ps=[];let ph=0;
 for(let i=0;i<N;i++)ps.push(s.el('rect',{x:(x+i*(bw+gap)).toFixed(1),y,width:bw.toFixed(1),height:h,rx:(h/2).toFixed(1)},g));
 s.live(g,'게이지',()=>{
  const v=pct(k)||0,m=v*N;ph+=DT*(.35+v*1.0);const head=(ph%1)*(N*1.25);
  ps.forEach((p,i)=>{const on=i<Math.round(m),tip=o.tip&&i>=N*(o.tipAt||.85);
   p.setAttribute('fill',on?(tip?o.tip:o.c2?mix(o.c,o.c2,i/N):o.c):o.bg);
   p.setAttribute('opacity',on&&ANIM?(.68+.32*Math.max(0,1-Math.abs(head-i)/(N*.16))).toFixed(2):1);
  });
 },[x,y,w,h]);
}

/* 플로버 클로버 헤일로 원형 게이지 */
function cloverHalo(s,cx,cy,R,k,c1,c2,bg){
 const pt=(r,a)=>{a=a*Math.PI/180;return (cx+r*Math.cos(a)).toFixed(1)+' '+(cy+r*Math.sin(a)).toFixed(1)};
 const g=s.el('g',{}),N=28,ps=[];
 s.el('circle',{cx,cy,r:R+8,fill:'none',stroke:c2,'stroke-width':1.5,'stroke-opacity':.28,'stroke-dasharray':'3 9'},g);
 for(let i=0;i<N;i++){
  const a=-90+360/N*i+1.6,b=-90+360/N*(i+1)-1.6;
  ps.push(s.el('path',{d:'M'+pt(R,a)+'A'+R+' '+R+' 0 0 1 '+pt(R,b),fill:'none','stroke-width':7,'stroke-linecap':'round'},g));
 }
 const clG=s.el('g',{transform:`translate(${cx} ${cy})`},g);
 s.el('circle',{r:R*.62,fill:'#0c081c',stroke:c1,'stroke-opacity':.45,'stroke-width':2},clG);
 const cl=s.el('path',{d:cloverPath(R*.42),fill:c1,'fill-opacity':.92},clG);
 s.el('path',{d:cloverPath(R*.20),fill:'#fff','fill-opacity':.9},clG);
 let ph=0;
 s.live(g,'고리',()=>{
  const v=pct(k)||0,m=Math.round(v*N);ph+=DT*(.25+v*.65);const hd=(ph%1)*N*1.2;
  ps.forEach((p,i)=>{p.setAttribute('stroke',i<m?mix(c1,c2,i/N):bg);p.setAttribute('opacity',i<m&&ANIM?(.68+.32*Math.max(0,1-Math.abs(hd-i)/(N*.14))).toFixed(2):1)});
 },[cx-R-10,cy-R-10,2*(R+10),2*(R+10)]);
 FX.push(n=>{
  if(n===null){cl.setAttribute('transform','scale(1)');return}
  const sc=1+.06*Math.sin(n/520);cl.setAttribute('transform',`scale(${sc.toFixed(3)})`);
 });
}

/* 네잎클로버 회전 팬 */
function cloverRotor(s,cx,cy,r,k,max,c,c2,o={}){
 const g=s.el('g',{transform:`translate(${cx} ${cy})`});let a=0;
 s.el('circle',{r:r+4,fill:o.bg||'#0d0b1c',stroke:c2,'stroke-width':2},g);
 const b=s.el('g',{},g);
 s.el('path',{d:cloverPath(r*.84),fill:c},b);
 s.el('circle',{r:r*.18,fill:o.core||'#fff',opacity:.85},g);
 const arc=s.el('circle',{r:r+4,fill:'none',stroke:o.hot||c,'stroke-width':3,pathLength:100,transform:'rotate(-90)'},g);
 s.live(arc,'팬',()=>arc.setAttribute('stroke-dasharray',clamp((S[k]||0)/max*100,0,100).toFixed(1)+' 200'));
 FX.push(n=>{if(n===null)return;const v=S[k]||0;a=(a+DT*(v>30?55+v/max*580:18))%360;b.setAttribute('transform','rotate('+a.toFixed(1)+')')});
}

/* 상단 배너: 프로미스나인 대표곡 티커 + 사운드웨이브 스펙트럼 */
function eraTicker(s,x,y,w,h,o){
 const eras=['♪ SUPERSONIC','♪ DM','♪ STAY THIS WAY','♪ WE GO','♪ #menow','♪ LOVE BOMB','♪ FEEL GOOD'];
 const g=s.el('g',{});
 s.el('rect',{x,y,width:w,height:h,rx:14,fill:'#0c081c','fill-opacity':.78,stroke:'#2f2554','stroke-width':1.5},g);
 s.el('rect',{x:x+14,y:y+11,width:96,height:20,rx:10,fill:o.pk,'fill-opacity':.22,stroke:o.pk,'stroke-opacity':.55,'stroke-width':1},g);
 g.appendChild(s.txt(x+62,y+25,'NOW PLAYING',11,o.pk2,{f:'var(--din)',w:700,a:'c',ls:.8}));
 const song=s.txt(x+122,y+27,eras[0],18,o.wh,B({ls:.8}));
 g.appendChild(song);
 const N=28,bw=8,gap=(w-28-N*bw)/(N-1),bars=[],cols=[o.pk,o.co,o.lv,o.mt];
 for(let i=0;i<N;i++)bars.push(s.el('rect',{x:(x+14+i*(bw+gap)).toFixed(1),y:y+h-20,width:bw,height:10,rx:4,fill:mix(cols[Math.floor(i/7)%4],cols[(Math.floor(i/7)+1)%4],(i%7)/7)},g));
 let t0=null;
 FX.push(n=>{
  if(n===null){song.textContent=eras[0];song.setAttribute('opacity',1);bars.forEach((b,i)=>{const bh=8+12*(.4+.6*Math.sin(i*.6));b.setAttribute('y',(y+h-10-bh).toFixed(1));b.setAttribute('height',bh.toFixed(1))});return}
  if(t0===null)t0=n;
  const el=(n-t0)/1000,idx=Math.floor(el/10)%eras.length,rem=el%10;
  if(song.textContent!==eras[idx])song.textContent=eras[idx];
  const fade=rem<0.5?rem/0.5:rem>9.5?(10-rem)/0.5:1;
  song.setAttribute('opacity',clamp(fade,0,1).toFixed(2));
  const load=clamp(((S.CPULOAD||0)+(S.GPULOAD||0))/200,0,1);
  bars.forEach((b,i)=>{
   const w1=.5+.5*Math.sin(n/140+i*.65),w2=.5+.5*Math.cos(n/220-i*.4);
   const bh=5+24*(.18+.30*load+.52*w1*w2);
   b.setAttribute('y',(y+h-10-bh).toFixed(1));b.setAttribute('height',bh.toFixed(1));
  });
 });
}

/* 기본 아트워크: 4:5 프로미스나인 & 플로봉 에디토리얼 포스터 */
function posterStage(s,x,y,w,h,o){
 const ci='pst'+Math.round(x)+Math.round(y),defs=s.el('defs',{});
 s.el('rect',{x,y,width:w,height:h,rx:22},s.el('clipPath',{id:ci},defs));
 const bg=s.el('linearGradient',{id:ci+'bg',x1:0,y1:0,x2:.8,y2:1},defs);
 s.el('stop',{offset:0,'stop-color':'#13092c'},bg);
 s.el('stop',{offset:.48,'stop-color':'#3b1256'},bg);
 s.el('stop',{offset:.82,'stop-color':'#7a1959'},bg);
 s.el('stop',{offset:1,'stop-color':'#122b38'},bg);
 const lg=s.grad(o.pk,o.mt,{x1:-60,y1:-60,x2:60,y2:60});
 const g=s.el('g',{'clip-path':'url(#'+ci+')'});
 s.el('rect',{x,y,width:w,height:h,fill:`url(#${ci}bg)`},g);
 const cx=x+w/2,cy=y+h*.43,hy=y+h-138;
 s.el('circle',{cx,cy:hy,r:190,fill:o.pk,opacity:.20},g);
 s.el('circle',{cx,cy,r:168,fill:o.mt,opacity:.11},g);
 s.el('rect',{x,y:hy,width:w,height:y+h-hy,fill:'#0b071c','fill-opacity':.70},g);
 for(let i=0;i<5;i++){const yy=hy+Math.pow(i/4,1.6)*132;s.el('path',{d:`M${x} ${yy.toFixed(1)}H${x+w}`,stroke:o.pk,'stroke-opacity':.28,'stroke-width':1.5},g)}
 for(let i=-4;i<=4;i++){s.el('path',{d:`M${(cx+i*36).toFixed(1)} ${hy}L${(cx+i*108).toFixed(1)} ${y+h}`,stroke:o.mt,'stroke-opacity':.20,'stroke-width':1.5},g)}
 // 상단 포스터 타이틀 & 별빛
 const topPill=s.el('rect',{x:x+20,y:y+18,width:146,height:26,rx:13,fill:'#0c081c','fill-opacity':.72,stroke:o.mt,'stroke-opacity':.55,'stroke-width':1},g);
 g.appendChild(s.txt(x+93,y+36,'PROMISE · flover',12,o.mt,{f:'var(--din)',w:700,a:'c',ls:.9}));
 const sky=[[.14,.16,5,o.go],[.86,.18,6,o.mt],[.22,.28,3.5,o.pk2],[.78,.30,4,o.wh],[.12,.52,3,o.lv],[.88,.54,4.5,o.pk2]];
 const sk=sky.map(([fx,fy,r,c],i)=>{const sx=x+w*fx,sy=y+h*fy;return [s.el('path',{d:`M0 ${-r}L${r*.25} ${-r*.25}L${r} 0L${r*.25} ${r*.25}L0 ${r}L${-r*.25} ${r*.25}L${-r} 0L${-r*.25} ${-r*.25}Z`,transform:`translate(${sx.toFixed(1)} ${sy.toFixed(1)})`,fill:c},g),i]});
 // 회전 홀로그래픽 링 + 플로봉 스타일 2중 네잎클로버
 const disc=s.el('g',{transform:`translate(${cx} ${cy})`},g),spin=s.el('g',{},disc);
 s.el('circle',{r:146,fill:'#0a0717','fill-opacity':.86,stroke:o.lv,'stroke-opacity':.48,'stroke-width':2},spin);
 [132,116,100,84].forEach((rr,i)=>s.el('circle',{r:rr,fill:'none',stroke:i%2?'#2e2350':'#1d1638','stroke-width':1.5},spin));
 s.el('path',{d:'M0 -140A140 140 0 0 1 121 -70L48 -28A56 56 0 0 0 0 -56Z',fill:o.pk,opacity:.24},spin);
 s.el('path',{d:'M0 140A140 140 0 0 1 -121 70L-48 28A56 56 0 0 0 0 56Z',fill:o.mt,opacity:.22},spin);
 s.el('circle',{r:56,fill:lg,stroke:'#fff','stroke-opacity':.42,'stroke-width':2},spin);
 s.el('path',{d:cloverPath(36),fill:'#fff','fill-opacity':.94},spin);
 s.el('path',{d:cloverPath(18),fill:o.pk,'fill-opacity':.75},spin);
 s.el('circle',{r:6,fill:'#120a2c',stroke:'#fff','stroke-width':1.5},disc);
 // 상승 스파클
 const sp=[...Array(10)].map((_,i)=>({e:s.el('circle',{r:1.6+i%3*.9,fill:[o.pk2,o.mt,o.go,o.wh][i%4]},g),x:(i*.19+.08)%1,t:(i*.23)%1,v:.14+(i%4)*.05}));
 // 하단 프로미스나인 워드마크 & 비주얼라이저
 const by=y+h-96;
 s.el('rect',{x,y:by,width:w,height:96,fill:'#090616','fill-opacity':.84},g);
 s.el('path',{d:`M${x} ${by}H${x+w}`,stroke:s.grad(o.pk,o.mt,{x1:x,y1:by,x2:x+w,y2:by}),'stroke-opacity':.60,'stroke-width':1.5},g);
 const fTxt=s.txt(x+24,by+44,'fromis',36,o.wh,B({ls:1.2}));
 const t9=s.el('tspan',{fill:o.pk});t9.textContent='_9';fTxt.appendChild(t9);g.appendChild(fTxt);
 g.appendChild(s.txt(x+24,by+74,'♪ SUPERSONIC · flover',15,o.mt,{f:'var(--din)',w:700,ls:.9}));
 const bars=[];
 for(let i=0;i<16;i++)bars.push(s.el('rect',{x:x+w-196+i*11,y:by+52,width:6,height:12,rx:3,fill:i%2?o.pk:o.mt},g));
 s.el('rect',{x,y,width:w,height:h,rx:22,fill:'none',stroke:s.grad(o.pk,o.mt,{x1:x,y1:y,x2:x+w,y2:y+h}),'stroke-opacity':.65,'stroke-width':2.5},g);
 let a=22;
 FX.push(n=>{
  if(n===null){
   spin.setAttribute('transform','rotate(22)');sk.forEach(([e])=>e.setAttribute('opacity',.55));
   sp.forEach(p=>p.e.setAttribute('opacity',0));
   bars.forEach((b,i)=>{const bh=10+(i%4)*8;b.setAttribute('y',(by+74-bh).toFixed(1));b.setAttribute('height',bh)});return;
  }
  const load=clamp(((S.CPULOAD||0)+(S.GPULOAD||0))/200,0,1);
  a=(a+DT*(26+load*50))%360;spin.setAttribute('transform','rotate('+a.toFixed(1)+')');
  sk.forEach(([e,i])=>e.setAttribute('opacity',(.35+.65*(.5+.5*Math.sin(n/520+i*1.3))).toFixed(2)));
  sp.forEach((p,i)=>{p.t+=DT*p.v;if(p.t>1){p.t-=1;p.x=(p.x+.37)%1}p.e.setAttribute('cx',(x+16+p.x*(w-32)+Math.sin(n/600+i)*8).toFixed(1));p.e.setAttribute('cy',(by-p.t*(h-110)).toFixed(1));p.e.setAttribute('opacity',(Math.sin(p.t*Math.PI)*.85).toFixed(2))});
  bars.forEach((b,i)=>{const bh=8+44*(.20+.32*load+.48*(.5+.5*Math.sin(n/145+i*.75)));b.setAttribute('y',(by+74-bh).toFixed(1));b.setAttribute('height',bh.toFixed(1))});
 });
}

/* 4:5 포토카드 + 적응형 배경 그라데이션 (사전 마운트로 전환 무지연) */
function photoStage(s,x,y,w,h,photos,intervalSec,bgStops){
 const ci='pfr'+Math.round(x)+Math.round(y),defs=s.el('defs',{});
 s.el('rect',{x,y,width:w,height:h,rx:22},s.el('clipPath',{id:ci},defs));
 const scG=s.el('linearGradient',{id:ci+'sc',x1:0,y1:0,x2:0,y2:1},defs);
 s.el('stop',{offset:0,'stop-color':'#090714','stop-opacity':0},scG);
 s.el('stop',{offset:1,'stop-color':'#090714','stop-opacity':.82},scG);
 const g=s.el('g',{'clip-path':'url(#'+ci+')'});
 s.el('rect',{x,y,width:w,height:h,fill:'#0c081a'},g);
 const photoGroup=s.el('g',{},g);
 const iv=Math.max(3,intervalSec||15),fadeSec=0.7,pre=photos.length<=20;
 const defPal=['#0b0718','#170c2c','#0e172b'];
 const palOf=i=>(photos[i]&&photos[i].pal&&photos[i].pal.length===3)?photos[i].pal:defPal;
 const setBg=(p1,p2,t)=>{if(!bgStops)return;for(let j=0;j<3;j++)bgStops[j].setAttribute('stop-color',t>=1?p2[j]:t<=0?p1[j]:mix(p1[j],p2[j],t))};
 let imgs=null,imA=null,imB=null;const cache=[];
 if(pre){
  imgs=photos.map((p,i)=>{
   const a={x,y,width:w,height:h,preserveAspectRatio:p.align||'xMidYMid slice',href:p.src,opacity:i===0?1:0,visibility:i===0?'visible':'hidden'};
   if(i!==0&&p.anim)a.display='none';
   return s.el('image',a,photoGroup);
  });
 }else{
  photos.forEach(p=>{const im=new Image();im.src=p.src;if(im.decode)im.decode().catch(()=>{});cache.push(im)});
  imA=s.el('image',{x,y,width:w,height:h,preserveAspectRatio:photos[0].align||'xMidYMid slice',href:photos[0].src,opacity:1},photoGroup);
  imB=s.el('image',{x,y,width:w,height:h,preserveAspectRatio:photos[0].align||'xMidYMid slice',href:photos[0].src,opacity:0,visibility:'hidden'},photoGroup);
 }
 // 상단 배지
 s.el('rect',{x:x+16,y:y+16,width:118,height:26,rx:13,fill:'#0b0719','fill-opacity':.72,stroke:'#4ef2b8','stroke-opacity':.5,'stroke-width':1},g);
 s.el('path',{d:cloverPath(7),transform:`translate(${x+30} ${y+29})`,fill:'#4ef2b8'},g);
 const topTxt=s.txt(x+44,y+34,photos.length>1?`fromis_9  1/${photos.length}`:'fromis_9',12,'#f7f4ff',{f:'var(--din)',w:700,ls:.8});
 g.appendChild(topTxt);
 // 하단 슬림 스크림 + 플로버 캡션 + 슬라이드 점
 s.el('rect',{x,y:y+h-76,width:w,height:76,fill:`url(#${ci}sc)`},g);
 g.appendChild(s.txt(x+20,y+h-21,'fromis_9 · flover',17,'#ff92ca',{f:'var(--din)',w:700,ls:.9}));
 const dots=[];
 if(photos.length>1&&photos.length<=9){
  for(let i=0;i<photos.length;i++)dots.push(s.el('circle',{cx:x+w-22-(photos.length-1-i)*14,cy:y+h-26,r:3.8,fill:i===0?'#4ef2b8':'#fff','fill-opacity':i===0?1:.35},g));
 }
 const countTxt=photos.length>9?s.txt(x+w-20,y+h-21,`1 / ${photos.length}`,15,'#d4cae8',{f:'var(--din)',w:600,a:'r'}):null;
 if(countTxt)g.appendChild(countTxt);
 s.el('rect',{x,y,width:w,height:h,rx:22,fill:'none',stroke:s.grad('#ff4fa3','#4ef2b8',{x1:x,y1:y,x2:x+w,y2:y+h}),'stroke-opacity':.65,'stroke-width':2.5},g);
 // 클로버 워터마크는 clip-path 밖에 두어 포토 그룹 재래스터화를 방지한다
 const wm=s.el('path',{d:cloverPath(12),transform:`translate(${x+w-26} ${y+28})`,fill:'#fff','fill-opacity':.84});
 let t0=null,cur=0,prev=0,wasFading=false;
 const setMeta=i=>{
  topTxt.textContent=photos.length>1?`fromis_9  ${i+1}/${photos.length}`:'fromis_9';
  dots.forEach((d,j)=>{d.setAttribute('fill',j===i?'#4ef2b8':'#fff');d.setAttribute('fill-opacity',j===i?1:.35)});
  if(countTxt)countTxt.textContent=`${i+1} / ${photos.length}`;
 };
 setMeta(0);setBg(palOf(0),palOf(0),1);
 FX.push(n=>{
  if(n===null){
   if(pre)imgs.forEach((im,i)=>{im.setAttribute('opacity',i===0?1:0);im.setAttribute('visibility',i===0?'visible':'hidden');if(i===0)im.removeAttribute('display');else if(photos[i].anim)im.setAttribute('display','none')});
   else{imA.setAttribute('href',photos[0].src);imA.setAttribute('preserveAspectRatio',photos[0].align||'xMidYMid slice');imA.setAttribute('opacity',1);imB.setAttribute('opacity',0);imB.setAttribute('visibility','hidden')}
   wm.setAttribute('transform',`translate(${x+w-26} ${y+28})`);
   setBg(palOf(0),palOf(0),1);setMeta(0);return;
  }
  if(t0===null)t0=n;
  const el=(n-t0)/1000,idx=Math.floor(el/iv)%photos.length,rem=el%iv,fade=photos.length>1&&rem<fadeSec&&el>=iv;
  if(idx!==cur){
   prev=cur;cur=idx;
   if(pre){
    photoGroup.appendChild(imgs[cur]);
    if(photos[cur].anim)imgs[cur].removeAttribute('display');
    imgs[cur].setAttribute('visibility','visible');imgs[cur].setAttribute('opacity',0);
   }else{
    imB.setAttribute('href',photos[cur].src);imB.setAttribute('preserveAspectRatio',photos[cur].align||'xMidYMid slice');imB.setAttribute('opacity',0);imB.setAttribute('visibility','visible');
   }
   setMeta(cur);
  }
  if(fade){
   wasFading=true;
   const f=clamp(rem/fadeSec,0,1);
   if(pre)imgs[cur].setAttribute('opacity',f.toFixed(2));
   else imB.setAttribute('opacity',f.toFixed(2));
   setBg(palOf(prev),palOf(cur),f);
  }else if(wasFading){
   wasFading=false;
   if(pre){
    imgs[cur].setAttribute('opacity',1);imgs[prev].setAttribute('visibility','hidden');imgs[prev].setAttribute('opacity',0);
    if(photos[prev].anim)imgs[prev].setAttribute('display','none');
   }else{
    imA.setAttribute('href',photos[cur].src);imA.setAttribute('preserveAspectRatio',photos[cur].align||'xMidYMid slice');imA.setAttribute('opacity',1);imB.setAttribute('opacity',0);imB.setAttribute('visibility','hidden');
   }
   setBg(palOf(cur),palOf(cur),1);
  }
  wm.setAttribute('transform',`translate(${x+w-26} ${y+28}) rotate(${((n/24)%360).toFixed(1)})`);
 });
}

/* 네온 커튼 오프닝 */
function curtain(s,c1,c2,accent){
 const L=s.el('g',{}),R=s.el('g',{});
 L.innerHTML=`<rect x="-40" width="1000" height="720" fill="${c1}"/><rect x="954" width="6" height="720" fill="${accent}"/>`;
 R.innerHTML=`<rect x="960" width="1000" height="720" fill="${c2}"/><rect x="960" width="6" height="720" fill="#4ef2b8"/>`;
 let t0=null;
 FX.push(n=>{const off=n===null;let t=1;if(!off){if(t0===null)t0=n;t=(n-t0-250)/900}
  [L,R].forEach(e=>e.setAttribute('visibility',t>=1?'hidden':'visible'));if(t>=1)return;const q=t<=0?0:t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
  L.setAttribute('transform','translate('+(-990*q).toFixed(1)+' 0)');R.setAttribute('transform','translate('+(990*q).toFixed(1)+' 0)')});
}
