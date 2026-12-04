/* H5. 섀도 아머 */
registerTheme('h5', function(){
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
});
