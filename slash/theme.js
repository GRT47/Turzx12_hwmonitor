/* SLASH. 키네틱 슬래시 (Full-Height 7.6° Diagonal Blade Editorial Layout) */
registerTheme('slash', function(){
 const s=stage('SLS');
 const SLANT=96,H=720,bx=(xTop,y)=>xTop-SLANT*(y/H);
 const seam='#06070b',ylw='#f2dd26',ink='#0d0e13',inkM='#524b12';
 const b2='#101119',b3='#151824',b4='#0d0f18',wht='#eef1f6',wht2='#dfe4ec',whtM='#5b6474';
 const mg='#ff226c',cy='#00e5ff',vi='#a76eff',vi2='#d2baff',mt='#1ef296',rd='#ff2442',wh='#f6f8fc',mute='#8b95ad',dim='#1f2336';
 const O={mute,fg:wh},OL={mute:whtM,fg:ink};

 const blade=(xL,xR,fill)=>{
  const p=`M${xL} 0H${xR}L${xR-SLANT} ${H}H${Math.max(0,xL?xL-SLANT:0)}Z`;
  return `<path d="${p}" fill="${fill}"/>`;
 };
 const span=(xL0,y,h=0,pad=24)=>{const lx=bx(xL0,y)+pad,rx=bx(xL0+396,y+h)-pad;return [lx,rx-lx]};
 const spanR=(y,h=0,padL=24,padR=22)=>{const lx=bx(1588,y)+padL,rx=1920-padR;return [lx,rx-lx]};

 s.raw(`<defs>
  <pattern id="SLSh" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
   <rect width="8" height="16" fill="${ylw}"/>
  </pattern>
  <pattern id="SLSd" width="18" height="18" patternUnits="userSpaceOnUse">
   <rect width="18" height="18" fill="${wht}"/>
   <circle cx="3" cy="3" r="1.2" fill="#d0d6e0"/>
  </pattern>
 </defs><rect width="1920" height="720" fill="${seam}"/>`);

 // 5개 풀-하이트 사선 블레이드 (옐로우 / CPU / GPU / VRAM+RAM / 화이트)
 s.raw(`<path d="M0 0H336L240 720H0Z" fill="${ylw}"/>`
  +blade(352,748,b2)+blade(764,1160,b3)+blade(1176,1572,b4)
  +`<path d="M1588 0H1920V720H1492Z" fill="url(#SLSd)"/>`);

 // 사선 틈새를 가르는 4줄기 데이터 스트림
 stream(s,`M344 0L248 720`,{base:'#141720',c:ylw,c2:mg,w:4,f:()=>clamp((S.CPULOAD||0)/100,0,1)});
 stream(s,`M756 0L660 720`,{base:'#141720',c:mg,c2:cy,w:4,f:()=>clamp((S.GPULOAD||0)/100,0,1)});
 stream(s,`M1168 0L1072 720`,{base:'#141720',c:cy,c2:mt,w:4,f:()=>clamp((S.VLOAD||0)/100,0,1)});
 stream(s,`M1580 0L1484 720`,{base:'#141720',c:mt,c2:ylw,w:4,f:()=>clamp((S.RAMLOAD||0)/100,0,1)});

 // ===== BLADE 1: ACID YELLOW (거대 2단 적층 시계 + 에디토리얼 날씨 + 가동시간) =====
 {
  const hr=s.txt(20,148,'00',136,ink,B({ls:-2})),mn=s.txt(20,276,'00',136,ink,B({ls:-2})),sc=s.txt(282,108,'00',48,'#d8183a',B({a:'r'}));
  LIVE.push(()=>{const d=new Date(),z=n=>String(n).padStart(2,'0');hr.textContent=z(d.getHours());mn.textContent=z(d.getMinutes());sc.textContent=z(d.getSeconds())});
  s.data(282,172,'DATE',20,inkM,B({a:'r'}));
  s.data(282,206,'DOW',21,ink,{f:'"Malgun Gothic",sans-serif',w:700,a:'r'});
  s.raw(`<path d="M20 300H${(bx(336,300)-18).toFixed(1)}" stroke="${ink}" stroke-width="4"/>`);

  // 사선 블레이드 전용 적층형 날씨 위젯
  if(WX_ON){
   const g=s.el('g',{}),part=(t,h)=>{const e=s.el('g',{transform:t},g),c=s.el('g',{},e);c.innerHTML=h;e._in=c;return e};
   const base='translate(62 374)',rays=[0,45,90,135,180,225,270,315].map(a=>`<path d="M0 -24V-34" transform="rotate(${a})" stroke="#d95b00" stroke-width="5" stroke-linecap="round"/>`).join('');
   const sun=`<circle r="16" fill="#d95b00"/>`+rays,moon=`<path d="M10 -22A24 24 0 1 0 22 12A20 20 0 0 1 10 -22Z" fill="${ink}"/>`;
   const cloud=`<path d="M-26 22A15 15 0 0 1 -24 -8A20 20 0 0 1 13 -14A18 18 0 0 1 26 22Z" fill="#3a3d47"/>`;
   const P={sun:part(base,sun),moon:part(base,moon),sunS:part('translate(76 360) scale(.72)',sun),moonS:part('translate(76 360) scale(.8)',moon),
    cloud:part(base,cloud),cloudW:part('translate(62 364) scale(.92)',cloud),
    rain:part(base,[-14,2,18].map(a=>`<path d="M${a} 18l-7 18" stroke="#0068c9" stroke-width="5" stroke-linecap="round"/>`).join('')),
    snow:part(base,[-16,2,20].map((a,i)=>`<circle cx="${a}" cy="${i%2?32:24}" r="5" fill="#fff"/>`).join('')),
    fog:part(base,[20,30].map((y,i)=>`<path d="M${-24+i*8} ${y}h44" stroke="#3a3d47" stroke-width="5" stroke-linecap="round"/>`).join('')),
    bolt:part(base,'<path d="M4 8L-10 28H0L-6 44L16 20H4L10 8Z" fill="#d95b00"/>')};
   const wt=s.txt(256,396,'--',68,ink,B({a:'r'})),wn=s.txt(22,446,'',23,ink,{f:'"Malgun Gothic",sans-serif',w:700}),ws=s.txt(22,480,'',17,inkM,{f:'"Malgun Gothic",sans-serif',w:700});
   [wt,wn,ws].forEach(e=>g.appendChild(e));
   s.live(g,'날씨',()=>{
    const c=W.code,ok=Number.isFinite(W.temp)&&Number.isFinite(c),on=new Set();
    if(ok){if(c<=1)on.add(W.day?'sun':'moon');else if(c===2){on.add(W.day?'sunS':'moonS');on.add('cloud')}else if(c===3)on.add('cloud');
     else{on.add('cloudW');on.add(c<=48?'fog':c<=67||(c>=80&&c<=82)?'rain':c<=86?'snow':'bolt')}}
    for(const k in P)P[k].setAttribute('visibility',on.has(k)?'visible':'hidden');
    wt.textContent=ok?Math.round(W.temp)+'°':'--';wn.textContent=(W.city||'')+(ok?' '+(W.text||WTXT(c)):'');ws.textContent=ok?(W.sub||''):'';
    [[wn,23,228],[ws,17,224]].forEach(([e,z,mxW])=>{if(e._t===e.textContent||!e.isConnected)return;e._t=e.textContent;e.setAttribute('font-size',z);let L=0;try{L=e.getComputedTextLength()}catch(_){}if(L>mxW)e.setAttribute('font-size',(z*mxW/L).toFixed(1))});
   });
   const mv=(k,t,op)=>{P[k]._in.setAttribute('transform',t);P[k]._in.setAttribute('opacity',op===undefined?1:op)};
   FX.push(n=>{if(n===null){for(const k in P)mv(k,'');return}const sw=Math.sin(n/1400),rot='rotate('+((n/60)%360).toFixed(1)+')',f=(n/800)%1,f2=(n/2200)%1;
    mv('sun',rot);mv('sunS',rot);mv('moon','rotate('+(sw*6).toFixed(1)+')');mv('moonS','rotate('+(sw*6).toFixed(1)+')');
    const c='translate('+(sw*2.5).toFixed(2)+' 0)';mv('cloud',c);mv('cloudW',c);mv('fog','translate('+(-sw*4).toFixed(2)+' 0)');
    mv('rain','translate('+(-4*f).toFixed(2)+' '+(10*f-4).toFixed(2)+')',1-Math.abs(f-.4));mv('snow','translate('+(Math.sin(n/500)*3).toFixed(2)+' '+(9*f2-3).toFixed(2)+')',1-.7*f2);
    mv('bolt','',(n%2400<140||(n%2400>240&&n%2400<340))?.15:1)});
  }

  s.raw(`<path d="M20 510H${(bx(336,510)-18).toFixed(1)}" stroke="${ink}" stroke-width="3"/>`);
  s.txt(22,542,'UPTIME',14,inkM,CN);s.data(22,578,'UPTIME',26,ink,{f:'"Malgun Gothic",sans-serif',w:700});
  seconds(s,22,602,200,12,ink,'#c7b418','#d8183a');
  s.raw(`<rect x="22" y="640" width="194" height="44" fill="${ink}"/>`);
  s.txt(119,670,'SLASH // KINETIC',20,ylw,B({a:'c',ls:1.5}));
 }

 // ===== BLADE 2: CPU OBSIDIAN + MAGENTA (xTop: 352..748) =====
 {
  const [x0,w0]=span(352,20,42);
  s.raw(`<path d="M352 0H748L745.3 20H349.3Z" fill="${mg}"/>`);
  s.txt(x0,56,'01 // CPU',28,wh,B({ls:1.5}));
  const [x1,w1]=span(352,82,98);
  s.data(x1,158,'CPULOAD',86,wh,B());s.data(x1+w1,158,'CPUTEMP',44,mg,B({a:'r'}));
  seg(s,x1,172,w1,14,'CPULOAD',{c:mg,c2:'#ff75a4',bg:dim,skew:10,n:24,gap:3.5,tip:rd,tipAt:.86});
  const [x2,w2]=span(352,204,118);
  s.raw(`<rect x="${x2}" y="204" width="${w2}" height="118" fill="#0a0b12" stroke="#222536" stroke-width="1.2"/>`+[1,2,3].map(i=>`<path d="M${x2} ${204+i*29.5}h${w2}" stroke="#171926" stroke-width="1"/>`).join(''));
  s.chart(x2,204,w2,118,'CPULOAD',{fill:'rgba(255,34,108,0.22)',line:mg,lw:3.5,max:100});
  embers(s,x2,204,w2,118,'CPULOAD',100,'#ff7aa8',20);dot(s,x2,204,w2,118,'CPULOAD',100,mg);
  const [x3,w3]=span(352,338,124);
  s.txt(x3,354,'16-THREAD EQUALIZER',13,mute,mx(CN,{ls:1}));
  equalizer(s,x3,364,w3,96,{bg:'#0a0b12',c:mg,hot:ylw,peak:wh,gap:4});
  const [x4,w4]=span(352,484,82);
  [['MHz','CPUCLOCK',x4],['W','CPUPWR',x4+w4*.46],['V','CPUV',x4+w4]].forEach(([l,k,sx],i)=>stat(s,sx,508,l,k,Object.assign({a:i===2?'r':'l',vs:36,dy:42,ls:15},O)));
  const [x5,w5]=span(352,592,98);
  s.raw(`<path d="M${(x5-4).toFixed(1)} 582H${(x5+w5+4).toFixed(1)}" stroke="#242738" stroke-width="1.5"/>`);
  rotor(s,x5+40,642,36,'CPUFAN',2200,mg,'#2c3044',{bg:'#0a0b12',hot:rd});
  s.txt(x5+w5,622,'CPU FAN',15,mute,mx(CN,{a:'r'}));s.data(x5+w5,668,'CPUFAN',42,wh,B({a:'r'}));
  badge(s,x0+w0-76,22,76,'CPUTEMP',85,rd);alarm(s,`M356 4H744L648 716H260Z`,'CPUTEMP',85,rd);
 }

 // ===== BLADE 3: GPU GRAPHITE + CYAN (xTop: 764..1160) =====
 {
  const [x0,w0]=span(764,20,42);
  s.raw(`<path d="M764 0H1160L1157.3 20H761.3Z" fill="${cy}"/>`);
  s.txt(x0,56,'02 // GPU',28,wh,B({ls:1.5}));
  const [x1,w1]=span(764,82,98);
  s.data(x1,158,'GPULOAD',86,wh,B());
  s.txt(x1+w1-106,120,'CORE',15,mute,mx(CN,{a:'r'}));s.data(x1+w1,122,'GPUTEMP',36,cy,B({a:'r'}));
  s.txt(x1+w1-106,158,'HOT',15,mute,mx(CN,{a:'r'}));s.data(x1+w1,160,'HOT',36,ylw,B({a:'r'}));
  seg(s,x1,172,w1,14,'GPULOAD',{c:cy,c2:mt,bg:dim,skew:10,n:24,gap:3.5,tip:rd,tipAt:.86});
  const [x2,w2]=span(764,204,118);
  s.raw(`<rect x="${x2}" y="204" width="${w2}" height="118" fill="#0d101a" stroke="#222a3d" stroke-width="1.2"/>`+[1,2,3].map(i=>`<path d="M${x2} ${204+i*29.5}h${w2}" stroke="#192030" stroke-width="1"/>`).join(''));
  s.chart(x2,204,w2,118,'GPULOAD',{fill:'rgba(0,229,255,0.20)',line:cy,lw:3.5,max:100});
  embers(s,x2,204,w2,118,'GPULOAD',100,cy,20);dot(s,x2,204,w2,118,'GPULOAD',100,cy);
  const [x3,w3]=span(764,338,124);
  s.txt(x3,360,'TDP POWER',15,mute,CN);s.data(x3+w3,362,'TDP',28,cy,B({a:'r'}));
  seg(s,x3,372,w3,16,'TDP',{c:cy,c2:ylw,bg:dim,skew:8,n:22,gap:3.5,tip:rd,tipAt:.86});
  cells(s,x3,398,w3,60,22,2,'GPULOAD',{c:cy,c2:mt,bg:dim,gap:3});
  const [x4,w4]=span(764,484,82);
  [['MHz','GPUCLOCK',x4],['W','GPUPWR',x4+w4*.46],['V','GPUV',x4+w4]].forEach(([l,k,sx],i)=>stat(s,sx,508,l,k,Object.assign({a:i===2?'r':'l',vs:36,dy:42,ls:15},O)));
  const [x5,w5]=span(764,592,98);
  s.raw(`<path d="M${(x5-4).toFixed(1)} 582H${(x5+w5+4).toFixed(1)}" stroke="#262e42" stroke-width="1.5"/>`);
  rotor(s,x5+40,642,36,'GPULOAD',100,cy,'#2c364d',{bg:'#0d101a',hot:rd});
  s.txt(x5+w5,622,'GPU FAN',15,mute,mx(CN,{a:'r'}));s.data(x5+w5,668,'GPUFAN',42,wh,B({a:'r'}));
  badge(s,x0+w0-76,22,76,'HOT',90,rd);alarm(s,`M768 4H1156L1060 716H672Z`,'HOT',90,rd);
 }

 // ===== BLADE 4: DUAL MEMORY (TOP VRAM 로드% 주/온도 부 + BOTTOM RAM) (xTop: 1176..1572) =====
 {
  const [x0,w0]=span(1176,20,42);
  s.raw(`<path d="M1176 0H1572L1569.3 20H1173.3Z" fill="${vi}"/>`);
  s.txt(x0,56,'03 // VRAM',26,wh,B({ls:1.4}));
  const [x1,w1]=span(1176,72,88);
  s.data(x1,134,'VLOAD',68,wh,B());s.data(x1+w1,134,'VTEMP',38,vi2,B({a:'r'}));
  seg(s,x1,148,w1,12,'VLOAD',{c:vi,c2:mg,bg:dim,skew:8,n:22,gap:3.5,tip:rd,tipAt:.86});
  const [x2,w2]=span(1176,174,102);
  s.raw(`<rect x="${x2}" y="174" width="${w2}" height="102" fill="#090a13" stroke="#22233b" stroke-width="1.2"/>`+[1,2,3].map(i=>`<path d="M${x2} ${174+i*25.5}h${w2}" stroke="#17192d" stroke-width="1"/>`).join(''));
  s.chart(x2,174,w2,102,'VLOAD',{fill:'rgba(167,110,255,0.22)',line:vi,lw:3,max:100});
  embers(s,x2,174,w2,102,'VLOAD',100,vi2,16);dot(s,x2,174,w2,102,'VLOAD',100,vi);
  const [x2b,w2b]=span(1176,288,46);
  s.data(x2b+76,326,'VUSED',28,wh,B({a:'r'}));s.txt(x2b+82,326,'/ 10240 MB',16,mute,CN);
  s.txt(x2b+w2b,302,'MEM MHz',13,mute,mx(CN,{a:'r'}));s.data(x2b+w2b,330,'GPUMCLK',26,vi2,B({a:'r'}));
  badge(s,x0+w0-76,22,76,'VTEMP',95,rd);alarm(s,`M1180 4H1568L1522 346H1134Z`,'VTEMP',95,rd);

  // 민트/바이올렛 사선 내부 분리선
  const spL=bx(1176,352),spR=bx(1572,352);
  s.raw(`<rect x="${(spL+10).toFixed(1)}" y="352" width="376" height="6" fill="${mt}"/>`);

  // 하단 04 // RAM
  const [x3,w3]=span(1176,374,36);
  s.txt(x3,404,'04 // RAM',26,wh,B({ls:1.4}));
  const [x4,w4]=span(1176,418,86);
  s.data(x4,478,'RAMLOAD',68,wh,B());
  s.data(x4+w4-84,478,'RUSED',28,mt,B({a:'r'}));s.txt(x4+w4-78,478,'/ 32690 MB',15,mute,CN);
  seg(s,x4,490,w4,12,'RAMLOAD',{c:mt,c2:cy,bg:dim,skew:8,n:22,gap:3.5,tip:ylw,tipAt:.88});
  const [x5,w5]=span(1176,516,90);
  cells(s,x5,516,w5,88,20,4,'RAMLOAD',{c:mt,c2:cy,bg:dim,gap:3});
  const [x6,w6]=span(1176,622,76);
  [['FREE MB','RFREE',x6],['MHz','MEMCLK',x6+w6*.46],['DIMM V','DIMMV',x6+w6]].forEach(([l,k,sx],i)=>stat(s,sx,640,l,k,Object.assign({a:i===2?'r':'l',vs:32,dy:38,ls:14},O)));
 }

 // ===== BLADE 5: TECHNICAL ALABASTER WHITE (팬 + 보드온도 + 수직 6드라이브 + 네트워크) =====
 {
  const [x0,w0]=spanR(20,40);
  s.raw(`<path d="M1588 0H1920V20H1585.3Z" fill="${ink}"/>`);
  s.txt(x0,54,'05 // SYSTEM',24,ink,B({ls:1.4}));
  const [x1,w1]=spanR(68,66);
  rotor(s,x1+24,98,21,'FAN1',1800,'#374050','#b8c2d0',{bg:wht2,hot:rd});
  s.txt(x1+54,90,'CASE 1',13,whtM,CN);s.data(x1+54,116,'FAN1',24,ink,B());
  rotor(s,x1+w1*.52+22,98,21,'FAN2',1800,'#374050','#b8c2d0',{bg:wht2,hot:rd});
  s.txt(x1+w1*.52+52,90,'CASE 2',13,whtM,CN);s.data(x1+w1*.52+52,116,'FAN2',24,ink,B());
  const [x2,w2]=spanR(146,54);
  [['SSD','HDDTEMP',x2],['VRM','VRM',x2+w2*.42],['BOARD','BOARD',x2+w2]].forEach(([l,k,sx],i)=>stat(s,sx,162,l,k,Object.assign({a:i===2?'r':'l',vs:28,dy:34,ls:13},OL)));

  // 수직 6-드라이브 스택 (슬래시 전용 세로 배치)
  const [x3,w3]=spanR(218,32);
  s.raw(`<path d="M${(x3-4).toFixed(1)} 214H1900" stroke="#c7cfd9" stroke-width="2"/>`);
  s.txt(x3,242,'STORAGE ARRAY',17,ink,B({ls:1}));
  const rw=s.txt(1900,242,'R 0  W 0 MB',14,whtM,mx(CN,{a:'r'}));
  LIVE.push(()=>{const r=D.DREAD,w=D.DWRITE;rw.textContent='R '+(Number.isFinite(r)?r:'--')+'  W '+(Number.isFinite(w)?w:'--')+' MB'});

  const N=6,rowH=38,rows=[];
  for(let i=0;i<N;i++){
   const y=256+i*rowH,[lx,lw]=spanR(y,28);
   const g=s.el('g',{}),pill=s.el('rect',{x:lx,y:y+2,width:28,height:24,rx:4,fill:ink},g);
   const nm=s.txt(lx+14,y+19,'',15,ylw,B({a:'c'})),bx0=lx+36,bw=lw-96;
   const track=s.el('rect',{x:bx0,y:y+8,width:bw,height:12,rx:3,fill:'#d4dbe6'},g);
   const fill=s.el('rect',{x:bx0,y:y+8,width:1,height:12,rx:3,fill:'#202736'},g);
   const spk=s.el('rect',{y:y+8,width:12,height:12,rx:2,fill:mg},g);
   const pctTxt=s.txt(lx+lw,y+21,'',20,ink,B({a:'r'}));
   g.appendChild(nm);g.appendChild(pctTxt);
   rows.push({g,nm,fill,spk,pctTxt,bx0,bw});
  }
  s.live(rows[0].g,'드라이브',()=>rows.forEach((r,i)=>{
   const d=ARR.drives[i],on=!!d;r.g.setAttribute('visibility',on?'visible':'hidden');
   if(!on)return;
   r.nm.textContent=d[0];r.pctTxt.textContent=Math.round(d[1])+'%';
   const L=r.bw*clamp(d[1]/100,0,1);r.fill.setAttribute('width',Math.max(2,L).toFixed(1));
   r.fill.setAttribute('fill',d[1]>=90?rd:d[1]>=75?'#d95b00':'#1e2736');
   const io=clamp(((S.DREAD||0)+(S.DWRITE||0))/200,0,1),f=((NOW/(2400-io*1700)+i*.17)%1);
   r.spk.setAttribute('x',(r.bx0+f*Math.max(0,L-12)).toFixed(1));
   r.spk.setAttribute('opacity',ANIM?(Math.sin(f*Math.PI)*.9).toFixed(2):0);
  }));

  // 하단 네트워크 (가장 넓은 화이트 영역)
  const [x4,w4]=spanR(498,196);
  s.raw(`<path d="M${(x4-4).toFixed(1)} 494H1900" stroke="#c7cfd9" stroke-width="2"/>`);
  s.txt(x4,522,'NETWORK LINK',17,ink,B({ls:1}));
  stat(s,x4,548,'DOWN KB/s','DOWN',{mute:whtM,fg:mg,vs:32,dy:36,ls:13});
  stat(s,1900,548,'UP KB/s','UP',{mute:whtM,fg:'#00859c',vs:32,dy:36,ls:13,a:'r'});
  netgraph(s,x4,598,w4,98,{bg:'#dce2ec',down:mg,up:'#00859c'});
 }

 // 사선 오프닝 커튼
 {
  const L=s.el('g',{}),R=s.el('g',{});
  L.innerHTML=`<path d="M-40 0H1030L934 720H-40Z" fill="${ink}"/><path d="M1006 0H1032L936 720H910Z" fill="url(#SLSh)"/>`;
  R.innerHTML=`<path d="M1030 0H1960V720H934Z" fill="#141620"/><path d="M1030 0H1056L960 720H934Z" fill="${mg}"/>`;
  let t0=null;
  FX.push(n=>{const off=n===null;let t=1;if(!off){if(t0===null)t0=n;t=(n-t0-280)/950}
   [L,R].forEach(e=>e.setAttribute('visibility',t>=1?'hidden':'visible'));if(t>=1)return;
   const q=t<=0?0:t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
   L.setAttribute('transform',`translate(${(-1080*q).toFixed(1)} 0)`);
   R.setAttribute('transform',`translate(${(1080*q).toFixed(1)} 0)`);
  });
 }

 flow(s,'SLSh');
 return s;
});
