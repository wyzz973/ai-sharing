(function(){
'use strict';
var root=document.documentElement;
var stage=document.querySelector('.stage');
var scenes=[].slice.call(document.querySelectorAll('.scene'));
var N=scenes.length,cur=0,step=0,narrow=null;
var reduce=!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)||/[?&]static\b/.test(location.search);
if(reduce)root.classList.add('still');
var partLis=[].slice.call(document.querySelectorAll('.parts span'));
var under=document.querySelector('.parts i');
var pgn=document.getElementById('pgn'),pgt=document.getElementById('pgt');
var bar=document.querySelector('.bar i');
var stepsEl=document.querySelector('.steps');
var panel=document.querySelector('.notes-panel');
var tip=document.querySelector('.tip');
if(pgt)pgt.textContent=N;

function maxStep(sc){return +(sc.getAttribute('data-steps')||0)}

/* ----- counters ----- */
function fmt(v,dec){return dec?v.toFixed(dec):String(Math.round(v))}
[].forEach.call(document.querySelectorAll('[data-count]'),function(el){el.setAttribute('data-final',el.textContent)});
function countUp(scope){
  if(reduce)return;
  var list=[].slice.call(scope.querySelectorAll('[data-count]'));
  if(scope.hasAttribute&&scope.hasAttribute('data-count'))list.push(scope);
  list.forEach(function(el){
    var to=parseFloat(el.getAttribute('data-count')),from=parseFloat(el.getAttribute('data-from')||'0');
    var dur=+(el.getAttribute('data-dur')||1200),dec=+(el.getAttribute('data-dec')||0),delay=+(el.getAttribute('data-delay')||0);
    var t0=null;el.textContent=fmt(from,dec);
    cancelAnimationFrame(el._raf);
    function tick(now){
      if(t0===null)t0=now+delay;
      var p=Math.min(1,Math.max(0,(now-t0)/dur)),e=1-Math.pow(1-p,3);
      if(p<1){el.textContent=fmt(from+(to-from)*e,dec);el._raf=requestAnimationFrame(tick)}
      else el.textContent=el.getAttribute('data-final');
    }
    el._raf=requestAnimationFrame(tick);
  });
}
function settle(scope){
  [].forEach.call(scope.querySelectorAll('[data-count]'),function(el){cancelAnimationFrame(el._raf);el.textContent=el.getAttribute('data-final')});
}

/* ----- builds ----- */
function setOn(sc,st,animate){
  var els=sc.querySelectorAll('[data-s]');
  for(var i=0;i<els.length;i++){
    var el=els[i],a=+el.getAttribute('data-s'),e=el.hasAttribute('data-e')?+el.getAttribute('data-e'):1e9;
    var on=st>=a&&st<e,was=el.classList.contains('on');
    if(on!==was){el.classList.toggle('on',on);if(on&&animate)countUp(el)}
  }
  if(!animate)settle(sc);
  sc.setAttribute('data-step',st<0?'':st>90?'all':st);
}
/* ----- embedded clips: play while their step is showing, silent until clicked ----- */
var clips=[].slice.call(document.querySelectorAll('video[data-auto]'));
function syncMedia(){
  clips.forEach(function(v){
    var g=v.closest('[data-s]'),sc=v.closest('.scene'),box=v.closest('.ov');
    var on=!narrow&&sc.classList.contains('active')&&(!g||g.classList.contains('on'));
    if(on){
      if(v.paused){try{v.currentTime=0}catch(e){}var p=v.play();if(p&&p.catch)p.catch(function(){})}
    }else{
      if(!v.paused)v.pause();
      v.muted=true;if(box)box.classList.remove('loud');
    }
  });
}
document.addEventListener('click',function(e){
  var box=e.target&&e.target.closest&&e.target.closest('.ov[data-sound]');
  if(!box)return;
  var v=box.querySelector('video');if(!v)return;
  v.muted=!v.muted;box.classList.toggle('loud',!v.muted);
  if(!v.muted){try{v.currentTime=0}catch(err){}var p=v.play();if(p&&p.catch)p.catch(function(){})}
});
function show(i,st,instant){
  var sc=scenes[i],changed=(i!==cur)||!sc.classList.contains('active');
  cur=i;step=st;
  if(changed){
    if(openV!==null){openV=null;layoutChart()}
    scenes.forEach(function(s){if(s!==sc)s.classList.remove('active')});
    sc.classList.add('instant');setOn(sc,-1,false);void sc.offsetWidth;
    if(instant||reduce){
      setOn(sc,st,false);sc.classList.add('active');void sc.offsetWidth;
      setTimeout(function(){sc.classList.remove('instant')},60);
    }else{
      /* the off state is flushed above, so switching .on here starts the transitions without waiting for a frame */
      sc.classList.remove('instant');sc.classList.add('active');void sc.offsetWidth;
      setOn(sc,st,true);
    }
  }else setOn(sc,st,!reduce);
  chrome();
  syncMedia();
}
function showAll(){
  scenes.forEach(function(sc){sc.classList.add('instant','active');setOn(sc,99,false)});
  void stage.offsetWidth;
  setTimeout(function(){scenes.forEach(function(sc){sc.classList.remove('instant')})},60);
  syncMedia();
}
function next(){if(narrow)return;var m=maxStep(scenes[cur]);if(step<m)show(cur,step+1);else if(cur<N-1)show(cur+1,0)}
function prev(){if(narrow)return;if(step>0)show(cur,step-1);else if(cur>0)show(cur-1,maxStep(scenes[cur-1]),true)}
function nextScene(){if(narrow)return;if(cur<N-1)show(cur+1,0)}
function prevScene(){if(narrow)return;if(step>0)show(cur,0,true);else if(cur>0)show(cur-1,0,true)}

/* ----- chart rows that open to show the same vendor's other models ----- */
var chartRows=[].slice.call(document.querySelectorAll('.chart .row')),openV=null;
var tipTimer=null,tipEl=null,tipMute=null;
function layoutChart(){
  var top=50,lastMain=0;
  chartRows.forEach(function(r){
    var isX=r.classList.contains('x'),h=isX?40:(openV?52:66),vis=!isX||r.getAttribute('data-of')===openV,yc;
    if(isX)r.classList.toggle('show',vis);
    else{var o=r.getAttribute('data-v')===openV;r.classList.toggle('open',o);if(r.classList.contains('exp'))r.setAttribute('aria-expanded',o?'true':'false')}
    if(vis){yc=top+h/2;top+=h;if(!isX)lastMain=yc}else yc=lastMain;
    r.style.transform='translateY('+yc+'px)';
  });
}
function toggleVendor(v){openV=openV===v?null:v;layoutChart()}
document.addEventListener('click',function(e){
  var r=e.target&&e.target.closest&&e.target.closest('.row.exp');
  if(r){
    e.stopPropagation();toggleVendor(r.getAttribute('data-v'));
    /* a mouse click should leave neither a focus ring nor a tooltip over the rows it just opened */
    tipMute=r;clearTimeout(tipTimer);if(tip)tip.hidden=true;
    if(document.activeElement&&document.activeElement.blur)document.activeElement.blur();
  }
},true);

/* ----- chrome: rail, progress, notes, hash ----- */
function placeUnder(){
  var li=document.querySelector('.parts span.cur');
  if(!under)return;
  if(li){under.style.width=li.offsetWidth+'px';under.style.transform='translateX('+li.offsetLeft+'px)';under.style.opacity=1}
  else under.style.opacity=0;
}
function renderNotes(){
  if(!panel||panel.hidden)return;
  var src=scenes[cur].querySelector('.notes');
  panel.innerHTML=src?src.innerHTML:'';
  var ps=panel.querySelectorAll('p'),best=null;
  for(var i=0;i<ps.length;i++){if(+ps[i].getAttribute('data-n')<=step)best=ps[i]}
  if(best){best.classList.add('cur');if(best.scrollIntoView)try{best.scrollIntoView({block:'nearest'})}catch(e){}}
}
function chrome(){
  var sc=scenes[cur],p=+(sc.getAttribute('data-part')||0);
  partLis.forEach(function(li){li.classList.toggle('cur',+li.getAttribute('data-p')===p)});
  placeUnder();
  if(pgn)pgn.textContent=cur+1;
  if(stepsEl){
    var ms=maxStep(sc),h='';
    if(ms>0)for(var k=0;k<=ms;k++)h+='<i'+(k<=step?' class="done"':'')+'></i>';
    stepsEl.innerHTML=h;
  }
  var total=0,done=0;
  scenes.forEach(function(s,i){var m=maxStep(s)+1;total+=m;if(i<cur)done+=m;else if(i===cur)done+=step+1});
  if(bar)bar.style.transform='scaleX('+(done/total).toFixed(4)+')';
  renderNotes();
  try{history.replaceState(null,'','#'+(cur+1)+(step?'.'+step:''))}catch(e){}
}
function toggleNotes(){if(!panel||narrow)return;panel.hidden=!panel.hidden;renderNotes()}
function fullscreen(){
  try{
    if(document.fullscreenElement)document.exitFullscreen();
    else{var r=root.requestFullscreen&&root.requestFullscreen();if(r&&r.catch)r.catch(function(){})}
  }catch(e){}
}

/* ----- sizing ----- */
function fit(){
  var w=root.clientWidth||window.innerWidth,h=root.clientHeight||window.innerHeight;
  var nw=w<=760;
  if(nw)root.style.removeProperty('--u');else root.style.setProperty('--u',(Math.min(w/1600,h/900)).toFixed(4)+'px');
  if(nw!==narrow){
    narrow=nw;root.classList.toggle('narrow',narrow);
    if(narrow){if(panel)panel.hidden=true;showAll()}
    else{scenes.forEach(function(s){s.classList.remove('active')});show(cur,step,true)}
  }
  placeUnder();
}

/* ----- runners (dots that travel along a path) and cues (timed class toggles) ----- */
var tracks=[],cues=[];
function gateOf(el){return el.closest('[data-s]')}
[].forEach.call(document.querySelectorAll('[data-run]'),function(el){
  var p=document.querySelector(el.getAttribute('data-run'));
  if(!p||!p.getTotalLength)return;
  var dur=+(el.getAttribute('data-dur')||2000);
  tracks.push({el:el,p:p,len:p.getTotalLength(),dur:dur,at:+(el.getAttribute('data-at')||0),hold:+(el.getAttribute('data-hold')||0),
    cycle:+(el.getAttribute('data-cycle')||dur),ease:el.getAttribute('data-ease')||'',wait:+(el.getAttribute('data-wait')||0),
    rev:el.hasAttribute('data-rev'),gate:gateOf(el),scene:el.closest('.scene'),vis:false});
});
[].forEach.call(document.querySelectorAll('[data-cue]'),function(el){
  var w=el.getAttribute('data-cue').split(',');
  cues.push({el:el,a:+w[0],b:+w[1],cycle:+(el.getAttribute('data-cycle')||0),wait:+(el.getAttribute('data-wait')||0),
    rest:el.hasAttribute('data-rest'),gate:gateOf(el),scene:el.closest('.scene'),on:false});
});
/* without motion, the marks that belong to the finished picture are simply shown */
if(reduce)cues.forEach(function(c){if(c.rest)c.el.classList.add('cue')});
function since(o,now){
  var key=o.gate||o.scene;
  var on=(narrow||o.scene.classList.contains('active'))&&(!o.gate||o.gate.classList.contains('on'));
  if(!on){key._t0=null;return -1}
  if(key._t0==null)key._t0=now;
  return now-key._t0;
}
function frame(now){
  var i,t,tc,loc,k,pt,vis,on;
  for(i=0;i<tracks.length;i++){
    var r=tracks[i];t=since(r,now)-r.wait;vis=false;
    if(t>=0&&!reduce){
      tc=t%r.cycle;loc=tc-r.at;
      if(loc>=0&&loc<=r.dur+r.hold){
        k=Math.min(1,loc/r.dur);
        if(r.ease==='in')k=Math.pow(k,2.2);
        else if(r.ease==='out')k=1-Math.pow(1-k,2.2);
        else if(r.ease==='io')k=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;
        if(r.rev)k=1-k;
        pt=r.p.getPointAtLength(k*r.len);
        r.el.setAttribute('transform','translate('+pt.x.toFixed(1)+' '+pt.y.toFixed(1)+')');
        vis=true;
      }
    }
    if(vis!==r.vis){r.vis=vis;r.el.style.opacity=vis?1:0}
  }
  for(i=0;i<cues.length;i++){
    var c=cues[i];t=since(c,now)-c.wait;on=false;
    if(reduce)continue;
    if(t>=0){tc=c.cycle?t%c.cycle:t;on=tc>=c.a&&tc<c.b}
    if(on!==c.on){c.on=on;c.el.classList.toggle('cue',on)}
  }
  requestAnimationFrame(frame);
}

/* ----- input ----- */
window.addEventListener('keydown',function(e){
  if(e.metaKey||e.ctrlKey||e.altKey)return;
  var k=e.key,onCtl=e.target&&e.target.closest&&e.target.closest('button,a');
  if((k===' '||k==='Enter')&&onCtl)return;
  var onRow=e.target&&e.target.closest&&e.target.closest('.row.exp');
  if((k===' '||k==='Enter')&&onRow){e.preventDefault();toggleVendor(onRow.getAttribute('data-v'));return}
  if(k==='ArrowRight'||k===' '||k==='PageDown'||k==='Enter'){e.preventDefault();next()}
  else if(k==='ArrowLeft'||k==='PageUp'||k==='Backspace'){e.preventDefault();prev()}
  else if(k==='ArrowDown'){if(!narrow){e.preventDefault();nextScene()}}
  else if(k==='ArrowUp'){if(!narrow){e.preventDefault();prevScene()}}
  else if(k==='Home'){if(!narrow){e.preventDefault();show(0,0,true)}}
  else if(k==='End'){if(!narrow){e.preventDefault();show(N-1,maxStep(scenes[N-1]),true)}}
  else if(k==='n'||k==='N'){toggleNotes()}
  else if(k==='f'||k==='F'){fullscreen()}
});
var swiped=0;
stage.addEventListener('click',function(e){
  if(narrow||Date.now()-swiped<400)return;
  if(e.target.closest('button,a,.notes-panel,[data-noadv]'))return;
  next();
});
var bp=document.getElementById('b-prev'),bn=document.getElementById('b-next');
if(bp)bp.addEventListener('click',function(){prev();bp.blur()});
if(bn)bn.addEventListener('click',function(){next();bn.blur()});
var tx=null,ty=null;
stage.addEventListener('touchstart',function(e){if(e.touches.length===1){tx=e.touches[0].clientX;ty=e.touches[0].clientY}},{passive:true});
stage.addEventListener('touchend',function(e){
  if(narrow||tx===null)return;
  var dx=e.changedTouches[0].clientX-tx,dy=e.changedTouches[0].clientY-ty;tx=null;
  if(Math.abs(dx)>50&&Math.abs(dx)>Math.abs(dy)*1.5){swiped=Date.now();if(dx<0)next();else prev()}
},{passive:true});

/* ----- hover details on chart rows ----- */
function tipFor(el,x,y){
  var parts=el.getAttribute('data-tip').split('|');
  tip.textContent='';
  parts.forEach(function(s,i){var n=document.createElement(i?'div':'b');n.textContent=s;tip.appendChild(n)});
  tip.hidden=false;
  var w=tip.offsetWidth,h=tip.offsetHeight,vw=root.clientWidth,vh=root.clientHeight;
  var px=Math.min(vw-w-8,x+16),py=y+18;if(py+h>vh-8)py=y-h-12;
  tip.style.left=Math.max(8,px)+'px';tip.style.top=Math.max(8,py)+'px';
}
if(tip){
  document.addEventListener('pointermove',function(e){
    var el=e.target&&e.target.closest&&e.target.closest('[data-tip]');
    if(!el){clearTimeout(tipTimer);tipEl=null;tipMute=null;tip.hidden=true;return}
    if(tipMute&&el.closest('.row')===tipMute){tip.hidden=true;return}
    tipMute=null;
    var x=e.clientX,y=e.clientY;
    if(el===tipEl&&!tip.hidden){tipFor(el,x,y);return}
    if(el!==tipEl){tip.hidden=true;tipEl=el}
    /* show only once the pointer rests on a row */
    clearTimeout(tipTimer);tipTimer=setTimeout(function(){tipFor(el,x,y)},450);
  });
  document.addEventListener('focusin',function(e){
    var el=e.target&&e.target.closest&&e.target.closest('[data-tip]');
    if(el){var b=el.getBoundingClientRect();tipFor(el,b.left+b.width*.45,b.top+b.height*.5)}
  });
  document.addEventListener('focusout',function(){tip.hidden=true});
}

/* ----- start ----- */
var m=/^#(\d+)(?:\.(\d+))?$/.exec(location.hash||'');
if(m){cur=Math.min(N-1,Math.max(0,m[1]-1));step=Math.min(maxStep(scenes[cur]),+(m[2]||0))}
window.addEventListener('resize',fit);
fit();
if(!narrow){
  if(cur===0&&step===0){scenes[0].classList.remove('active');show(0,0)}
}
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(placeUnder);
requestAnimationFrame(frame);
})();
