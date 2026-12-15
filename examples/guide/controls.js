  function toggle(id) {
    const element=get(id), next=element.getAttribute("aria-pressed")!=="true";
    element.setAttribute("aria-pressed",String(next));
    return next;
  }
  get("variation").onclick=()=>{
    const active=toggle("variation");
    get("variation").textContent=active?"Include ε variation":"ε variation off";
    get("root-equation").textContent=active?"W = A + jB + εD / (2(A + jB))":"W = A + jB";
    get("residual-label").textContent=active?"W² = X":"W² = body of X";
    rebuild();
    jump(track.value);
  };

  function displayWave(view,centers,z,t,turns,distances) {
    const angle=Number(get("wave-position").value)*PI/24;
    const point=add([1,0],polar(1,angle));
    get("moving").insertAdjacentHTML("beforeend",circle([155+94*point[0],130-94*point[1]],4.5,color.light));
    const [p,m]=centers.map(c=>mul(polar(1,-t),sub(point,c)));
    const tangent=mul(model.direction,polar(1,z-t));
    get("wave-angle").textContent=fmt(angle/PI)+"π";
    get("wave-plus").textContent=pair(p);
    get("wave-minus").textContent=pair(m);
    get("view-plus").hidden=view==="hidden"||view==="minus";
    get("view-minus").hidden=view==="hidden"||view==="plus";
    get("wave-basis").textContent=view==="both"?
      `F = (${pair(scale(add(p,m),.5))}) + j (${pair(scale(sub(p,m),.5))}) + ε (${pair(tangent)}). The first two terms are the half-sum and half-difference.`:
      view==="hidden"?"Choose which zeros lie inside, then reveal both channels.":
      `The selected channel has variation ${pair(tangent)}. Reveal both to reconstruct F.`;
    if (view==="hidden") get("wave-result").textContent="Will the root return as 1, −1, j or −j times its initial value?";
    if (view==="plus"||view==="minus") {
      const i=Number(view==="minus");
      get("wave-result").textContent=abs(distances[i]-1)<1e-10?
        "The selected zero lies on the circle. The lift breaks here.":
        `Selected channel · ${turns[i]} turn${turns[i]?"":"s"}. Check the other channel before predicting the factor.`;
    }
  }

  function exchange() {
    const tau=Number(get("duration").value)*PI/48;
    const swap=get("exchange").value==="swap";
    const seeded=get("seed").getAttribute("aria-pressed")==="true";
    const share=swap?sin(tau)**2:0, variation=swap?tau*sin(2*tau):0;
    get("duration-value").textContent=fmt(tau/PI)+"π";
    for (const [id,power,dp] of [["plus",1-share,-variation],["minus",share,variation]]) {
      get("power-"+id).textContent=pct(power)+(seeded?" · ∂/∂κ = "+fmt(dp,4):" · seed off");
      get("meter-"+id).value=power;
    }
    get("exchange-result").textContent=swap?
      "The pair is (cos τ, i sin τ). At a quarter turn all intensity has moved to the minus channel.":
      "The pair is (exp(iτ), 0). Multiplication alone leaves the second channel empty.";
  }
  get("exchange").onchange=get("duration").oninput=exchange;
  get("seed").onclick=()=>{get("seed").textContent=toggle("seed")?"ε seed on":"ε seed off"; exchange();};
  exchange();

  function measurement() {
    const slider=get("phase-scan");
    const step=Number(slider.value), count=Number(slider.max);
    const angle=2*PI*step/count;
    const diagonal=get("diagonal").getAttribute("aria-pressed")==="true";
    const places=diagonal?Number(get("meter-places").value):4;
    const x=cos(angle), y=sin(angle);
    const degrees=360*step/count;
    get("scan-value").textContent=`${degrees}° · ${fmt(angle/PI)}π`;
    slider.setAttribute("aria-valuetext",`${degrees} degrees`);
    get("precision").hidden=get("quarter").hidden=!diagonal;
    const common=`0°\u00a0${fmt((2+x)/4,places)}  ·  90°\u00a0${fmt((2-x)/4,places)}`;
    const a=fmt((2+y)/4,places), b=fmt(3/4,places);
    for(const [id,value] of [["a",a],["b",b]]) {
      get("meter-"+id).textContent=common+(diagonal?"  ·  45°\u00a0"+value:"");
    }
    get("contrasts").hidden=!diagonal;
    const status=get("measurement-result");
    if (diagonal) {
      // Only a quarter turn gives exact equality. Compare the strings separately.
      const gap=(1-y)/4;
      if (4*step===count) {
        status.textContent="At 90° (π/2) the two paths give exactly the same three readings.";
      } else {
        const verdict=a===b?"Rounding hides the difference. Try four decimal places.":
          "The diagonal readings distinguish the paths.";
        status.textContent=`${verdict} The model gap at 45° is ${fmt(gap,6)}.`;
      }
    } else {
      status.textContent="The two pairs agree at every angle. A third reading can distinguish the paths.";
    }
    const at=(i,x,y)=>[140+280*i+69*x,101-69*y];
    const {mint,amber,grid,light}=color;
    let diagram="";
    for(const i of [0,1]) {
      diagram+=path([at(i,-1.4,0),at(i,1.4,0)],grid)+path([at(i,0,-1.2),at(i,0,1.2)],grid);
      diagram+=circle(at(i,0,0),3.2,light);
      diagram+=i?path([at(i,-1,1),at(i,1,1)],mint,3):circle(at(i,0,0),69,"none",mint,3);
      diagram+=circle(at(i,x,i?1:y),7,amber,colorBackground(),1.7);
      diagram+=label([140+280*i,206],i?"B · no exchange":"A · exchange",light);
    }
    get("contrast-plot").innerHTML=diagram;
    const background=Number(get("background").value)/32;
    get("offset-value").textContent=get("background").value+"/32";
    const major=sqrt(25/16+2*background);
    get("offset-result").textContent=`The focus stays at horizontal coordinate 0.75. The apparent semimajor axis is ${fmt(major)}. The apparent mark is at ${pct((1-.75/major)/2)}.`;
  }
  get("diagonal").onclick=()=>{get("diagonal").textContent=toggle("diagonal")?"Hide 45°":"Add 45°";measurement();};
  get("quarter").onclick=()=>{
    const slider=get("phase-scan");
    slider.value=Number(slider.max)/4;
    measurement();
    slider.focus({preventScroll:true});
  };
  get("meter-places").onchange=get("background").oninput=get("phase-scan").oninput=measurement;
  measurement();
