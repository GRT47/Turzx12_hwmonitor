const _thFn=(window.THEMES&&window.THEMES[CFG.theme])||themeH5;
const th=_thFn();
if(th&&th.svg){
 [...th.svg.querySelectorAll('text')].forEach(t=>{t.textContent=t.textContent.replace('10240',CFG.vram).replace('32690',CFG.ram)});
 document.body.appendChild(th.svg);
 th.svg.style.transform=CFG.rotate===270?'translate(0,1920px) rotate(-90deg)':CFG.rotate===90?'translate(720px,0) rotate(90deg)':'';
}
function draw(){LIVE.forEach(f=>f())}
let from={},to={},t0=performance.now(),last=0,first=true;
/* 1초마다 파이썬이 호출한다. 없는 값은 '--' */
window.feed=d=>{
 if(Array.isArray(d.cores))ARR.cores=d.cores;if(Array.isArray(d.drives))ARR.drives=d.drives;if(d.uptime)TXT.uptime=d.uptime;
 from={...S};
 for(const k of KEYS){const v=Number.isFinite(d[k])?d[k]:NaN;to[k]=v;if(!Number.isFinite(from[k]))from[k]=first?0:v;
  E[k]=Number.isFinite(v)?(Number.isFinite(E[k])?E[k]+(v-E[k])*CFG.smooth:v):NaN;
  to[k]=E[k];H[k].push(E[k]);H[k].shift()}
 first=false;
 t0=performance.now();PH=0;calmNumbers(t0);
 if(CFG.animate===false){for(const k of KEYS)S[k]=to[k];PH=1;PULSE=1;ANIM=false;draw();FX.forEach(f=>f(null))}
};
window.setWeather=d=>{Object.assign(W,d)};
function frame(now){
 requestAnimationFrame(frame);if(now-last<1000/CFG.fps-5)return;DT=Math.min(.2,(now-last)/1000);last=now;NOW=now;
 const q=Math.max(0,Math.min(1,(now-t0)/1000)),e=1-Math.pow(1-Math.min(1,q*1.15),3);
 for(const k in to)S[k]=Number.isFinite(to[k])?from[k]+(to[k]-from[k])*e:NaN;
 PH=q;PULSE=.6+.4*Math.cos(now/240);draw();FX.forEach(f=>f(now));
}
draw();if(CFG.animate!==false)requestAnimationFrame(frame);
