/* APEX. 에이펙스 콕핏 (Motorsport / F1 Digital Telemetry Cluster) */
registerTheme('apex', function(){
 const s=stage('APX');
 const bg='#080a0e',card='#10141c',card2='#0b0e14',bd='#232b3b';
 const wh='#f5f7fb',mute='#8290a8',dim='#202736';
 const cy='#00e5ff',am='#ffb000',or='#ff6b00',rd='#ff2442',em='#00e676',vi='#a77dff',vi2='#d0b8ff';
 const O={mute,fg:wh};

 // 카본 위브 패턴 + 해저드 스트라이프 패턴
 s.raw(`<defs>
  <pattern id="APXc" width="12" height="12" patternUnits="userSpaceOnUse">
   <rect width="12" height="12" fill="${bg}"/>
   <path d="M0 6L6 0H12L0 12ZM6 12L12 6V12Z" fill="#0d1118"/>
  </pattern>
  <pattern id="APXh" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
   <rect width="8" height="16" fill="${am}"/>
  </pattern>
 </defs><rect width="1920" height="720" fill="url(#APXc)"/>`);

 // 관로를 흐르는 텔레메트리 데이터
 stream(s,'M16 89H1904',{base:'#161c26',c:cy,c2:am,f:()=>clamp(((S.CPULOAD||0)+(S.GPULOAD||0))/200,0,1)});
 stream(s,'M1904 599H16',{base:'#161c26',c:vi,c2:em,f:()=>clamp(((S.VLOAD||0)+(S.RAMLOAD||0))/200,0,1)});
 stream(s,'M620 96V592',{base:'#161c26',c:cy,c2:vi,f:()=>clamp((S.CPULOAD||0)/100,0,1)});
 stream(s,'M1300 592V96',{base:'#161c26',c:am,c2:em,f:()=>clamp((S.GPULOAD||0)/100,0,1)});

 // 270도 타코미터 다이얼 (외부 호 + 눈금 + 부드러운 바늘 회전 + 중앙 허브)
 function tachDial(cx,cy0,R,k,title,o){
  const N=36,rArc=R-21,rTick=R-42,pt=(r,deg)=>{const a=deg*Math.PI/180;return [(cx+r*Math.cos(a)).toFixed(1),(cy0+r*Math.sin(a)).toFixed(1)]};
  const g=s.el('g',{});
  s.el('circle',{cx,cy:cy0,r:R,fill:'#0b0e15',stroke:'#273042','stroke-width':2.5},g);
  s.el('circle',{cx,cy:cy0,r:R-7,fill:'#0d111a',stroke:'#18202e','stroke-width':1.5},g);
  s.el('path',{d:`M${pt(R-35,135).join(' ')}A${R-35} ${R-35} 0 1 1 ${pt(R-35,405).join(' ')}`,fill:'none',stroke:'#1b2232','stroke-width':1.5},g);
  const segs=[];
  for(let i=0;i<N;i++){
   const a1=135+i*(270/N)+1.1,a2=135+(i+1)*(270/N)-1.1;
   segs.push(s.el('path',{d:`M${pt(rArc,a1).join(' ')}A${rArc} ${rArc} 0 0 1 ${pt(rArc,a2).join(' ')}`,fill:'none','stroke-width':15,stroke:'#181e2b'},g));
  }
  for(let t=0;t<=20;t++){
   const deg=135+t*(270/20),maj=t%2===0;
   const [x1,y1]=pt(R-35,deg),[x2,y2]=pt(R-35-(maj?11:6),deg);
   s.el('path',{d:`M${x1} ${y1}L${x2} ${y2}`,stroke:t>=17?rd:maj?'#93a1b8':'#3d495e','stroke-width':maj?2.2:1.4},g);
   if(t%4===0){
    const [lx,ly]=pt(rTick-13,deg);
    const lb=s.txt(lx,Number(ly)+5,String(t*5),13,t>=16?rd:'#7d8ba3',CN);
    lb.setAttribute('text-anchor','middle');
    g.appendChild(lb);
   }
  }
  const nd=s.el('g',{transform:`rotate(-135 ${cx} ${cy0})`},g);
  s.el('polygon',{points:`${cx-4.5},${cy0-68} ${cx+4.5},${cy0-68} ${cx+1.5},${cy0-(R-12)} ${cx-1.5},${cy0-(R-12)}`,fill:o.needle},nd);
  s.el('circle',{cx,cy:cy0,r:70,fill:'#0c1018',stroke:'#293347','stroke-width':2.5},g);
  s.el('circle',{cx,cy:cy0,r:62,fill:'none',stroke:o.c1,'stroke-opacity':.35,'stroke-width':1.5},g);
  const tt=s.txt(cx,cy0-20,title,14,mute,mx(CN,{a:'c',ls:1.4}));g.appendChild(tt);
  const dv=s.data(cx,cy0+28,k,52,wh,B({a:'c'}));g.appendChild(dv);
  const cap=s.txt(cx,cy0+122,'0 — 100%',13,'#58657c',mx(CN,{a:'c',ls:1}));g.appendChild(cap);
  let ph=0;
  s.live(g,'타코미터',()=>{
   const v=clamp((S[k]||0)/100,0,1),m=Math.round(v*N);
   ph+=DT*(.35+v*1.1);const hd=(ph%1)*(N*1.25);
   segs.forEach((p,i)=>{
    const on=i<m,col=i>=N*.84?o.red:i>=N*.64?o.c2:o.c1;
    p.setAttribute('stroke',on?col:'#181e2b');
    p.setAttribute('opacity',on&&ANIM?(.70+.30*Math.max(0,1-Math.abs(hd-i)/(N*.15))).toFixed(2):1);
   });
   nd.setAttribute('transform',`rotate(${(-135+v*270).toFixed(1)} ${cx} ${cy0})`);
  },[cx-R,cy0-R,2*R,2*R]);
 }

 // F1 시프트 라이트 바 (CPU/GPU 최고 부하 기준)
 function shiftBar(x,y,w,h){
  const N=24,gap=5,bw=(w-gap*(N-1))/N,sk=7,g=s.el('g',{}),ps=[];
  for(let i=0;i<N;i++){
   const a=x+i*(bw+gap);
   ps.push(s.el('path',{d:`M${(a+sk).toFixed(1)} ${y}h${bw.toFixed(1)}l${-sk} ${h}h${(-bw).toFixed(1)}Z`,fill:'#181e2b'},g));
  }
  const pkTxt=s.txt(x+w,y-10,'PEAK --%',14,mute,mx(CN,{a:'r',ls:.8}));
  g.appendChild(pkTxt);
  s.live(g,'시프트바',()=>{
   const peak=Math.max(S.CPULOAD||0,S.GPULOAD||0),v=clamp(peak/100,0,1),m=Math.round(v*N);
   const flash=ANIM&&peak>=88&&(Math.floor(NOW/140)%2===0);
   pkTxt.textContent='SYS PEAK '+(Number.isFinite(peak)?Math.round(peak)+'%':'--%');
   pkTxt.setAttribute('fill',peak>=85?rd:peak>=65?am:cy);
   ps.forEach((p,i)=>{
    const on=i<m,c=i<10?em:i<17?am:rd;
    p.setAttribute('fill',flash?rd:on?c:'#181f2c');
   });
  },[x,y,w,h]);
 }

 // 1. 상단 헤더 & F1 시프트 라이트 바
 s.raw(plate(20,12,472,70,16,card,bd)+plate(506,12,908,70,16,card,bd)+plate(1428,12,472,70,16,card,bd));
 s.raw(`<rect x="520" y="38" width="880" height="36" rx="6" fill="${card2}" stroke="#1c2331" stroke-width="1.5"/>`);
 s.data(38,57,'TIME',52,wh,B());
 s.data(188,35,'DATE',21,mute,CN);s.data(188,58,'DOW',17,wh,{f:'"Malgun Gothic",sans-serif',w:700});
 s.txt(322,34,'UPTIME',14,mute,CN);s.data(322,58,'UPTIME',18,cy,{f:'"Malgun Gothic",sans-serif',w:700});
 seconds(s,38,67,436,7,cy,'#1b2230',am);
 s.txt(526,31,'APEX // DIGITAL TELEMETRY CLUSTER',14,mute,mx(CN,{ls:1.5}));
 shiftBar(526,44,868,24);
 [['CPU FAN','CPUFAN',1472,2200],['CASE 1','FAN1',1624,1800],['CASE 2','FAN2',1776,1800]].forEach(([l,k,cx,mxv],i)=>{
  rotor(s,cx,47,20,k,mxv,[cy,am,em][i],'#2c3547',{bg:card2,hot:rd});
  s.txt(cx+32,39,l,13,mute,CN);s.data(cx+32,65,k,24,wh,B());
 });

 // 2. 왼쪽 날개: CPU 콕핏 포드 (x:20..612, y:96..592)
 s.raw(plate(20,96,592,496,24,card,bd)+`<rect x="44" y="96" width="210" height="4" fill="${cy}"/>`);
 s.raw(`<rect x="396" y="154" width="192" height="92" rx="10" fill="${card2}" stroke="#1f2736" stroke-width="1.5"/>`);
 s.raw(`<rect x="396" y="258" width="192" height="114" rx="8" fill="${card2}" stroke="#1f2736" stroke-width="1.5"/>`+[1,2,3].map(i=>`<path d="M396 ${258+i*28.5}h192" stroke="#181f2c" stroke-width="1.2"/>`).join(''));
 [384,416,448].forEach(ry=>s.raw(`<rect x="396" y="${ry}" width="192" height="28" rx="6" fill="${card2}" stroke="#1a2230" stroke-width="1.2"/>`));
 s.txt(44,136,'CPU',32,wh,B({ls:1.5}));s.txt(116,134,'PROCESSOR',15,mute,mx(CN,{ls:1}));
 tachDial(212,314,154,'CPULOAD','CPU LOAD',{c1:cy,c2:am,red:rd,needle:cy});
 s.txt(410,178,'CORE TEMP',15,mute,CN);s.data(574,218,'CPUTEMP',46,am,B({a:'r'}));
 seg(s,410,228,164,8,'CPUTEMP',{c:am,c2:rd,bg:dim,n:16,gap:3,tip:rd,tipAt:.82});
 s.chart(396,258,192,114,'CPULOAD',{fill:'rgba(0,229,255,0.20)',line:cy,lw:3,max:100});
 embers(s,396,258,192,114,'CPULOAD',100,cy,18);dot(s,396,258,192,114,'CPULOAD',100,cy);
 [['MHz','CPUCLOCK',384],['W','CPUPWR',416],['V','CPUV',448]].forEach(([l,k,ry])=>{
  s.txt(410,ry+20,l,15,mute,CN);s.data(576,ry+22,k,24,wh,B({a:'r',unit:false}));
 });
 equalizer(s,42,492,548,80,{bg:card2,c:cy,hot:rd,peak:am,gap:5});
 badge(s,504,106,84,'CPUTEMP',85,rd);alarm(s,cut(20,96,592,496,24),'CPUTEMP',85,rd);

 // 3. 오른쪽 날개: GPU 부스트 포드 (x:1308..1900, y:96..592)
 s.raw(plate(1308,96,592,496,24,card,bd)+`<rect x="1332" y="96" width="210" height="4" fill="${am}"/>`);
 s.raw(`<rect x="1332" y="154" width="192" height="92" rx="10" fill="${card2}" stroke="#1f2736" stroke-width="1.5"/>`);
 s.raw(`<rect x="1332" y="258" width="192" height="114" rx="8" fill="${card2}" stroke="#1f2736" stroke-width="1.5"/>`+[1,2,3].map(i=>`<path d="M1332 ${258+i*28.5}h192" stroke="#181f2c" stroke-width="1.2"/>`).join(''));
 [384,416,448].forEach(ry=>s.raw(`<rect x="1332" y="${ry}" width="192" height="28" rx="6" fill="${card2}" stroke="#1a2230" stroke-width="1.2"/>`));
 s.txt(1332,136,'GPU',32,wh,B({ls:1.5}));s.txt(1408,134,'GRAPHICS',15,mute,mx(CN,{ls:1}));
 tachDial(1708,314,154,'GPULOAD','GPU LOAD',{c1:am,c2:or,red:rd,needle:am});
 s.txt(1346,192,'CORE',16,mute,CN);s.data(1510,194,'GPUTEMP',34,am,B({a:'r'}));
 s.txt(1346,232,'HOT',16,mute,CN);s.data(1510,234,'HOT',34,rd,B({a:'r'}));
 s.chart(1332,258,192,114,'GPULOAD',{fill:'rgba(255,176,0,0.20)',line:am,lw:3,max:100});
 embers(s,1332,258,192,114,'GPULOAD',100,am,18);dot(s,1332,258,192,114,'GPULOAD',100,am);
 [['MHz','GPUCLOCK',384],['W','GPUPWR',416],['V','GPUV',448]].forEach(([l,k,ry])=>{
  s.txt(1346,ry+20,l,15,mute,CN);s.data(1512,ry+22,k,24,wh,B({a:'r',unit:false}));
 });
 s.txt(1332,508,'TDP BOOST',16,mute,CN);s.data(1676,510,'TDP',26,am,B({a:'r'}));
 seg(s,1332,518,344,16,'TDP',{c:am,c2:or,bg:dim,n:22,gap:3.5,tip:rd,tipAt:.86});
 cells(s,1332,544,344,28,28,1,'GPULOAD',{c:am,c2:or,bg:dim,gap:3});
 rotor(s,1738,534,32,'GPULOAD',100,am,'#2e3748',{bg:card2,hot:rd});
 s.txt(1874,518,'GPU FAN',15,mute,mx(CN,{a:'r'}));s.data(1874,558,'GPUFAN',34,wh,B({a:'r'}));
 badge(s,1792,106,84,'HOT',90,rd);alarm(s,cut(1308,96,592,496,24),'HOT',90,rd);

 // 4. 중앙 MFD 타워: VRAM (로드% 주 / 온도°C 부) + RAM + 네트워크 (x:628..1292)
 // 4-1. VRAM (y:96..272)
 s.raw(plate(628,96,664,176,18,card,bd)+`<rect x="650" y="96" width="160" height="4" fill="${vi}"/>`);
 s.raw(`<rect x="992" y="114" width="278" height="140" rx="8" fill="${card2}" stroke="#1f2736" stroke-width="1.5"/>`+[1,2,3].map(i=>`<path d="M992 ${114+i*35}h278" stroke="#181f2c" stroke-width="1.2"/>`).join(''));
 s.txt(650,134,'VRAM',28,wh,B({ls:1.2}));s.txt(744,132,'LOAD',16,vi2,CN);
 s.data(650,190,'VLOAD',56,wh,B());s.data(970,190,'VTEMP',36,vi2,B({a:'r'}));
 seg(s,650,202,320,14,'VLOAD',{c:vi,c2:vi2,bg:dim,skew:8,n:24,gap:3.5,tip:rd,tipAt:.86});
 s.data(730,248,'VUSED',28,wh,B({a:'r'}));s.txt(738,248,'/ 10240 MB',18,mute,CN);
 s.txt(876,248,'MEM',15,mute,mx(CN,{a:'r'}));s.data(970,248,'GPUMCLK',26,vi2,B({a:'r'}));
 s.chart(992,114,278,140,'VLOAD',{fill:'rgba(167,125,255,0.22)',line:vi,lw:3,max:100});
 embers(s,992,114,278,140,'VLOAD',100,vi2,18);dot(s,992,114,278,140,'VLOAD',100,vi);
 badge(s,892,104,78,'VTEMP',95,rd);alarm(s,cut(628,96,664,176,18),'VTEMP',95,rd);

 // 4-2. RAM (y:284..446)
 s.raw(plate(628,284,664,162,18,card,bd)+`<rect x="650" y="284" width="160" height="4" fill="${em}"/>`);
 s.txt(650,320,'RAM',28,wh,B({ls:1.2}));s.txt(722,318,'MEMORY',15,em,CN);
 s.data(650,372,'RAMLOAD',54,wh,B());
 s.data(874,368,'RUSED',28,em,B({a:'r'}));s.txt(880,368,'/ 32690 MB',17,mute,CN);
 seg(s,650,382,320,14,'RAMLOAD',{c:em,c2:cy,bg:dim,skew:8,n:24,gap:3.5,tip:am,tipAt:.88});
 [['FREE MB','RFREE',650],['MHz','MEMCLK',794],['DIMM V','DIMMV',970]].forEach(([l,k,sx],i)=>stat(s,sx,414,l,k,Object.assign({a:i===2?'r':'l',vs:24,dy:24,ls:13},O)));
 cells(s,992,302,278,126,18,6,'RAMLOAD',{c:em,c2:cy,bg:dim,gap:3});

 // 4-3. NETWORK (y:458..592)
 s.raw(plate(628,458,664,134,18,card,bd)+`<rect x="650" y="458" width="160" height="4" fill="${cy}"/>`);
 s.txt(650,492,'NETWORK',22,wh,B({ls:1.2}));s.txt(768,491,'LINK I/O',14,mute,CN);
 stat(s,650,524,'DOWN KB/s','DOWN',{mute,fg:cy,vs:34,dy:40,ls:16});
 stat(s,868,524,'UP KB/s','UP',{mute,fg:am,vs:34,dy:40,ls:16,a:'r'});
 netgraph(s,890,472,380,106,{bg:card2,down:cy,up:am});

 // 5. 하단 피트월 바: 날씨, 드라이브, 보드 온도, 디스크 I/O (x:20..1900, y:606..706)
 s.raw(plate(20,606,1880,100,20,card,bd)+`<path d="M440 606H456L436 706H420Z" fill="url(#APXh)"/>`);
 if(WX_ON)weather(s,42,656,wh,mute,{sun:am,moon:'#cfd8ff',cloud:'#8c9bb3',rain:cy,snow:'#eef6ff',max:175});
 drives(s,WX_ON?478:48,652,WX_ON?710:1120,{mute,fg:wh,bg:dim,c:cy,hot:rd,spark:am});
 [['SSD','HDDTEMP'],['VRM','VRM'],['BOARD','BOARD'],['READ MB','DREAD'],['WRITE MB','DWRITE']].forEach(([l,k],i)=>stat(s,1222+i*134,642,l,k,{mute,fg:wh,vs:34,dy:42,ls:16}));

 flow(s,'APXh');doors(s,card2,'APXh',am);
 return s;
});
