/* H6. 텔레메트리 */
registerTheme('h6', function(){
 const Z={id:'H6',bg:'#e4e4ee',ink:'#12121c',mute:'#5f6074',vi:'#4b2fe0',pk:'#f0286e',tl:'#00899c',tab:['#4b2fe0','#4b2fe0','#f0286e','#00899c'],wh:'#fbfbfe',ln:'#cfcfdd',dm:'#a9a9c4',gb:'#eeeef7',bar:'#12121c',hot:'#e0481c',fi:['#cfc7fa','#cfc7fa','#fbc6d9','#bfe4ea'],off:'#dcdce8',pipe:'#cdcddb',rd:'#e0142c',door:'#f3f3f8'};
 const {ink,mute,vi,pk,tl,wh,ln,dm}=Z,HT=Z.id+'h',s=stage(Z.id),X=i=>32+i*470,CO=[vi,vi,pk,tl],load=k=>()=>clamp((S[k]||0)/100,0,1);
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
 drives(s,924,642,480,{mute:dm,fg:'#fff',bg:'#3a3a52',c:'#7d68ff',hot:Z.rd,spark:'#fff'});
 [['SSD','HDDTEMP'],['VRM','VRM'],['BOARD','BOARD']].forEach(([l,k],i)=>stat(s,1418+i*82,634,l,k,{mute:dm,fg:'#fff',vs:38,dy:44}));
 stat(s,1668,620,'DOWN','DOWN',{mute:dm,fg:'#fff',vs:34,dy:34,ls:20});stat(s,1868,620,'UP','UP',{mute:dm,fg:'#fff',vs:34,dy:34,ls:20,a:'r'});
 netgraph(s,1668,662,200,30,{bg:'#1a1a28',down:'#35c9dc',up:pk});
 flow(s,HT);doors(s,Z.door,HT,pk);
 return s;
});
