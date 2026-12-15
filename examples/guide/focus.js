// The generated file contains only real path coordinates, never a table of answers.
(() => {
  "use strict";
  const get = id => document.getElementById(id);
  const model = JSON.parse(get("guide-data").textContent);
  const { abs, sin, cos, atan2, hypot, sqrt, PI } = Math;
  const add = ([a,b],[c,d]) => [a+c,b+d];
  const sub = ([a,b],[c,d]) => [a-c,b-d];
  const scale = ([a,b],k) => [k*a,k*b];
  const mul = ([a,b],[c,d]) => [a*c-b*d,a*d+b*c];
  const conj = ([a,b]) => [a,-b];
  const dot = ([a,b],[c,d]) => a*c+b*d;
  const norm = a => dot(a,a);
  const div = (a,b) => scale(mul(a,conj(b)),1/norm(b));
  const polar = (r,t) => [r*cos(t),r*sin(t)];
  const root = ([x,y]) => polar(sqrt(hypot(x,y)),atan2(y,x)/2);
  const nearest = (next,old) => dot(next,old)<0 ? scale(next,-1) : next;
  const fmt = (x,k=3) => (abs(x)<.5*10**(-k)?0:x).toFixed(k).replace("-","−");
  const pair = ([x,y],unit="i") => `${fmt(x)} ${y<0?"−":"+"} ${fmt(abs(y))}${unit}`;
  const pct = x => `${Number((100*x).toFixed(2))}%`;
  const color = { mint:"#80e6d5",amber:"#ffd483",light:"#e8f3ec",grid:"#3a6060",red:"#ff9a79",dim:"#aac8c2" };
  const path = (points,stroke,width=2,dash="") =>
    `<polyline points="${points.map(p=>p.join(",")).join(" ")}" fill="none" stroke="${stroke}" stroke-width="${width}" stroke-dasharray="${dash}" stroke-linejoin="round" stroke-linecap="round"/>`;
  const circle = ([x,y],r,fill,stroke="none",width=1,extra="") =>
    `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${width}" ${extra}/>`;
  const label = ([x,y],s,fill=color.dim,minor=false) =>
    `<text x="${x}" y="${y}" fill="${fill}" text-anchor="middle" class="${minor?"minor":""}">${s}</text>`;
  const track = get("scrub");
  let loop="right", frames=[], screen=[], observed=[], animation=0, choice="",project;
  function rebuild() {
    const p = Number(get("shift").value)/256;
    const D = model.direction, seed = get("variation").getAttribute("aria-pressed")==="true" ? D : [0,0];
    let old, turns=[0,0];
    frames = model.paths[loop].vertices.map(z => {
      const u=add(z,scale(D,p)), channels=[[u[0]-1,u[1]],[u[0]+1,u[1]]];
      const roots=channels.map((value,i)=>{
        const proposed=root(value);
        if (!old) return proposed;
        const a=old.channels[i];
        turns[i]+=atan2(a[0]*value[1]-a[1]*value[0],dot(a,value))/(2*PI);
        return nearest(proposed,old.roots[i]);
      });
      const [rp,rm]=roots, dp=div(seed,scale(rp,2)), dm=div(seed,scale(rm,2));
      const A=scale(add(rp,rm),.5), B=scale(sub(rp,rm),.5);
      const da=scale(add(dp,dm),.5), db=scale(sub(dp,dm),.5);
      const a=norm(A)+norm(B), P=norm(B)/a;
      const rate=2*(dot(B,db)-P*(dot(A,da)+dot(B,db)))/a;
      const coeff=[A[0],B[0],A[1],B[1],da[0],db[0],da[1],db[1]];
      const error=Math.max(...roots.flatMap((r,i)=>[
        hypot(...sub(mul(r,r),channels[i])),
        hypot(...sub(scale(mul(r,i?dm:dp),2),D)),
      ]));
      const q=mul(rp,conj(rm));
      old={z,u,channels,roots,q,P,a,rate,coeff,error,turns:[...turns]};
      return old;
    });
    const sx=181/Math.max(1.65,...frames.map(f=>abs(f.z[0])));
    const sy=101/Math.max(1.06,...frames.map(f=>abs(f.z[1])));
    const zoom=Math.min(sx,sy);
    project=([x,y])=>[200+x*zoom,130-y*zoom];
    screen=frames.map(f=>project(f.z));
    observe();
  }
  function observe() {
    // M = [[x,y],[0,1]] is obtained independently from the real field
    // at two times. With polarizers the diagonal contrast supplies G12.
    let previous=[1,0], misses=0;
    observed=[];
    const stride=model.steps/Number(get("density").value);
    for(let k=0;k<=model.steps;k+=stride) {
      const {u:[x,y],q}=frames[k];
      const xx=x*x+y*y, yy=1, xy=y;
      const readings=[xx/2,yy/2,(xx+yy+2*xy)/4];
      const [h,v,d]=readings;
      const [re,im]=get("method").value==="time"?[xx-yy,2*xy]:[2*(h-v),4*d-2*(h+v)];
      const gap=hypot(re,im), radius=sqrt((xx+yy+gap)/2);
      const candidate=polar(sqrt(gap),atan2(im,re)/2);
      const tied=abs(dot(candidate,previous))<1e-12;
      const focus=nearest(candidate,previous);
      const missed=dot(q,focus)<0;
      if(missed) misses++;
      observed.push({k,focus,readings,radius,missed,misses,tied,P:(1-focus[0]/radius)/2});
      previous=focus;
    }
  }
  function scene(f,eye) {
    const {mint,amber,light,grid,red,dim}=color;
    const [x,y]=f.u,p=Number(get("shift").value)/256;
    let sky=path([[12,130],[388,130]],grid,1)+path([[200,15],[200,241]],grid,1);
    sky+=path(screen,"#5a938e",2.5,"5 5")+path(screen.slice(0,eye.k+1),mint,3.8);
    for (const sign of [-1,1]) {
      const at=project(sub([sign,0],scale(model.direction,p)));
      sky+=circle(at,5.4,colorBackground(),red,2.4);
      sky+=label(add(at,[0,24]),(sign>0?"+1":"−1")+(p?"*":""),red);
    }
    sky+=circle(screen[0],10,"none",dim,1.5);
    sky+=circle(screen[eye.k],7,amber,colorBackground(),2.3);
    sky+=label([200,257],`ζ = ${pair(f.z)}`,light,true);
    get("walk").innerHTML=sky;
    const r=eye.radius;
    const xy=([u,v])=>[200+100*u/r,121-100*v/r];
    let optic=path([[43,121],[357,121]],grid,1)+path([[200,15],[200,227]],grid,1);
    optic+=circle([200,121],100,"none","#69968e",1.3,'stroke-dasharray="3 5"');
    const outline=Array.from({length:145},(_,i)=>xy([x*cos(i*PI/72)+y*sin(i*PI/72),sin(i*PI/72)]));
    optic+=path(outline,mint,3);
    const chosen=xy(eye.focus),other=xy(scale(eye.focus,-1));
    optic+=path([other,chosen],dim,1.2,"4 4");
    optic+=circle(other,6,colorBackground(),light,2);
    optic+=path([chosen,[chosen[0],233]],amber,1.3,"3 5");
    optic+=path([[100,232],[300,232]],grid,3);
    optic+=path([[chosen[0],232],[300,232]],amber,4);
    optic+=circle(chosen,8,amber,colorBackground(),2);
    if(eye.missed) optic+=circle(xy(f.q),13,"none",red,2.3,'stroke-dasharray="5 3"');
    optic+=label([300,255],"0%",dim,true)+label([100,255],"100%",dim,true);
    optic+=label([200,255],pct(eye.P),amber,true);
    get("optic").innerHTML=optic;
    get("optic").setAttribute("aria-label",`Marked focus at ${pct(eye.P)}. ${eye.missed?"Reference focus differs.":"Agrees with the reference."}`);
  }
  function colorBackground(){return "#0c3034";}
  function draw() {
    const index=Number(track.value), eye=observed[index], f=frames[eye.k], p=Number(get("shift").value)/256;
    scene(f,eye);
    const end=eye.k===model.steps, factor=returnFactor(f.turns);
    const swap=factor==="j"||factor==="−j";
    get("share").textContent=pct(eye.P);
    const seeded=get("variation").getAttribute("aria-pressed")==="true";
    get("rate").textContent=seeded?fmt(eye.missed?-f.rate:f.rate):"off";
    get("return").textContent=end?factor:index?"in transit":"start";
    get("count").textContent=`${index} / ${track.max}`;
    track.setAttribute("aria-valuetext",`Step ${index} of ${track.max}. Mark at ${pct(eye.P)}`);
    const score=choice?(choice===(swap?"swap":"same")?"Correct. ":"Try again. "):"";
    const reason=swap?"One root changed sign. The mark switches sides.":factor==="−1"?"Both roots changed sign. The focus is unchanged.":"Neither root changed sign. The mark returns.";
    get("verdict").textContent=end?score+reason+(eye.missed?" Sparse tracking missed the exchange.":""):index?"The field varies along the loop. Watch the gold dot on each diagram.":choice?"Prediction saved. Play the loop or move the slider.":"Choose a prediction, then play. You can also move the slider with the arrow keys.";
    get("observed").textContent=get("method").value==="time"?
      `Real electric vectors at phases 0 and π/2 are (${fmt(f.u[0])}, 0) and (${fmt(f.u[1])}, 1).`:
      `Mean squared projections at 0°, 90°, 45° are ${eye.readings.map(x=>fmt(x)).join(", ")}.`;
    get("sparse").textContent=eye.tied?"At this step the nearest choice is ambiguous.":`Marked position ${pct(eye.P)}. Continued root ${pct(f.P)}. ${eye.misses} disagreement${eye.misses===1?"":"s"} in ${index+1} observations.${eye.missed?" The displayed rate follows the selected mark.":""}`;
    get("plus-root").textContent=`${pair(f.roots[0])}   ·   ${fmt(f.turns[0],2)} turns`;
    get("minus-root").textContent=`${pair(f.roots[1])}   ·   ${fmt(f.turns[1],2)} turns`;
    get("basis-grid").innerHTML=["1","j","i","ij","ε","εj","εi","εij"].map((unit,k)=>`<div><strong>${unit}</strong><span>${fmt(f.coeff[k],4)}</span></div>`).join("");
    get("residual").textContent="max channel residual "+f.error.toExponential(1);
    get("amount").textContent=fmt(p,5);
    get("effect").textContent= !seeded ? `P = ${pct(f.P)}. With the seed off the four ε coefficients vanish. The body and the position stay fixed.` : `Continued root at step ${index}. P = ${pct(f.P)}, ∂P/∂p = ${fmt(f.rate,5)}. ${p===0 && (index===0||end)?(f.P>.5?"Exactly 4/5 + (8/25)ε.":"Exactly 1/5 − (8/25)ε."):""}`;
    get("run").textContent=animation?"Pause":end?"Replay":"Play loop";
  }
  function stop(){
    cancelAnimationFrame(animation);
    animation=0;
  }
  function jump(index){
    stop();
    track.value=index;
    draw();
  }
  function predict(value) {
    choice=value;
    document.querySelectorAll("[data-guess]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.guess===choice));
  }
  for(const button of document.querySelectorAll("[data-path]")) button.onclick=()=>{
    loop=button.dataset.path;
    document.querySelectorAll("[data-path]").forEach(b=>b.setAttribute("aria-pressed",b===button));
    predict("");
    rebuild();
    jump(0);
  };
  for(const button of document.querySelectorAll("[data-guess]")) button.onclick=()=>{
    predict(button.dataset.guess);
    jump(0);
  };
  get("density").onchange=()=>{
    const fraction=Number(track.value)/Number(track.max);
    track.max=get("density").value;
    observe();
    jump(Math.round(fraction*Number(track.max)));
  };
  get("method").onchange=()=>{observe();jump(track.value);};
  get("shift").oninput=()=>{rebuild();jump(track.value);};
  get("unshift").onclick=()=>{get("shift").value="0";rebuild();jump(track.value);};
  get("run").onclick=()=>{
    if(animation){stop();draw();return;}
    if(track.value===track.max)track.value=0;
    const start=performance.now(), initial=Number(track.value), n=Number(track.max);
    function tick(now){
      track.value=Math.min(n,initial+Math.floor(n*(now-start)/6500));
      animation=Number(track.value)<n?requestAnimationFrame(tick):0;
      draw();
    }
    animation=requestAnimationFrame(tick);
    draw();
  };
  get("rewind").onclick=()=>jump(0);
  get("finish").onclick=()=>jump(track.max);
  track.oninput=()=>jump(track.value);
  document.addEventListener("visibilitychange",()=>{if(document.hidden){stop();draw();}});
  function waveView(){
    const z=Number(get("depth").value)*PI/24,t=Number(get("clock").value)*PI/24;
    const centers=[polar(1,2*z-t),polar(-1,-2*z-t)];
    const view=get("wave-view").value;
    const {mint,red,amber,grid,light}=color;
    const xy=([x,y])=>[155+94*x,130-94*y];
    let svg=path([[15,130],[380,130]],grid,1)+path([[155,12],[155,248]],grid,1);
    svg+=circle(xy([1,0]),94,"none",mint,2.4);
    svg+=circle(xy([0,0]),94,"none",grid,1.3,'stroke-dasharray="4 4"');
    centers.forEach((v,i)=>{
      if(view==="hidden"||view===(i?"plus":"minus"))return;
      const p=xy(v);
      svg+=circle(p,i?6:9,i?red:"none",i?red:amber,2.5);
      svg+=label(add(p,[0,i?25:-17]),i?"−":"+",light);
    });
    get("moving").innerHTML=svg;
    const distances=centers.map(([x,y])=>hypot(x-1,y));
    const turns=distances.map(r=>Number(r<1));
    get("depth-value").textContent=fmt(z/PI)+"π";
    get("clock-value").textContent=fmt(t/PI)+"π";
    get("wave-result").textContent=distances.some(r=>abs(r-1)<1e-10)?
       "A zero lies on the circle. No regular lift exists along this path.":
       `Turns (${turns.join(", ")}). Return factor ${returnFactor(turns)}.`;
    displayWave(view,centers,z,t,turns,distances);
  }
  get("wave-view").onchange=waveView;
  get("wave-position").oninput=waveView;
  get("depth").oninput=get("clock").oninput=waveView;
  get("boundary").onclick=()=>{get("depth").value=0;get("clock").value=8;waveView();};
  get("depth-reset").onclick=()=>{get("depth").value=get("clock").value=0;waveView();};
  const maps=[
    ["i","i",(x,y)=>[cos(x)*Math.cosh(y),-sin(x)*Math.sinh(y)]],
    ["j","j",(x,y)=>[cos(x)*cos(y),-sin(x)*sin(y)]],
    ["e","ε",(x,y)=>[cos(x),-sin(x)*y]],
  ];
  const backgrounds=maps.map(([key,unit,apply])=>{
    const canvas=get("cos-"+key),g=canvas.getContext("2d"),n=canvas.width;
    for(let i=0;i<n;i++)for(let j=0;j<n;j++){
      const [x,y]=apply((i/(n-1)*2-1)*PI,(1-j/(n-1)*2)*PI);
      const h=atan2(y,x)*180/PI+170,l=13+60*hypot(x,y)/(1+hypot(x,y));
      g.fillStyle=`hsl(${h},58%,${l}%)`;
      g.fillRect(i,j,1,1);
    }
    canvas.onclick=e=>{
      const r=canvas.getBoundingClientRect();
      get("cx").value=Math.round(((e.clientX-r.left)/r.width*2-1)*PI*100);
      get("cy").value=Math.round((1-(e.clientY-r.top)/r.height*2)*PI*100);
      compare();
    };
    return g.getImageData(0,0,n,n);
  });
  function compare() {
    const x=Number(get("cx").value)/100,y=Number(get("cy").value)/100;
    get("cx-value").textContent=fmt(x,2);get("cy-value").textContent=fmt(y,2);
    maps.forEach(([key,unit,apply],i)=>{
      const c=get("cos-"+key),g=c.getContext("2d");
      g.putImageData(backgrounds[i],0,0);
      g.beginPath();
      g.arc(c.width*(1+x/PI)/2,c.height*(1-y/PI)/2,4.2,0,2*PI);
      g.fillStyle="white";g.fill();g.lineWidth=1.6;g.strokeStyle="#132f30";g.stroke();
      get("value-"+key).textContent=pair(apply(x,y),unit);
    });
  }
  get("cx").oninput=get("cy").oninput=compare;
  __GUIDE_CONTROLS__
  rebuild();draw();waveView();compare();
})();
