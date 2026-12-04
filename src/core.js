const CFG=Object.assign({theme:'h5',fps:30,rotate:90,vram:10240,ram:32690,number_interval:2,smooth:.4,base:''},window.CFG);
const asset=rel=>{if(!rel)return '';if(/^(?:file:|https?:|data:|blob:)/i.test(rel))return rel;return (CFG.base||'')+rel.replace(/^\/+/,'');};

const NS='http://www.w3.org/2000/svg', LIVE=[];
const S={}, H={}, FX=[];
let ANIM=true, PH=1, PULSE=1, NOW=0, DT=0;
const ARR={cores:[],drives:[]}, TXT={uptime:'--'};
const MAX={CPUPWR:150,GPUPWR:350,CPUFAN:2200};
const UNIT={VRM:'°',BOARD:'°',TDP:'%',CPULOAD:'%',GPULOAD:'%',RAMLOAD:'%',VLOAD:'%',DRVLOAD:'%',CPUTEMP:'°C',GPUTEMP:'°C',HOT:'°C',VTEMP:'°C',HDDTEMP:'°C',RTEMP:'°C',CPUPWR:' W',GPUPWR:' W'};
const D={};
function val(k,unit=true){
 const d=new Date(),z=n=>String(n).padStart(2,'0');
 if(k==='TIME')return z(d.getHours())+':'+z(d.getMinutes());
 if(k==='DATE')return d.getFullYear()+'-'+z(d.getMonth()+1)+'-'+z(d.getDate());
 if(k==='DOW')return '일월화수목금토'[d.getDay()]+'요일';
 if(k==='UPTIME')return TXT.uptime;
 const v=D[k];if(!Number.isFinite(v))return '--';
 return (DEC[k]?v.toFixed(DEC[k]):v)+(unit?(UNIT[k]||''):'');
}
const pct=k=>Math.max(0,Math.min(1,S[k]/(MAX[k]||100)));
const KEYS=['CPULOAD','CPUTEMP','CPUCLOCK','CPUPWR','CPUFAN','GPULOAD','GPUTEMP','HOT','VTEMP','GPUCLOCK','GPUPWR','VLOAD','VUSED','RAMLOAD','RUSED','RTEMP','DRVLOAD','HDDTEMP','DOWN','UP','VRM','BOARD','FAN1','FAN2','GPUFAN','CPUV','GPUV','DIMMV','MEMCLK','GPUMCLK','TDP','RFREE','DREAD','DWRITE'];
const DEC={CPUV:2,GPUV:2,DIMMV:2};
KEYS.forEach(k=>{H[k]=Array(49).fill(NaN)});
/* 숫자 안정화: E=평균값, D=화면 숫자. [표시 단위, 이만큼 달라져야 바뀜] */
const STEP={CPULOAD:[1,2],GPULOAD:[1,2],VLOAD:[1,1],RAMLOAD:[1,1],CPUTEMP:[1,1],GPUTEMP:[1,1],HOT:[1,1],VTEMP:[1,1],RTEMP:[1,1],HDDTEMP:[1,1],DRVLOAD:[1,1],
 CPUCLOCK:[50,60],GPUCLOCK:[15,20],CPUPWR:[1,2],GPUPWR:[1,2],VUSED:[10,30],RUSED:[10,50],CPUFAN:[10,20],DOWN:[1,1],UP:[1,1],
 VRM:[1,1],BOARD:[1,1],FAN1:[10,20],FAN2:[10,20],GPUFAN:[10,20],CPUV:[.01,.02],GPUV:[.01,.02],DIMMV:[.01,.02],MEMCLK:[1,10],GPUMCLK:[1,10],TDP:[1,2],RFREE:[10,50],DREAD:[1,1],DWRITE:[1,1]};
let E={},lastNum=-1e9;
function calmNumbers(now){
 const all=now-lastNum>=CFG.number_interval*1000-60;if(all)lastNum=now;
 for(const k of KEYS){
  const e=E[k];if(!Number.isFinite(e)){D[k]=NaN;continue}
  const [u,dz]=STEP[k];if(!Number.isFinite(D[k])){D[k]=Math.round(e/u)*u;continue}
  if(!all)continue;
  const net=k==='DOWN'||k==='UP',unit=net&&e>=1000?10:u;
  if(Math.abs(e-D[k])>=(net?Math.max(dz,D[k]*.05):dz)||(UNIT[k]==='%'&&(e<.5||e>99.4)))D[k]=Math.round(e/unit)*unit;
 }
}
function stage(id){
 const svg=document.createElementNS(NS,'svg');svg.setAttribute('viewBox','0 0 1920 720');svg.setAttribute('role','img');
 let uid=0; const cnt={};
 const el=(t,a,p=svg)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e};
 const A={l:'start',c:'middle',r:'end'};
 const live=(e,type,fn,box)=>{cnt[type]=(cnt[type]||0)+1;e.dataset.w=type;if(box)e._box=box;LIVE.push(fn);fn()};
 const api={svg,el,cnt,live,
  raw(s){const g=el('g',{});g.innerHTML=s;return g},
  txt(x,y,s,size,fill,o={}){const e=el('text',{x,y,'font-size':size,fill,'text-anchor':A[o.a||'l']});e.style.fontFamily=o.f||'var(--din)';e.style.fontWeight=o.w||400;if(o.st)e.style.fontStretch=o.st;if(o.ls)e.style.letterSpacing=o.ls+'px';e.textContent=s;return e},
  data(x,y,k,size,fill,o={}){const e=api.txt(x,y,'',size,fill,o);live(e,'수치',()=>{e.textContent=val(k,o.unit!==false)});return e},
  grad(c1,c2,a){const i=id+'g'+(uid++);const d=el('defs',{});const g=el('linearGradient',Object.assign({id:i,gradientUnits:'userSpaceOnUse'},a),d);el('stop',{offset:0,'stop-color':c1},g);el('stop',{offset:1,'stop-color':c2},g);return 'url(#'+i+')'},
  bar(x,y,w,h,k,o){
   const fill=o.c2?api.grad(o.c,o.c2,{x1:x,y1:0,x2:x+w,y2:0}):o.c;
   const c=id+'c'+(uid++),d=el('defs',{}),cp=el('clipPath',{id:c},d);el('rect',{x,y,width:w,height:h,rx:o.r||0},cp);
   const g=el('g',{'clip-path':'url(#'+c+')'});el('rect',{x,y,width:w,height:h,fill:o.bg},g);const r=el('rect',{x,y,height:h,fill,rx:o.r||0},g);
   live(g,'막대',()=>{r.setAttribute('width',Math.max(1,w*pct(k)));if(o.hot)r.setAttribute('fill',S[k]>=o.hot?o.hotc:fill)},[x,y,w,h]);
  },
  vbar(x,y,w,h,k,o){
   const n=o.n,gap=o.gap,bh=(h-gap*(n-1))/n,fill=api.grad(o.c,o.c2,{x1:0,y1:y+h,x2:0,y2:y}),g=el('g',{}),rs=[];
   for(let i=0;i<n;i++)rs.push(el('rect',{x,y:y+h-(i+1)*bh-i*gap,width:w,height:bh,fill},g));
   live(g,'단계 게이지',()=>{const m=Math.round(pct(k)*n);rs.forEach((r,i)=>r.setAttribute('fill',i<m?fill:o.bg))},[x,y,w,h]);
  },
  arc(cx,cy,r,w,k,o){ // AIDA64 사용자 게이지: 상태 이미지 16장(0~15칸)
   const N=15,gap=o.gap,pt=a=>{a=a*Math.PI/180;return (cx+r*Math.cos(a)).toFixed(2)+' '+(cy+r*Math.sin(a)).toFixed(2)};
   const fill=o.c2?api.grad(o.c,o.c2,{x1:cx-r,y1:0,x2:cx+r,y2:0}):o.c,g=el('g',{}),ps=[];
   for(let i=0;i<N;i++){const a=135+18*i+gap/2,b=135+18*(i+1)-gap/2;ps.push(el('path',{d:'M'+pt(a)+'A'+r+' '+r+' 0 0 1 '+pt(b),fill:'none','stroke-width':w},g))}
   live(g,'단계 게이지',()=>{const m=Math.round(pct(k)*N);ps.forEach((p,i)=>p.setAttribute('stroke',i<m?fill:o.bg))},[cx-r-w/2,cy-r-w/2,2*r+w,2*r+w]);
  },
  chart(x,y,w,h,k,o){
   const ci=id+'k'+(uid++);el('rect',{x,y:y-4,width:w,height:h+4},el('clipPath',{id:ci},el('defs',{})));const g=el('g',{'clip-path':'url(#'+ci+')'}),p=el('path',{fill:o.fill,stroke:'none'},g),l=el('path',{fill:'none',stroke:o.line||'none','stroke-width':o.lw||2,'stroke-linejoin':'round'},g);
   live(g,'그래프',()=>{
    const a=H[k],m=o.max||1,q=[];a.forEach((v,i)=>{if(Number.isFinite(v))q.push([(x+w*(i-PH)/(a.length-2)).toFixed(1),(y+h-h*Math.min(1,v/m)).toFixed(1)])});
    if(q.length<2){l.setAttribute('d','');p.setAttribute('d','');return}
    const pts=q.map(t=>t.join(' ')).join('L');
    l.setAttribute('d','M'+pts);p.setAttribute('d','M'+q[0][0]+' '+(y+h)+'L'+pts+'L'+q[q.length-1][0]+' '+(y+h)+'Z');
   },[x,y,w,h]);
  }
 };
 return api;
}

