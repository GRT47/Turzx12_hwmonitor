/* STUDIO. 아날로그 하이파이 (Vintage Hi-Fi Amplifier · Analog VU & VFD Rack) */
registerTheme('studio', function(){
 const s=stage('STU');
 const chassis='#12100e',panel='#1b1815',panel2='#231f1b',vfd='#070e0e',vfdBd='#2e3838';
 const bd='#3d352e',hi='#594e43',ink='#f5ead6',mute='#a69783',dim='#29241f';
 const aqua='#4ff5df',amber='#ffb84d',brass='#d8a752',coral='#ff6b4a',crimson='#ff2e43',warm='#fbe7b5';
 const screw=(x,y)=>`<circle cx="${x}" cy="${y}" r="8" fill="#171411" stroke="#4d4339" stroke-width="1.8"/><path d="M${x-4} ${y-4}l8 8M${x-4} ${y+4}l8 -8" stroke="#6b5e50" stroke-width="1.6"/>`;

 // 브러시드 메탈 배경 + 웜 앰버 백라이트 VU 그라데이션 + 랙 패널
 s.raw(`<defs>
  <pattern id="STUb" width="4" height="6" patternUnits="userSpaceOnUse">
   <rect width="4" height="6" fill="${chassis}"/>
   <rect width="4" height="1" fill="#181512"/><rect y="3" width="4" height="1" fill="#0e0c0a"/>
  </pattern>
  <pattern id="STUh" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
   <rect width="7" height="14" fill="${amber}"/>
  </pattern>
  <linearGradient id="STUv" x1="0" y1="0" x2="0" y2="1">
   <stop offset="0" stop-color="#ffecc2"/><stop offset=".6" stop-color="#f6cc78"/><stop offset="1" stop-color="#cf923a"/>
  </linearGradient>
  <linearGradient id="STUm" x1="0" y1="0" x2="1" y2="1">
   <stop offset="0" stop-color="#4e463e"/><stop offset=".5" stop-color="#28231e"/><stop offset="1" stop-color="#15120f"/>
  </linearGradient>
 </defs><rect width="1920" height="720" fill="url(#STUb)"/>`);

 // 랙 섀시 판 + 볼트 4모서리 + VFD 윈도우 프레임
 const bay=(x,y,w,h,r=14)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${panel}" stroke="${bd}" stroke-width="2"/><path d="M${x+r} ${y+1}H${x+w-r}" stroke="${hi}" stroke-width="1.5"/>`;
 const glass=(x,y,w,h,r=8)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${vfd}" stroke="${vfdBd}" stroke-width="1.8"/>`;

 // 아날로그 백라이트 VU 미터 (클립패스 안에는 transform만 변경)
 function vuMeter(x,y,w,h,k,tk,th,title){
  const cx=x+w/2,py=y+h+72,R=232,ci='stuvu'+x+y;
  const pt=(r,deg)=>{const a=(-90+deg)*Math.PI/180;return [(cx+r*Math.cos(a)).toFixed(1),(py+r*Math.sin(a)).toFixed(1)]};
  s.el('rect',{x:x+6,y:y+6,width:w-12,height:h-12,rx:8},s.el('clipPath',{id:ci},s.el('defs',{})));
  s.raw(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" fill="#0f0d0b" stroke="${bd}" stroke-width="2"/>`
   +`<rect x="${x+6}" y="${y+6}" width="${w-12}" height="${h-12}" rx="8" fill="url(#STUv)"/>`
   +`<rect x="${x+6}" y="${y+6}" width="${w-12}" height="${h-12}" rx="8" fill="none" stroke="#6b4b1e" stroke-width="2"/>`);
  const g=s.el('g',{'clip-path':'url(#'+ci+')'});
  // 눈금 호 (0~75% 세피아, 75~100% 레드)
  const a0=pt(R,-46),a75=pt(R,26),a100=pt(R,46);
  s.el('path',{d:`M${a0[0]} ${a0[1]}A${R} ${R} 0 0 1 ${a75[0]} ${a75[1]}`,fill:'none',stroke:'#4a3314','stroke-width':3.5},g);
  s.el('path',{d:`M${a75[0]} ${a75[1]}A${R} ${R} 0 0 1 ${a100[0]} ${a100[1]}`,fill:'none',stroke:'#c42026','stroke-width':6},g);
  for(let t=0;t<=20;t++){
   const deg=-46+t*4.6,maj=t%4===0,hot=t>=16;
   const [x1,y1]=pt(R+2,deg),[x2,y2]=pt(R+(maj?16:9),deg);
   s.el('path',{d:`M${x1} ${y1}L${x2} ${y2}`,stroke:hot?'#b91c1c':'#3b2810','stroke-width':maj?2.6:1.5},g);
   if(maj){
    const [lx,ly]=pt(R-20,deg);
    const lb=s.txt(lx,Number(ly)+5,String(t*5),15,hot?'#b91c1c':'#3d2a12',B({a:'c'}));
    g.appendChild(lb);
   }
  }
  const tl=s.txt(x+22,y+31,title,14,'#5e431a',B({ls:1.2}));g.appendChild(tl);
  // 움직이는 아날로그 바늘
  const nd=s.el('g',{transform:`rotate(-46 ${cx} ${py})`},g);
  s.el('polygon',{points:`${cx-3},${py-60} ${cx+3},${py-60} ${cx+1.2},${py-(R+14)} ${cx-1.2},${py-(R+14)}`,fill:'#1a140e'},nd);
  s.el('circle',{cx,cy:y+h+2,r:34,fill:'#16120e',stroke:'#4d4032','stroke-width':2},g);
  // 상단 우측 하드웨어 피크 LED (clip-path 밖)
  s.raw(`<circle cx="${x+w-26}" cy="${y+26}" r="9" fill="#211212" stroke="#4d3d30" stroke-width="1.5"/>`);
  const led=s.el('circle',{cx:x+w-26,cy:y+26,r:5.5,fill:'#4a1418'});
  s.txt(x+w-42,y+31,'PEAK',12,'#5e431a',mx(CN,{a:'r',ls:.8}));
  s.live(nd,'VU미터',()=>{
   const v=clamp((S[k]||0)/100,0,1),hot=(S[k]||0)>=85||(S[tk]||0)>=th;
   nd.setAttribute('transform',`rotate(${(-46+v*92).toFixed(1)} ${cx} ${py})`);
   led.setAttribute('fill',hot?crimson:'#4a1418');
  },[x,y,w,h]);
 }

 // 빈티지 로터리 노브 + 28칸 LED 칼라
 function rotaryKnob(cx,cy0,R,k,c1,c2){
  const N=28,pt=(r,deg)=>{const a=deg*Math.PI/180;return [(cx+r*Math.cos(a)).toFixed(1),(cy0+r*Math.sin(a)).toFixed(1)]};
  const g=s.el('g',{}),ps=[];
  for(let i=0;i<N;i++){
   const a=135+i*(270/N)+1.6,b=135+(i+1)*(270/N)-1.6;
   ps.push(s.el('path',{d:`M${pt(R,a).join(' ')}A${R} ${R} 0 0 1 ${pt(R,b).join(' ')}`,fill:'none','stroke-width':6,'stroke-linecap':'round',stroke:dim},g));
  }
  s.el('circle',{cx,cy:cy0,r:R-9,fill:'#161310',stroke:'#453c33','stroke-width':2},g);
  s.el('circle',{cx,cy:cy0,r:R-14,fill:'url(#STUm)',stroke:'#5c5145','stroke-width':1.5},g);
  const ptr=s.el('g',{transform:`rotate(-135 ${cx} ${cy0})`},g);
  s.el('line',{x1:cx,y1:cy0-(R-26),x2:cx,y2:cy0-(R-14),stroke:c1,'stroke-width':3.5,'stroke-linecap':'round'},ptr);
  const valTxt=s.data(cx,cy0+12,k,32,ink,B({a:'c'}));g.appendChild(valTxt);
  s.live(g,'노브',()=>{
   const v=clamp((S[k]||0)/100,0,1),m=Math.round(v*N);
   ps.forEach((p,i)=>p.setAttribute('stroke',i<m?(i>=N*.82?crimson:mix(c1,c2,i/N)):dim));
   ptr.setAttribute('transform',`rotate(${(-135+v*270).toFixed(1)} ${cx} ${cy0})`);
  },[cx-R,cy0-R,2*R,2*R]);
 }

 // VFD 릴 투 릴 테이프 데크 트랜스포트
 function tapeDeck(x,y,w,h){
  s.raw(glass(x,y,w,h,8));
  const cy0=y+h/2+6,x1=x+70,x2=x+w-70,r=16;
  s.raw(`<path d="M${x1} ${cy0-r}H${x2}M${x1} ${cy0+r}H${x2}" stroke="#1c3c3a" stroke-width="2"/>`);
  const tape=s.el('path',{d:`M${x1} ${cy0-r}H${x2}`,fill:'none',stroke:aqua,'stroke-width':2,'stroke-dasharray':'8 14'});
  const spool=cx0=>{
   const sp=s.el('g',{transform:`translate(${cx0} ${cy0})`});
   s.el('circle',{r:r,fill:'#0c1818',stroke:brass,'stroke-width':2},sp);
   const r1=s.el('g',{},sp);
   for(let i=0;i<3;i++)s.el('path',{d:'M-2.5 -5L0 -13.5L2.5 -5Z',fill:warm,transform:`rotate(${i*120})`},r1);
   s.el('circle',{r:5,fill:brass},sp);
   return r1;
  };
  const sp1=spool(x1),sp2=spool(x2);
  s.txt(x+w/2,y+19,'TAPE MONITOR // LIVE',12,amber,mx(CN,{a:'c',ls:1.2}));
  const lvl=s.txt(x+w/2,cy0+5,'IDLE',14,aqua,mx(CN,{a:'c',ls:1}));
  let a=0;
  FX.push(n=>{
   if(n===null){sp1.setAttribute('transform','');sp2.setAttribute('transform','');return}
   const load=clamp(((S.CPULOAD||0)+(S.GPULOAD||0))/200,0,1),io=clamp(((S.DOWN||0)+(S.UP||0))/1000+((S.DREAD||0)+(S.DWRITE||0))/200,0,1);
   const spd=25+load*140+io*90;
   a=(a+DT*spd)%360;
   sp1.setAttribute('transform',`rotate(${a.toFixed(1)})`);
   sp2.setAttribute('transform',`rotate(${a.toFixed(1)})`);
   tape.setAttribute('stroke-dashoffset',(-a*.7).toFixed(1));
   lvl.textContent=load>.70?'HIGH OUTPUT':load>.30?'RECORDING':'MONITORING';
  });
 }

 // 1. 상단 마스터 VFD 데크 (y:12..100)
 s.raw(bay(20,12,1880,88,16)+screw(36,28)+screw(1884,28));
 s.raw(`<circle cx="62" cy="44" r="7" fill="${amber}"/><circle cx="62" cy="44" r="11" fill="none" stroke="${amber}" stroke-opacity=".35" stroke-width="2"/>`);
 s.txt(78,51,'STUDIO-9',26,ink,B({ls:2}));
 s.txt(54,76,'HI-FI TELEMETRY AMP',13,brass,mx(CN,{ls:1.2}));
 s.raw(glass(232,20,356,72)+glass(602,20,394,72)+glass(1408,20,464,72));
 s.data(248,65,'TIME',48,aqua,B());
 s.data(388,43,'DATE',20,mute,CN);s.data(388,67,'DOW',17,ink,{f:'"Malgun Gothic",sans-serif',w:700});
 s.txt(494,42,'UPTIME',12,amber,CN);s.data(494,67,'UPTIME',17,aqua,{f:'"Malgun Gothic",sans-serif',w:700});
 seconds(s,248,77,324,7,aqua,'#132a2a',amber);
 if(WX_ON)weather(s,614,56,aqua,'#8ab3b0',{sun:amber,moon:'#d6e8ff',cloud:'#94b0b3',rain:aqua,snow:'#ffffff',max:175});
 tapeDeck(1010,20,384,72);
 [['CPU FAN','CPUFAN',1448,2200],['CASE 1','FAN1',1600,1800],['CASE 2','FAN2',1752,1800]].forEach(([l,k,cx,mxv],i)=>{
  rotor(s,cx,56,22,k,mxv,[aqua,amber,coral][i],'#463d34',{bg:'#0f1717',hot:crimson});
  s.txt(cx+32,46,l,13,mute,CN);s.data(cx+32,74,k,24,ink,B());
 });

 // 2. 왼쪽 베이: CH-A CPU 아날로그 VU (x:20..624, y:112..588)
 s.raw(bay(20,112,604,476,16)+glass(40,364,564,84)+glass(40,460,564,112));
 s.txt(42,141,'CH-A // CPU PROCESSOR',21,ink,B({ls:1.4}));
 vuMeter(40,154,564,196,'CPULOAD','CPUTEMP',85,'VU // CPU LOAD %');
 s.txt(58,386,'LOAD',13,mute,CN);s.data(58,434,'CPULOAD',52,aqua,B());
 s.txt(206,386,'TEMP',13,mute,CN);s.data(206,434,'CPUTEMP',44,amber,B());
 [['MHz','CPUCLOCK',348],['W','CPUPWR',442],['V','CPUV',584]].forEach(([l,k,sx],i)=>stat(s,sx,386,l,k,{a:i===2?'r':'l',mute,fg:ink,vs:32,dy:42,ls:14}));
 s.txt(56,478,'16-BAND GRAPHIC EQUALIZER',13,amber,mx(CN,{ls:1.2}));
 equalizer(s,56,488,532,72,{bg:'#0d1616',c:aqua,hot:crimson,peak:amber,gap:6});
 badge(s,520,118,84,'CPUTEMP',85,crimson);alarm(s,cut(20,112,604,476,16),'CPUTEMP',85,crimson);

 // 3. 중앙 베이: 스튜디오 믹서 콘솔 (VRAM 로드% 주 / 온도°C 부 + RAM + NET) (x:640..1280, y:112..588)
 s.raw(bay(640,112,640,476,16));
 // 3-1. VRAM 로터리 데크 (x:658..952, y:128..356)
 s.raw(`<rect x="658" y="128" width="294" height="228" rx="12" fill="${panel2}" stroke="${bd}" stroke-width="1.5"/>`+glass(806,166,132,114));
 s.txt(676,154,'VRAM',22,ink,B({ls:1}));s.txt(750,153,'LOAD',15,amber,CN);
 rotaryKnob(736,224,54,'VLOAD',amber,crimson);
 s.txt(818,188,'TEMP',13,mute,CN);s.data(926,220,'VTEMP',34,amber,B({a:'r'}));
 s.txt(818,244,'MEM MHz',13,mute,CN);s.data(926,270,'GPUMCLK',24,aqua,B({a:'r'}));
 s.data(748,314,'VUSED',26,ink,B({a:'r'}));s.txt(754,314,'/ 10240 MB',17,mute,CN);
 seg(s,676,328,258,14,'VLOAD',{c:amber,c2:coral,bg:dim,n:20,gap:3.5,tip:crimson,tipAt:.85});
 badge(s,870,134,72,'VTEMP',95,crimson);alarm(s,cut(658,128,294,228,12),'VTEMP',95,crimson);

 // 3-2. RAM 로터리 데크 (x:968..1262, y:128..356)
 s.raw(`<rect x="968" y="128" width="294" height="228" rx="12" fill="${panel2}" stroke="${bd}" stroke-width="1.5"/>`+glass(1116,166,132,114));
 s.txt(986,154,'RAM',22,ink,B({ls:1}));s.txt(1048,153,'MEMORY',15,aqua,CN);
 rotaryKnob(1046,224,54,'RAMLOAD',aqua,amber);
 s.txt(1126,196,'FREE',12,mute,CN);s.data(1238,198,'RFREE',22,aqua,B({a:'r'}));
 s.txt(1126,230,'MHz',12,mute,CN);s.data(1238,232,'MEMCLK',22,ink,B({a:'r'}));
 s.txt(1126,264,'VOLT',12,mute,CN);s.data(1238,266,'DIMMV',22,amber,B({a:'r'}));
 s.data(1062,314,'RUSED',26,aqua,B({a:'r'}));s.txt(1068,314,'/ 32690 MB',17,mute,CN);
 seg(s,986,328,258,14,'RAMLOAD',{c:aqua,c2:amber,bg:dim,n:20,gap:3.5,tip:coral,tipAt:.88});

 // 3-3. 중단 VFD 스코프 (VRAM LOAD TRACE) + 메모리 매트릭스 (y:368..472)
 s.raw(glass(658,368,294,104)+[1,2].map(i=>`<path d="M658 ${368+i*34.6}h294" stroke="#142929" stroke-width="1.2"/>`).join('')+glass(968,368,294,104));
 s.txt(672,386,'VRAM LOAD TRACE',12,amber,mx(CN,{ls:1}));
 s.chart(664,390,282,78,'VLOAD',{fill:'rgba(255,184,77,0.22)',line:amber,lw:3,max:100});
 embers(s,664,390,282,78,'VLOAD',100,amber,16);dot(s,664,390,282,78,'VLOAD',100,amber);
 s.txt(982,386,'MEMORY BANK MATRIX',12,aqua,mx(CN,{ls:1}));
 cells(s,982,394,266,68,20,4,'RAMLOAD',{c:aqua,c2:amber,bg:'#112222',gap:3});

 // 3-4. 하단 VFD 네트워크 오실로스코프 (y:484..572)
 s.raw(glass(658,484,604,88));
 s.txt(674,506,'NET MONITOR',14,mute,mx(CN,{ls:1}));
 stat(s,674,524,'DOWN','DOWN',{mute,fg:aqua,vs:28,dy:36,ls:13});
 stat(s,846,524,'UP','UP',{mute,fg:amber,vs:28,dy:36,ls:13,a:'r'});
 netgraph(s,866,494,382,68,{bg:'#0a1414',down:aqua,up:amber});

 // 4. 오른쪽 베이: CH-B GPU 아날로그 VU (x:1296..1900, y:112..588)
 s.raw(bay(1296,112,604,476,16)+glass(1316,364,564,84)+glass(1316,460,564,112));
 s.txt(1318,141,'CH-B // GPU GRAPHICS',21,ink,B({ls:1.4}));
 vuMeter(1316,154,564,196,'GPULOAD','HOT',90,'VU // GPU LOAD %');
 s.txt(1334,386,'LOAD',13,mute,CN);s.data(1334,434,'GPULOAD',52,aqua,B());
 s.txt(1466,396,'CORE',13,mute,CN);s.data(1588,399,'GPUTEMP',32,amber,B({a:'r'}));
 s.txt(1466,432,'HOT',13,mute,CN);s.data(1588,435,'HOT',32,crimson,B({a:'r'}));
 [['MHz','GPUCLOCK',1622],['W','GPUPWR',1718],['V','GPUV',1860]].forEach(([l,k,sx],i)=>stat(s,sx,386,l,k,{a:i===2?'r':'l',mute,fg:ink,vs:32,dy:42,ls:14}));
 s.txt(1334,482,'TDP POWER OUTPUT',13,amber,mx(CN,{ls:1.2}));s.data(1706,484,'TDP',24,amber,B({a:'r'}));
 seg(s,1334,494,372,14,'TDP',{c:amber,c2:coral,bg:'#142020',n:24,gap:3.5,tip:crimson,tipAt:.85});
 s.chart(1334,516,372,46,'GPULOAD',{fill:'rgba(79,245,223,0.20)',line:aqua,lw:3,max:100});
 embers(s,1334,516,372,46,'GPULOAD',100,aqua,14);dot(s,1334,516,372,46,'GPULOAD',100,aqua);
 rotor(s,1756,516,33,'GPULOAD',100,amber,'#463d34',{bg:'#0f1717',hot:crimson});
 s.txt(1864,496,'GPU FAN',13,mute,mx(CN,{a:'r'}));s.data(1864,538,'GPUFAN',34,ink,B({a:'r'}));
 badge(s,1796,118,84,'HOT',90,crimson);alarm(s,cut(1296,112,604,476,16),'HOT',90,crimson);

 // 5. 하단 스토리지 & VFD 온도 랙 (x:20..1900, y:602..706)
 s.raw(bay(20,602,1880,104,16)+screw(36,690)+screw(1884,690)+glass(1204,616,672,76));
 s.txt(46,626,'STORAGE CHANNELS',13,brass,mx(CN,{ls:1.4}));
 drives(s,46,654,1132,{mute,fg:ink,bg:dim,c:amber,hot:crimson,spark:aqua});
 [['SSD','HDDTEMP'],['VRM','VRM'],['BOARD','BOARD'],['READ MB','DREAD'],['WRITE MB','DWRITE']].forEach(([l,k],i)=>stat(s,1226+i*132,642,l,k,{mute,fg:aqua,vs:34,dy:40,ls:14}));

 flow(s,'STUh');doors(s,'#110f0d','STUh',amber);
 return s;
});
