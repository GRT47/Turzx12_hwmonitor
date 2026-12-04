/* RADAR. 전술 레이더 (Tactical Phosphor CRT Radar & 4-Axis Telemetry HUD) */
registerTheme('radar', function(){
 const s=stage('RAD');
 const bg='#040a07',card='#07120c',card2='#050d08',bd='#18442d';
 const gr='#2cff7a',gr2='#9dffbe',lime='#a8ff4d',mute='#6aa884',dim='#102a1c',wh='#eafff2',am='#ffbe2e',rd='#ff2b45';
 const O={mute,fg:wh};

 // 전술 CRT 그리드 + 해저드 패턴
 s.raw(`<defs>
  <pattern id="RADg" width="24" height="24" patternUnits="userSpaceOnUse">
   <rect width="24" height="24" fill="${bg}"/>
   <path d="M24 0H0V24" fill="none" stroke="#0c2015" stroke-width="1"/>
  </pattern>
  <pattern id="RADh" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
   <rect width="7" height="14" fill="${am}"/>
  </pattern>
 </defs><rect width="1920" height="720" fill="url(#RADg)"/>`);

 // L-브래킷 타겟팅 프레임 헬퍼
 const hud=(x,y,w,h,c=gr)=>{
  const L=14;
  return `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${card}" stroke="${bd}" stroke-width="1.5"/>`
   +`<path d="M${x} ${y+L}V${y}H${x+L}M${x+w-L} ${y}H${x+w}V${y+L}M${x} ${y+h-L}V${y+h}H${x+L}M${x+w-L} ${y+h}H${x+w}V${y+h-L}" fill="none" stroke="${c}" stroke-width="2.5"/>`;
 };

 // 관로를 흐르는 데이터
 stream(s,'M16 86H1904',{base:'#0d2417',c:gr,c2:gr2,f:()=>clamp(((S.CPULOAD||0)+(S.GPULOAD||0))/200,0,1)});
 stream(s,'M1904 600H16',{base:'#0d2417',c:lime,c2:am,f:()=>clamp(((S.VLOAD||0)+(S.RAMLOAD||0))/200,0,1)});
 stream(s,'M694 92V594',{base:'#0d2417',c:gr,c2:lime,f:()=>clamp((S.CPULOAD||0)/100,0,1)});
 stream(s,'M1226 594V92',{base:'#0d2417',c:lime,c2:am,f:()=>clamp((S.VLOAD||0)/100,0,1)});

 // 1. 상단 전술 지휘 바 (y:12..80)
 s.raw(hud(20,12,486,68)+hud(520,12,880,68,lime)+hud(1420,12,480,68));
 s.data(38,55,'TIME',48,wh,B());
 s.data(182,34,'DATE',20,mute,CN);s.data(182,56,'DOW',17,gr,{f:'"Malgun Gothic",sans-serif',w:700});
 s.txt(314,33,'UPTIME',13,mute,CN);s.data(314,56,'UPTIME',17,lime,{f:'"Malgun Gothic",sans-serif',w:700});
 seconds(s,38,65,450,7,gr,dim,am);

 s.txt(540,34,'TAC-HUD // RADAR COMMAND',14,mute,mx(CN,{ls:1.8}));
 const brgTxt=s.txt(540,65,'BRG 000°',26,gr,B({ls:1}));
 const sysTxt=s.txt(960,55,'STATUS: NOMINAL',24,gr2,B({a:'c',ls:1.4}));
 const pkTxt=s.txt(1380,64,'PEAK --%',26,lime,B({a:'r'}));

 [['CPU FAN','CPUFAN',1460,2200],['CASE 1','FAN1',1614,1800],['CASE 2','FAN2',1768,1800]].forEach(([l,k,cx,mxv],i)=>{
  rotor(s,cx,46,20,k,mxv,[gr,lime,am][i],bd,{bg:card2,hot:rd});
  s.txt(cx+30,38,l,13,mute,CN);s.data(cx+30,64,k,24,wh,B());
 });

 // 2. 중앙 360도 전술 레이더 스코프 (x:702..1218, y:92..594)
 s.raw(hud(702,92,516,502,gr));
 {
  const cx=960,cy0=343,R=190;
  const pt=(r,deg)=>{const a=deg*Math.PI/180;return [(cx+r*Math.cos(a)).toFixed(1),(cy0+r*Math.sin(a)).toFixed(1)]};
  const g=s.el('g',{});
  s.el('circle',{cx,cy:cy0,r:R+8,fill:'#040a07',stroke:bd,'stroke-width':2},g);
  // 거리 동심원 + 십자 방위선
  [.25,.5,.75,1].forEach((f,i)=>s.el('circle',{cx,cy:cy0,r:(R*f).toFixed(1),fill:'none',stroke:i===3?gr:'#133b25','stroke-opacity':i===3?.6:1,'stroke-width':i===3?1.8:1.2,'stroke-dasharray':i===1||i===2?'4 6':''},g));
  [0,45,90,135].forEach(d=>{
   const [x1,y1]=pt(R,d),[x2,y2]=pt(R,d+180);
   s.el('line',{x1,y1,x2,y2,stroke:'#113421','stroke-width':1.2},g);
  });
  for(let t=0;t<72;t++){
   const deg=t*5-90,maj=t%6===0;
   const [x1,y1]=pt(R+4,deg),[x2,y2]=pt(R+(maj?12:7),deg);
   s.el('line',{x1,y1,x2,y2,stroke:maj?gr:'#1d5638','stroke-width':maj?2:1},g);
  }
  [[960,126,'000','c'],[1172,348,'090','l'],[960,566,'180','c'],[748,348,'270','r']].forEach(([nx,ny,nt,na])=>{
   g.appendChild(s.txt(nx,ny,nt,14,mute,B({a:na,ls:1})));
  });
  // 회전하는 인광 스윕 빔 (6개 정적 부채꼴 + 부모 rotate)
  const sw=s.el('g',{transform:`rotate(0 ${cx} ${cy0})`},g);
  const wOps=[.04,.07,.12,.18,.26,.36];
  for(let i=0;i<6;i++){
   const a1=-90-(6-i)*8,a2=-90-(5-i)*8;
   const [p1x,p1y]=pt(R,a1),[p2x,p2y]=pt(R,a2);
   s.el('path',{d:`M${cx} ${cy0}L${p1x} ${p1y}A${R} ${R} 0 0 1 ${p2x} ${p2y}Z`,fill:gr,'fill-opacity':wOps[i]},sw);
  }
  s.el('line',{x1:cx,y1:cy0,x2:cx,y2:cy0-R,stroke:gr2,'stroke-width':2.5},sw);
  // 4축 실시간 부하 벡터 다각형 (NW=CPU, NE=GPU, SE=VRAM, SW=RAM)
  const poly=s.el('polygon',{points:`${cx},${cy0} ${cx},${cy0} ${cx},${cy0} ${cx},${cy0}`,fill:gr,'fill-opacity':.16,stroke:lime,'stroke-width':2.2,'stroke-linejoin':'round'},g);
  const axes=[['CPULOAD',225,gr],['GPULOAD',315,am],['VLOAD',45,lime],['RAMLOAD',135,gr2]];
  const blips=axes.map(([,deg,c])=>({
   deg,ring:s.el('circle',{cx,cy:cy0,r:8,fill:'none',stroke:c,'stroke-width':1.8,opacity:0},g),
   dot:s.el('rect',{x:-4,y:-4,width:8,height:8,fill:c,stroke:bg,'stroke-width':1.2,transform:`translate(${cx} ${cy0}) rotate(45)`},g),
   ping:0
  }));
  const warnRing=s.el('circle',{cx,cy:cy0,r:R+8,fill:'none',stroke:rd,'stroke-width':3.5,visibility:'hidden'},g);
  s.el('circle',{cx,cy:cy0,r:4,fill:gr2},g);

  // 4사분면 코너 텔레메트리 판독치
  s.txt(718,118,'NW // CPU',13,mute,CN);s.data(718,146,'CPULOAD',26,gr,B());
  s.txt(1202,118,'NE // GPU',13,mute,mx(CN,{a:'r'}));s.data(1202,146,'GPULOAD',26,am,B({a:'r'}));
  s.txt(718,548,'SW // RAM',13,mute,CN);s.data(718,576,'RAMLOAD',26,gr2,B());
  s.txt(1202,548,'SE // VRAM',13,mute,mx(CN,{a:'r'}));s.data(1202,576,'VLOAD',26,lime,B({a:'r'}));

  let ang=0;
  FX.push(n=>{
   const pts=[],cLoad=S.CPULOAD||0,gLoad=S.GPULOAD||0,vLoad=S.VLOAD||0,rLoad=S.RAMLOAD||0;
   const peak=Math.max(cLoad,gLoad,vLoad,rLoad);
   const hot=(S.CPUTEMP||0)>=85||(S.HOT||0)>=90||(S.VTEMP||0)>=95;
   warnRing.setAttribute('visibility',hot?'visible':'hidden');
   sysTxt.textContent=hot?'ALERT: THERMAL':peak>=80?'STATUS: HIGH LOAD':'STATUS: NOMINAL';
   sysTxt.setAttribute('fill',hot?rd:peak>=80?am:gr2);
   pkTxt.textContent='PEAK '+(Number.isFinite(peak)?Math.round(peak)+'%':'--%');
   pkTxt.setAttribute('fill',peak>=85?rd:peak>=65?am:lime);

   if(n!==null){
    const prevA=ang;
    ang=(ang+DT*(55+clamp(peak/100,0,1)*95))%360;
    sw.setAttribute('transform',`rotate(${ang.toFixed(1)} ${cx} ${cy0})`);
    const brg=Math.round(ang)%360;
    brgTxt.textContent='BRG '+String(brg).padStart(3,'0')+'°';
    const curScreen=(ang+270)%360,prevScreen=(prevA+270)%360;
    blips.forEach(b=>{
     const hit=prevScreen<=curScreen?(b.deg>=prevScreen&&b.deg<=curScreen):(b.deg>=prevScreen||b.deg<=curScreen);
     if(hit)b.ping=1;
     if(b.ping>0)b.ping=Math.max(0,b.ping-DT*1.1);
    });
   }else{
    sw.setAttribute('transform',`rotate(45 ${cx} ${cy0})`);
    brgTxt.textContent='BRG 045°';
   }
   axes.forEach(([k,deg],i)=>{
    const rad=28+(R-44)*clamp((S[k]||0)/100,0,1);
    const [bx,by]=pt(rad,deg);
    pts.push(bx+','+by);
    blips[i].dot.setAttribute('transform',`translate(${bx} ${by}) rotate(45)`);
    blips[i].ring.setAttribute('cx',bx);blips[i].ring.setAttribute('cy',by);
    const p=blips[i].ping;
    if(p>0&&n!==null){blips[i].ring.setAttribute('r',(6+(1-p)*22).toFixed(1));blips[i].ring.setAttribute('opacity',p.toFixed(2))}
    else blips[i].ring.setAttribute('opacity',0);
   });
   poly.setAttribute('points',pts.join(' '));
  });
 }

 // 3. 왼쪽 HUD 윙 (x:20..686)
 // 3-1. SEC-01 CPU (y:92..358)
 s.raw(hud(20,92,666,266,gr));
 s.raw(`<rect x="350" y="136" width="316" height="102" fill="${card2}" stroke="${bd}" stroke-width="1.2"/>`+[1,2,3].map(i=>`<path d="M350 ${136+i*25.5}h316" stroke="#0d2618" stroke-width="1"/>`).join(''));
 [40,144,248].forEach(bx=>s.raw(`<rect x="${bx}" y="248" width="90" height="90" fill="${card2}" stroke="${bd}" stroke-width="1.2"/>`));
 s.txt(40,120,'SEC-01 // CPU CORE',18,gr,B({ls:1.4}));
 s.data(40,196,'CPULOAD',72,wh,B());s.data(336,196,'CPUTEMP',42,am,B({a:'r'}));
 seg(s,40,212,296,14,'CPULOAD',{c:gr,c2:lime,bg:dim,skew:8,n:24,gap:3.5,tip:rd,tipAt:.86});
 [['MHz','CPUCLOCK',50],['W','CPUPWR',154],['V','CPUV',258]].forEach(([l,k,sx])=>stat(s,sx,274,l,k,{mute,fg:wh,vs:28,dy:42,ls:14}));
 s.chart(350,136,316,102,'CPULOAD',{fill:'rgba(44,255,122,0.20)',line:gr,lw:3,max:100});
 embers(s,350,136,316,102,'CPULOAD',100,gr2,18);dot(s,350,136,316,102,'CPULOAD',100,gr);
 equalizer(s,350,250,316,88,{bg:card2,c:gr,hot:rd,peak:am,gap:4});
 badge(s,582,98,84,'CPUTEMP',85,rd);alarm(s,cut(20,92,666,266,0),'CPUTEMP',85,rd);

 // 3-2. SEC-02 RAM + COMM LINK (y:370..594)
 s.raw(hud(20,370,666,224,gr2));
 s.txt(40,398,'SEC-02 // RAM',18,gr2,B({ls:1.2}));s.txt(382,398,'COMM LINK',18,gr,B({ls:1.2}));
 s.data(40,452,'RAMLOAD',50,wh,B());
 s.data(258,452,'RUSED',26,gr2,B({a:'r'}));s.txt(264,452,'/ 32690 MB',16,mute,CN);
 seg(s,40,464,318,12,'RAMLOAD',{c:gr2,c2:lime,bg:dim,skew:8,n:22,gap:3.5,tip:am,tipAt:.88});
 cells(s,40,486,318,36,18,2,'RAMLOAD',{c:gr,c2:lime,bg:dim,gap:3});
 [['FREE MB','RFREE',40],['MHz','MEMCLK',186],['DIMM V','DIMMV',356]].forEach(([l,k,sx],i)=>stat(s,sx,544,l,k,Object.assign({a:i===2?'r':'l',vs:24,dy:30,ls:13},O)));
 stat(s,382,426,'DOWN KB/s','DOWN',{mute,fg:gr,vs:32,dy:38,ls:15});
 stat(s,666,426,'UP KB/s','UP',{mute,fg:am,vs:32,dy:38,ls:15,a:'r'});
 netgraph(s,382,478,284,96,{bg:card2,down:gr,up:am});

 // 4. 오른쪽 HUD 윙 (x:1234..1900)
 // 4-1. SEC-03 GPU (y:92..358)
 s.raw(hud(1234,92,666,266,am));
 s.raw(`<rect x="1580" y="136" width="300" height="102" fill="${card2}" stroke="${bd}" stroke-width="1.2"/>`+[1,2,3].map(i=>`<path d="M1580 ${136+i*25.5}h300" stroke="#0d2618" stroke-width="1"/>`).join(''));
 [1254,1360,1466].forEach(bx=>s.raw(`<rect x="${bx}" y="248" width="96" height="90" fill="${card2}" stroke="${bd}" stroke-width="1.2"/>`));
 s.txt(1254,120,'SEC-03 // GPU TARGET',18,am,B({ls:1.4}));
 s.data(1254,196,'GPULOAD',72,wh,B());
 s.txt(1468,158,'CORE',14,mute,mx(CN,{a:'r'}));s.data(1560,160,'GPUTEMP',32,am,B({a:'r'}));
 s.txt(1468,196,'HOT',14,mute,mx(CN,{a:'r'}));s.data(1560,198,'HOT',32,rd,B({a:'r'}));
 seg(s,1254,212,306,14,'GPULOAD',{c:am,c2:lime,bg:dim,skew:8,n:24,gap:3.5,tip:rd,tipAt:.86});
 [['MHz','GPUCLOCK',1266],['W','GPUPWR',1372],['V','GPUV',1478]].forEach(([l,k,sx])=>stat(s,sx,274,l,k,{mute,fg:wh,vs:28,dy:42,ls:14}));
 s.chart(1580,136,300,102,'GPULOAD',{fill:'rgba(255,190,46,0.20)',line:am,lw:3,max:100});
 embers(s,1580,136,300,102,'GPULOAD',100,am,18);dot(s,1580,136,300,102,'GPULOAD',100,am);
 s.txt(1580,266,'TDP',14,mute,CN);s.data(1786,268,'TDP',24,am,B({a:'r'}));
 seg(s,1580,276,206,12,'TDP',{c:am,c2:rd,bg:dim,n:16,gap:3,tip:rd,tipAt:.85});
 cells(s,1580,296,206,40,18,2,'GPULOAD',{c:am,c2:lime,bg:dim,gap:3});
 rotor(s,1840,282,28,'GPULOAD',100,am,bd,{bg:card2,hot:rd});
 s.data(1840,338,'GPUFAN',22,wh,B({a:'c'}));
 badge(s,1796,98,84,'HOT',90,rd);alarm(s,cut(1234,92,666,266,0),'HOT',90,rd);

 // 4-2. SEC-04 VRAM LOAD (로드% 주 / 온도°C 부) (y:370..594)
 s.raw(hud(1234,370,666,224,lime));
 s.raw(`<rect x="1580" y="414" width="300" height="96" fill="${card2}" stroke="${bd}" stroke-width="1.2"/>`+[1,2,3].map(i=>`<path d="M1580 ${414+i*24}h300" stroke="#0d2618" stroke-width="1"/>`).join(''));
 s.txt(1254,398,'SEC-04 // VRAM LOAD',18,lime,B({ls:1.2}));
 s.data(1254,466,'VLOAD',68,wh,B());s.data(1560,466,'VTEMP',40,am,B({a:'r'}));
 seg(s,1254,482,306,14,'VLOAD',{c:lime,c2:gr,bg:dim,skew:8,n:24,gap:3.5,tip:rd,tipAt:.86});
 s.txt(1254,524,'USED MB',13,mute,CN);s.data(1346,564,'VUSED',28,wh,B({a:'r'}));s.txt(1354,564,'/ 10240 MB',16,mute,CN);
 s.txt(1560,524,'MEM MHz',13,mute,mx(CN,{a:'r'}));s.data(1560,564,'GPUMCLK',28,lime,B({a:'r'}));
 s.chart(1580,414,300,96,'VLOAD',{fill:'rgba(168,255,77,0.20)',line:lime,lw:3,max:100});
 embers(s,1580,414,300,96,'VLOAD',100,lime,18);dot(s,1580,414,300,96,'VLOAD',100,lime);
 cells(s,1580,522,300,52,22,3,'VLOAD',{c:lime,c2:gr,bg:dim,gap:3});
 badge(s,1796,376,84,'VTEMP',95,rd);alarm(s,cut(1234,370,666,224,0),'VTEMP',95,rd);

 // 5. 하단 전술 경계 바 (x:20..1900, y:606..706)
 s.raw(hud(20,606,1880,100,gr)+`<path d="M440 606H456L436 706H420Z" fill="url(#RADh)"/>`);
 if(WX_ON)weather(s,42,656,wh,mute,{sun:am,moon:'#d2ffe5',cloud:'#7eb395',rain:gr2,snow:'#eefcf3',max:175});
 drives(s,WX_ON?478:48,652,WX_ON?710:1120,{mute,fg:wh,bg:dim,c:gr,hot:rd,spark:am});
 [['SSD','HDDTEMP'],['VRM','VRM'],['BOARD','BOARD'],['READ MB','DREAD'],['WRITE MB','DWRITE']].forEach(([l,k],i)=>stat(s,1222+i*134,642,l,k,{mute,fg:wh,vs:34,dy:42,ls:16}));

 flow(s,'RADh');doors(s,card2,'RADh',gr);
 return s;
});
