/* F9. 프로미스나인 (fromis_9 · flover Editorial & Supersonic Neon) */
registerTheme('f9', function(){
 const s=stage('F9'),pk='#ff4fa3',pk2='#ff8ec7',mt='#4ef2b8',cy='#58dcff',lv='#b48eff',co='#ff8364',go='#ffd480';
 const wh='#faf7ff',mute='#b2a7d4',card='#151028',bd='#362b5c',gb='#0c081c',off='#251e42',rd='#ff2d63',dock='#0d091d';
 const O={mute,fg:wh},hasP=!!(CFG.photos&&CFG.photos.length);
 const topLine=s.grad(pk,mt,{x1:492,y1:20,x2:1896,y2:20});
 const botLine=s.grad(pk,mt,{x1:24,y1:596,x2:1896,y2:596});
 const logoG=s.grad(pk,mt,{x1:522,y1:38,x2:582,y2:98});
 // Layer 1: 적응형 3스톱 아우라 그라데이션 배경 + 거대 워터마크 + 별빛/클로버/네온 리본
 const bgP=(hasP&&CFG.photos[0].pal&&CFG.photos[0].pal.length===3)?CFG.photos[0].pal:['#0b0718','#170c2c','#0e172b'];
 const bgG=s.el('linearGradient',{id:'F9bg',x1:0,y1:0,x2:1920,y2:720,gradientUnits:'userSpaceOnUse'},s.el('defs',{}));
 const bgStops=[0,.5,1].map((off,i)=>s.el('stop',{offset:off,'stop-color':bgP[i]},bgG));
 s.raw(`<rect width="1920" height="720" fill="url(#F9bg)"/>`);
 s.raw(`<text x="1194" y="438" text-anchor="middle" font-family="var(--din)" font-weight="700" font-size="240" letter-spacing="12" fill="#fff" opacity="0.032">fromis_9</text>`);
 starfield(s,0,0,1920,720,[pk2,mt,lv,go],20);
 floverDrift(s,0,0,1920,720,[pk2,mt,lv],10);
 neonRibbon(s,124,22,2.2,pk,mt,'CPULOAD');
 neonRibbon(s,588,16,2.8,mt,lv,'RAMLOAD');
 // Layer 2-5: 상단 배너 + 4개 주얼 텔레메트리 카드 + 하단 유리 바 (불투명 카드로 전면 재합성 제거)
 const C=[['CPU','#ff4fa3','#ff85b3'],['GPU','#ff7e5f','#ff4fa3'],['VRAM','#b48eff','#ff5fa8'],['RAM','#4ef2b8','#58dcff']];
 const XS=[492,848,1204,1560],Y0=132;
 let m=`<rect x="492" y="20" width="1404" height="96" rx="20" fill="${card}" stroke="${bd}" stroke-width="2"/>`;
 m+=`<rect x="514" y="20" width="1360" height="3" rx="1.5" fill="${topLine}" opacity="0.9"/>`;
 m+=`<circle cx="552" cy="68" r="30" fill="#110b24" stroke="${logoG}" stroke-width="2.5"/>`;
 m+=`<path d="${cloverPath(25)}" transform="translate(552 68)" fill="${mt}" fill-opacity="0.34"/>`;
 XS.forEach((x,i)=>{
  const [,c1,c2]=C[i],tg=s.grad(c1,c2,{x1:x+20,y1:Y0+16,x2:x+110,y2:Y0+44}),bar=s.grad(c1,c2,{x1:x+20,y1:Y0,x2:x+316,y2:Y0});
  m+=`<rect x="${x}" y="${Y0}" width="336" height="448" rx="20" fill="${card}" stroke="${bd}" stroke-width="2"/>`;
  m+=`<rect x="${x+20}" y="${Y0}" width="296" height="3" rx="1.5" fill="${bar}" opacity="0.9"/>`;
  m+=`<rect x="${x+20}" y="${Y0+16}" width="90" height="28" rx="14" fill="${tg}"/>`;
  m+=`<rect x="${x+20}" y="${Y0+174}" width="296" height="110" rx="10" fill="${gb}"/>`;
  for(let t=1;t<=3;t++)m+=`<path d="M${x+20} ${Y0+174+t*27.5}h296" stroke="#1e1738" stroke-width="1.2"/>`;
 });
 m+=`<rect x="24" y="596" width="1872" height="104" rx="20" fill="${card}" stroke="${bd}" stroke-width="2"/>`;
 m+=`<rect x="44" y="596" width="1832" height="3" rx="1.5" fill="${botLine}" opacity="0.88"/>`;
 m+=`<path d="M466 614V682" stroke="#362b5c" stroke-width="2" stroke-linecap="round"/>`;
 m+=`<path d="${cloverPath(11)}" transform="translate(466 648)" fill="${mt}" stroke="${card}" stroke-width="2"/>`;
 s.raw(m);
 // 왼쪽 4:5 에디토리얼 포토카드 / 기본 플로봉 포스터
 if(hasP)photoStage(s,24,20,448,560,CFG.photos,CFG.photo_interval||15,bgStops);
 else posterStage(s,24,20,448,560,{pk,pk2,mt,cy,lv,co,go,wh,mute});
 // 상단 배너 텍스트 + f9 모노그램 + 티커 + 클로버 팬 3종
 const mono=s.txt(551,78,'f9',32,wh,{f:'var(--din)',w:700,a:'c',ls:-1});mono.setAttribute('font-style','italic');
 const wm=s.txt(596,68,'fromis',42,wh,B({ls:1.2})),wm9=s.el('tspan',{fill:pk});wm9.textContent='_9';wm.appendChild(wm9);
 const subT=s.txt(598,94,'프로미스나인 · ',15,pk2,{f:'"Malgun Gothic",sans-serif',w:700}),subM=s.el('tspan',{fill:mt});subM.textContent='flover EDITION';subT.appendChild(subM);
 eraTicker(s,960,31,492,74,{pk,pk2,mt,lv,co,go,wh,mute});
 [['CPU FAN','CPUFAN',1476,2200],['CASE 1','FAN1',1612,1800],['CASE 2','FAN2',1748,1800]].forEach(([l,k,fx,mxv],i)=>{
  cloverRotor(s,fx+24,68,15,k,mxv,[pk2,lv,mt][i],'#352a5c',{bg:dock,hot:[pk,lv,mt][i]});
  s.txt(fx+52,58,l,13,mute,CN);s.data(fx+52,88,k,25,wh,B());
 });
 // 1. CPU
 {const x=XS[0],y=Y0;
  s.txt(x+65,y+37,'CPU',18,wh,B({a:'c',ls:1}));s.txt(x+120,y+36,'PROCESSOR',14,mute,CN);
  s.data(x+20,y+122,'CPULOAD',74,wh,B());s.data(x+316,y+122,'CPUTEMP',46,pk2,B({a:'r'}));
  petalSeg(s,x+20,y+146,296,14,'CPULOAD',{c:pk,c2:co,bg:off,n:22,gap:4,tip:rd,tipAt:.85});
  s.chart(x+20,y+174,296,110,'CPULOAD',{fill:'rgba(255,79,163,0.22)',line:pk,lw:3.5,max:100});
  embers(s,x+20,y+174,296,110,'CPULOAD',100,pk2,20);dot(s,x+20,y+174,296,110,'CPULOAD',100,pk);
  equalizer(s,x+20,y+298,296,68,{bg:gb,c:mt,hot:pk,peak:go,gap:4});
  [['MHz','CPUCLOCK',x+20],['W','CPUPWR',x+108],['V','CPUV',x+192],['FAN','CPUFAN',x+316]].forEach(([l,k,sx],i)=>stat(s,sx,y+394,l,k,Object.assign({a:i===3?'r':'l',vs:26,dy:34,ls:16},O)));
  badge(s,x+240,y+10,76,'CPUTEMP',85,rd);alarm(s,cut(x,y,336,448,20),'CPUTEMP',85,rd);
 }
 // 2. GPU
 {const x=XS[1],y=Y0;
  s.txt(x+65,y+37,'GPU',18,wh,B({a:'c',ls:1}));s.txt(x+120,y+36,'GRAPHICS',14,mute,CN);
  s.data(x+20,y+122,'GPULOAD',74,wh,B());
  s.txt(x+232,y+86,'CORE',16,mute,mx(CN,{a:'r'}));s.data(x+316,y+88,'GPUTEMP',34,co,B({a:'r'}));
  s.txt(x+232,y+122,'HOT',16,mute,mx(CN,{a:'r'}));s.data(x+316,y+124,'HOT',34,'#ff4570',B({a:'r'}));
  petalSeg(s,x+20,y+146,296,14,'GPULOAD',{c:co,c2:pk,bg:off,n:22,gap:4,tip:rd,tipAt:.85});
  s.chart(x+20,y+174,296,110,'GPULOAD',{fill:'rgba(255,131,100,0.22)',line:co,lw:3.5,max:100});
  embers(s,x+20,y+174,296,110,'GPULOAD',100,go,20);dot(s,x+20,y+174,296,110,'GPULOAD',100,co);
  s.txt(x+20,y+316,'TDP',17,mute,CN);petalSeg(s,x+64,y+301,182,14,'TDP',{c:co,c2:pk,bg:off,n:14,gap:4});s.data(x+316,y+318,'TDP',26,wh,B({a:'r'}));
  cells(s,x+20,y+332,296,34,22,2,'GPULOAD',{c:co,c2:pk,bg:off,gap:3});
  [['MHz','GPUCLOCK',x+20],['W','GPUPWR',x+108],['V','GPUV',x+192],['FAN','GPUFAN',x+316]].forEach(([l,k,sx],i)=>stat(s,sx,y+394,l,k,Object.assign({a:i===3?'r':'l',vs:26,dy:34,ls:16},O)));
  badge(s,x+240,y+10,76,'HOT',90,rd);alarm(s,cut(x,y,336,448,20),'HOT',90,rd);
 }
 // 3. VRAM
 {const x=XS[2],y=Y0;
  s.txt(x+65,y+37,'VRAM',18,wh,B({a:'c',ls:1}));s.txt(x+120,y+36,'VIDEO MEM',14,mute,CN);
  s.data(x+20,y+122,'VLOAD',74,wh,B());s.data(x+316,y+122,'VTEMP',46,lv,B({a:'r'}));
  petalSeg(s,x+20,y+146,296,14,'VLOAD',{c:lv,c2:pk,bg:off,n:22,gap:4,tip:rd,tipAt:.85});
  s.chart(x+20,y+174,296,110,'VLOAD',{fill:'rgba(180,142,255,0.22)',line:lv,lw:3.5,max:100});
  embers(s,x+20,y+174,296,110,'VLOAD',100,pk2,20);dot(s,x+20,y+174,296,110,'VLOAD',100,lv);
  cells(s,x+20,y+298,296,68,18,3,'VLOAD',{c:lv,c2:pk,bg:off,gap:3.5});
  [['USED MB','VUSED',x+20],['MAX MB',null,x+132],['MEM MHz','GPUMCLK',x+316]].forEach(([l,k,sx],i)=>{
   if(k)stat(s,sx,y+394,l,k,Object.assign({a:i===2?'r':'l',vs:28,dy:34,ls:16},O));
   else{s.txt(sx,y+394,l,16,mute,CN);s.txt(sx,y+428,'10240',28,mute,B())}
  });
  badge(s,x+240,y+10,76,'VTEMP',95,rd);alarm(s,cut(x,y,336,448,20),'VTEMP',95,rd);
 }
 // 4. RAM (플로버 민트 시그니처 + 클로버 헤일로)
 {const x=XS[3],y=Y0;
  s.txt(x+65,y+37,'RAM',18,wh,B({a:'c',ls:1}));s.txt(x+120,y+36,'MEMORY',14,mute,CN);
  s.data(x+20,y+122,'RAMLOAD',74,wh,B());
  cloverHalo(s,x+268,y+90,36,'RAMLOAD',mt,cy,off);
  petalSeg(s,x+20,y+146,296,14,'RAMLOAD',{c:mt,c2:cy,bg:off,n:22,gap:4,tip:pk,tipAt:.85});
  s.chart(x+20,y+174,296,110,'RAMLOAD',{fill:'rgba(78,242,184,0.20)',line:mt,lw:3.5,max:100});
  embers(s,x+20,y+174,296,110,'RAMLOAD',100,mt,20);dot(s,x+20,y+174,296,110,'RAMLOAD',100,mt);
  cells(s,x+20,y+298,296,68,18,3,'RAMLOAD',{c:mt,c2:lv,bg:off,gap:3.5});
  [['USED MB','RUSED',x+20],['FREE MB','RFREE',x+102],['MHz','MEMCLK',x+184],['V','DIMMV',x+316]].forEach(([l,k,sx],i)=>stat(s,sx,y+394,l,k,Object.assign({a:i===3?'r':'l',vs:25,dy:34,ls:15},O)));
  alarm(s,cut(x,y,336,448,20),'RTEMP',60,rd);
 }
 // 하단 바: 시계, 날씨, 드라이브(플로버 민트), 온도, 네트워크
 s.data(46,664,'TIME',80,wh,B());seconds(s,48,674,386,11,lv,off,pk);
 s.data(266,632,'DATE',28,mute,CN);s.data(266,664,'DOW',22,wh,{f:'"Malgun Gothic",sans-serif',w:700});
 if(WX_ON)weather(s,492,649,wh,mute,{sun:go,moon:'#e2dcff',cloud:'#b8b0d8',rain:cy,snow:'#eef6ff',max:180});
 drives(s,896,646,480,{mute,fg:wh,bg:off,c:mt,hot:rd,spark:pk2});
 [['SSD','HDDTEMP'],['VRM','VRM'],['BOARD','BOARD']].forEach(([l,k],i)=>stat(s,1394+i*82,636,l,k,{mute,fg:wh,vs:32,dy:40,ls:17}));
 stat(s,1648,622,'DOWN','DOWN',{mute,fg:wh,vs:28,dy:30,ls:17});stat(s,1872,622,'UP','UP',{mute,fg:wh,vs:28,dy:30,ls:17,a:'r'});
 netgraph(s,1648,662,224,26,{bg:dock,down:pk,up:mt});
 curtain(s,'#0a0617','#130c29',pk);
 return s;
});
