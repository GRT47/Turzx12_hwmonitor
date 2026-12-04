/* H5. 섀도 아머 */
function themeH5(){
 const s=stage('H5'),bg='#14171b',pl='#22272e',wh='#f2f5f7',mute='#8e99a5',or='#ff6a26',rd='#ff2f2f',tr='#363d46',lm='#59636d',O={mute,fg:wh},OL={mute:lm,fg:bg};
 const load=k=>()=>clamp((S[k]||0)/100,0,1);
 let m=hatch('H5h',or)+`<rect width="1920" height="720" fill="${bg}"/>`;
 s.raw(m);
 // 판 사이를 흐르는 데이터
 stream(s,'M430 14H1154V304H1900',{base:'#2a2f36',c:or,c2:'#ffd0b4',f:load('GPULOAD')});
 stream(s,'M430 412H1154V592H1900',{base:'#2a2f36',c:'#e9eef2',c2:or,f:load('CPULOAD')});
 stream(s,'M1154 304V412',{base:'#2a2f36',c:or,f:load('VLOAD')});
 stream(s,'M430 708H1904V14H1154',{base:'#2a2f36',c:'#7b8794',c2:or,f:()=>.1,rev:true});
 m=`<path d="M0 0H400L330 720H0Z" fill="${wh}"/><path d="M400 0H424L354 720H330Z" fill="url(#H5h)"/>`;
 m+=plate(452,28,690,372,36,pl)+plate(452,424,690,156,28,pl)+plate(1166,28,722,264,30,pl)+plate(1166,316,722,264,30,pl)+plate(452,604,1436,92,22,wh);
 m+=`<rect x="488" y="28" width="180" height="9" fill="${or}"/><rect x="480" y="424" width="120" height="9" fill="${wh}"/><rect x="1196" y="28" width="120" height="9" fill="${wh}"/><rect x="1196" y="316" width="120" height="9" fill="${wh}"/>`;
 m+=`<path d="M1580 48V272M1580 336V560" stroke="#3a424c" stroke-width="2"/><path d="M36 230H366M36 486H342" stroke="#cdd5dc" stroke-width="2"/>`;
 s.raw(m);
 // 왼쪽: 시계, 네트워크, 팬
 s.data(34,130,'TIME',136,bg,B());
 seconds(s,38,148,322,22,'#8b96a1','#d5dce2',or);
 s.data(38,212,'DATE',36,lm,CN);s.data(362,212,'DOW',30,bg,{f:'"Malgun Gothic",sans-serif',w:700,a:'r'});
 stat(s,38,262,'DOWN KB/s','DOWN',Object.assign({vs:52,dy:50,ls:26},OL));stat(s,352,262,'UP KB/s','UP',Object.assign({vs:52,dy:50,ls:26,a:'r'},OL));
 netgraph(s,38,328,312,140,{bg:'#e3e9ee',down:or,up:'#5d6a78'});
 [['CPU FAN','CPUFAN',84,2200],['CASE 1','FAN1',186,1800],['CASE 2','FAN2',282,1800]].forEach(([l,k,x,mxv])=>{rotor(s,x,552,38,k,mxv,'#4a5561','#c3ccd4',{bg:'#e3e9ee',hot:or});s.txt(x,630,l,22,lm,mx(CN,{a:'c'}));s.data(x,672,k,38,bg,B({a:'c'}))});
 s.txt(38,706,'UPTIME',20,lm,CN);s.data(106,706,'UPTIME',20,bg,{f:'"Malgun Gothic",sans-serif',w:700});
 // VRAM 반응로
 reactor(s,632,220,138,{c:or,hot:rd,core:'#171b20',dim:'#56606b',bg:tr,spark:'#ffd7c0',k1:'VLOAD',k2:'VTEMP',k2c:'#e9eef2',max:100});
 s.txt(632,178,'VRAM LOAD',22,mute,mx(CN,{a:'c',ls:1}));s.data(632,246,'VLOAD',64,wh,B({a:'c'}));
 s.txt(806,92,'VRAM',50,wh,B({ls:3}));s.data(1106,96,'VTEMP',74,or,B({a:'r'}));
 seg(s,806,116,290,28,'VTEMP',{c:or,bg:tr,skew:10,n:22,tip:rd,tipAt:.88});
 s.data(924,190,'VUSED',44,wh,B({a:'r'}));s.txt(936,190,'/ 10240 MB',30,mute,CN);
 s.raw(`<rect x="806" y="210" width="300" height="112" fill="#191d22"/>`+[0,1,2,3].map(i=>`<path d="M806 ${210+i*37.3}h300" stroke="#2c333b" stroke-width="1.5"/>`).join(''));
 s.chart(806,210,300,112,'VLOAD',{fill:'#5a2a15',line:or,lw:4,max:100});embers(s,806,210,300,112,'VLOAD',100,'#ffb48c');dot(s,806,210,300,112,'VLOAD',100,or);
 s.txt(806,362,'MEM MHz',24,mute,CN);s.data(986,364,'GPUMCLK',36,wh,B({a:'r'}));s.txt(1074,362,'LOAD',24,mute,mx(CN,{a:'r'}));s.raw(`<rect x="1082" y="344" width="24" height="18" fill="${or}"/>`);
 alarm(s,cut(452,28,690,372,36),'VTEMP',95,rd);
 // RAM
 s.txt(488,488,'RAM',44,wh,B({ls:2}));s.data(486,558,'RAMLOAD',76,wh,B());
 seg(s,664,452,424,30,'RAMLOAD',{c:'#e9eef2',bg:tr,skew:10,n:30,tip:or});
 [['USED MB','RUSED',664],['FREE MB','RFREE',790],['MHz','MEMCLK',920],['DIMM V','DIMMV',1106]].forEach(([l,k,x],i)=>stat(s,x,516,l,k,Object.assign({a:i===3?'r':'l',vs:40,dy:42},O)));
 // CPU
 s.txt(1200,94,'CPU',46,wh,B({ls:2}));s.data(1196,204,'CPULOAD',112,wh,B());s.data(1556,204,'CPUTEMP',62,or,B({a:'r'}));
 seg(s,1200,226,346,30,'CPULOAD',{c:'#e9eef2',bg:tr,skew:10,n:26,tip:or});
 equalizer(s,1606,52,258,136,{bg:'#1a1e23',c:'#c9d2da',hot:or,peak:or});
 [['MHz','CPUCLOCK',1606],['W','CPUPWR',1724],['V','CPUV',1864]].forEach(([l,k,x],i)=>stat(s,x,222,l,k,Object.assign({a:i===2?'r':'l',vs:42,dy:44},O)));
 badge(s,1310,64,84,'CPUTEMP',85,rd);alarm(s,cut(1166,28,722,264,30),'CPUTEMP',85,rd);
 // GPU
 s.txt(1200,382,'GPU',46,wh,B({ls:2}));s.data(1196,492,'GPULOAD',112,wh,B());
 s.txt(1556,354,'HOTSPOT',22,mute,mx(CN,{a:'r'}));s.data(1556,406,'HOT',56,'#ff4b3a',B({a:'r'}));s.txt(1556,436,'CORE',22,mute,mx(CN,{a:'r'}));s.data(1556,492,'GPUTEMP',60,or,B({a:'r'}));
 seg(s,1200,514,346,30,'GPULOAD',{c:'#e9eef2',bg:tr,skew:10,n:26,tip:or});
 rotor(s,1668,406,58,'GPULOAD',100,'#56616d','#39414b',{bg:'#1a1e23',hot:or});
 s.txt(1668,502,'TDP',22,mute,mx(CN,{a:'c'}));seg(s,1604,514,122,16,'TDP',{c:or,bg:tr,n:14,gap:3});s.data(1668,564,'TDP',32,wh,B({a:'c'}));
 [['MHz','GPUCLOCK',346],['W','GPUPWR',406],['V','GPUV',466],['FAN','GPUFAN',526]].forEach(([l,k,y])=>{s.txt(1750,y+24,l,20,mute,CN);s.data(1868,y+26,k,36,wh,B({a:'r',unit:false}))});
 badge(s,1298,352,76,'HOT',90,rd);alarm(s,cut(1166,316,722,264,30),'HOT',90,rd);
 // 아래 띠
 if(WX_ON)weather(s,476,650,bg,lm,{sun:'#f29a00',moon:lm,cloud:'#8894a0',rain:'#2f7be0',snow:'#6aa6e8',max:190});
 drives(s,WX_ON?888:488,648,WX_ON?516:800,{mute:lm,fg:bg,bg:'#d5dce2',c:'#4a5561',hot:rd,spark:or});
 const x0=WX_ON?1424:1330;[['SSD','HDDTEMP'],['VRM','VRM'],['BOARD','BOARD'],['READ MB','DREAD'],['WRITE MB','DWRITE']].forEach(([l,k],i)=>stat(s,x0+i*92,640,l,k,Object.assign({vs:38,dy:42},OL)));
 flow(s,'H5h');doors(s,'#1b1f25','H5h',or);
 return s;
}

/* H6. 텔레메트리 */
function themeH6(dark){
 const H6L={id:'H6',bg:'#e4e4ee',ink:'#12121c',mute:'#5f6074',vi:'#4b2fe0',pk:'#f0286e',tl:'#00899c',tab:['#4b2fe0','#4b2fe0','#f0286e','#00899c'],wh:'#fbfbfe',ln:'#cfcfdd',dm:'#a9a9c4',gb:'#eeeef7',bar:'#12121c',hot:'#e0481c',fi:['#cfc7fa','#cfc7fa','#fbc6d9','#bfe4ea'],off:'#dcdce8',pipe:'#cdcddb',rd:'#e0142c',door:'#f3f3f8'};
 const H6D={id:'H6D',bg:'#0c0c13',ink:'#f2f2f9',mute:'#9d9eb8',vi:'#9c8aff',pk:'#ff5f98',tl:'#35c9dc',tab:['#5337e6','#5337e6','#d92567','#007c8e'],wh:'#1a1a27',ln:'#2e2e42',dm:'#a9a9c4',gb:'#13131d',bar:'#232336',hot:'#ff7d4f',fi:['#2c2466','#2c2466','#531b38','#10424c'],off:'#29293a',pipe:'#222232',rd:'#ff3b52',door:'#15151f'};
 const Z=dark?H6D:H6L,{ink,mute,vi,pk,tl,wh,ln,dm}=Z,HT=Z.id+'h',s=stage(Z.id),X=i=>32+i*470,CO=[vi,vi,pk,tl],load=k=>()=>clamp((S[k]||0)/100,0,1);
 s.raw(hatch(HT,pk)+`<rect width="1920" height="720" fill="${Z.bg}"/>`);
 stream(s,'M0 12H1920',{base:Z.pipe,c:vi,c2:pk,f:load('CPULOAD')});
 stream(s,'M1920 575H0',{base:Z.pipe,c:tl,c2:vi,f:load('RAMLOAD')});
 [['GPULOAD',490,vi],['VLOAD',960,pk],['RAMLOAD',1430,tl]].forEach(([k,x,c],i)=>stream(s,i%2?`M${x} 575V12`:`M${x} 12V575`,{base:Z.pipe,c,f:load(k)}));
 stream(s,'M1904 12V708H16V12',{base:Z.pipe,c:pk,c2:tl,f:()=>.15});
 let m='';
 for(let i=0;i<4;i++){const x=X(i);m+=plate(x,24,446,540,28,wh)+`<path d="M${x+28} 24H${x+180}L${x+160} 92H${x}V52Z" fill="${Z.tab[i]}"/><rect x="${x+22}" y="254" width="402" height="150" fill="${Z.gb}"/>`;
  for(let t=0;t<=4;t++)m+=`<path d="M${x+22} ${254+t*37.5}h402" stroke="${ln}" stroke-width="1.5"/>`}
 m+=plate(32,586,1856,112,26,Z.bar)+`<path d="M486 586H512L476 698H450Z" fill="url(#${HT})"/>`;
 s.raw(m);
 const P=[['CPU','CPULOAD','CPUTEMP','CPULOAD',100],['GPU','GPULOAD','GPUTEMP','GPULOAD',100],['VRAM','VLOAD','VTEMP','VLOAD',100],['RAM','RAMLOAD',null,'RAMLOAD',100]];
 const ST=[[['MHz','CPUCLOCK'],['W','CPUPWR'],['V','CPUV'],['FAN','CPUFAN']],[['MHz','GPUCLOCK'],['W','GPUPWR'],['V','GPUV'],['FAN','GPUFAN']],[['USED MB','VUSED'],['MAX MB',null],['MEM MHz','GPUMCLK']],[['USED MB','RUSED'],['FREE MB','RFREE'],['MHz','MEMCLK'],['V','DIMMV']]];
 P.forEach(([l,a,b,k,mxv],i)=>{
  const x=X(i),c=CO[i];
  s.txt(x+22,76,l,50,'#fff',B({ls:1}));s.txt(x+190,70,'LOAD',26,mute,CN);
  s.data(x+20,196,a,108,ink,B());
  if(i===0)s.data(x+424,196,b,72,c,B({a:'r'}));
  if(i===1){s.txt(x+300,130,'CORE',24,mute,mx(CN,{a:'r'}));s.data(x+424,134,b,52,c,B({a:'r'}));s.txt(x+300,192,'HOT',24,mute,mx(CN,{a:'r'}));s.data(x+424,196,'HOT',52,Z.hot,B({a:'r'}))}
  if(i===2)s.data(x+424,196,b,72,c,B({a:'r'}));
  if(i===3){reactor(s,x+364,148,44,{c,hot:c,core:Z.gb,dim:mute,bg:Z.off,spark:ink,k1:'RAMLOAD',k2:'RAMLOAD',k2c:Z.tab[3],max:100})}
  seg(s,x+22,214,394,22,a,{c:Z.tab[i],c2:c,bg:Z.off,skew:8,n:30,gap:4,tip:Z.hot,tipAt:.85});
  s.chart(x+22,254,402,150,k,{fill:Z.fi[i],line:c,lw:5,max:mxv});embers(s,x+22,254,402,150,k,mxv,c,28);dot(s,x+22,254,402,150,k,mxv,c);
  if(i===0)equalizer(s,x+22,420,402,64,{bg:Z.gb,c:Z.tab[0],hot:pk,peak:Z.hot,gap:5});
  if(i===1){s.txt(x+22,446,'TDP',24,mute,CN);seg(s,x+74,424,260,26,'TDP',{c:Z.tab[1],c2:pk,bg:Z.off,skew:8,n:20});s.data(x+424,450,'TDP',36,ink,B({a:'r'}));cells(s,x+22,462,402,22,40,1,'GPULOAD',{c:Z.tab[1],c2:pk,bg:Z.off,gap:4})}
  if(i===2)cells(s,x+22,420,402,64,26,4,'VLOAD',{c:Z.tab[2],c2:c,bg:Z.off,gap:4});
  if(i===3)cells(s,x+22,420,402,64,26,4,'RAMLOAD',{c:Z.tab[3],c2:c,bg:Z.off,gap:4});
  const st=ST[i],n=st.length;
  st.forEach(([lb,kk],j)=>{const xx=x+22+j*(n===3?142:106);if(kk)stat(s,xx,512,lb,kk,{mute,fg:ink,vs:36,dy:38,ls:20});else{s.txt(xx,512,lb,20,mute,CN);s.txt(xx,550,'10240',36,mute,B())}});
  alarm(s,cut(x,24,446,540,28),['CPUTEMP','HOT','VTEMP','RTEMP'][i],[85,90,95,60][i],Z.rd);
 });
 badge(s,X(0)+270,36,84,'CPUTEMP',85,Z.rd);badge(s,X(1)+270,36,84,'HOT',90,Z.rd);badge(s,X(2)+270,36,84,'VTEMP',95,Z.rd);
 // 아래 띠
 s.data(60,668,'TIME',92,'#fff',B());seconds(s,62,678,386,12,'#6f6f92','#3a3a52',pk);
 s.data(290,632,'DATE',34,dm,CN);s.data(290,666,'DOW',24,'#fff',{f:'"Malgun Gothic",sans-serif',w:700});
 if(WX_ON)weather(s,512,642,'#fff',dm,{sun:'#ffc23d',moon:'#d9dcff',cloud:'#aab0c8',rain:'#5aa9ff',snow:'#e6f1ff',max:190});
 drives(s,924,642,480,{mute:dm,fg:'#fff',bg:'#3a3a52',c:dark?vi:'#7d68ff',hot:Z.rd,spark:'#fff'});
 [['SSD','HDDTEMP'],['VRM','VRM'],['BOARD','BOARD']].forEach(([l,k],i)=>stat(s,1418+i*82,634,l,k,{mute:dm,fg:'#fff',vs:38,dy:44}));
 stat(s,1668,620,'DOWN','DOWN',{mute:dm,fg:'#fff',vs:34,dy:34,ls:20});stat(s,1868,620,'UP','UP',{mute:dm,fg:'#fff',vs:34,dy:34,ls:20,a:'r'});
 netgraph(s,1668,662,200,30,{bg:'#1a1a28',down:dark?tl:'#35c9dc',up:pk});
 flow(s,HT);doors(s,Z.door,HT,pk);
 return s;
}
function themeH6D(){return themeH6(true)}

/* F9. 프로미스나인 (fromis_9 · flover Editorial & Supersonic Neon) */
function themeF9(){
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
}
