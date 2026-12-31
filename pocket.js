// SPDX-License-Identifier: GPL-3.0-only (code). Original text CC BY 4.0.
(() => {
  "use strict";
  const $=id=>document.getElementById(id);
  const M=PocketMath;
  const cases={
    bluegrass:{
      chart:"G  |  C   D   ·   Two bars", bar:8,
      cue:"Listen for the light upstroke in the second bar. In A it follows the D bass note. In B it moves two beats earlier, just after C.",
      guide:"Bass", track:"the bass", dot:"● Downstroke　○ Upstroke",
      timing:"The upstrokes swing late. Snap to grid also makes the strings of a strum sound together.",
      views:["All guitar strokes","Downstrokes only"],
      notes:["A four-string strum counts once. Try one continuous stretch, then let a gap open in the middle.",
             "Cut the light upstrokes and both hands mark exactly the same eight beats. The change disappears."],
      shape:"x??xxxx"
    },
    dobro:{
      chart:"G  |  D   ·   Two bars", bar:6,
      cue:"Follow the third note. In A there’s a fresh pick. In B the same pitch slides into place. Listen for the next place where the two takes trade roles.",
      guide:"Pitch arrival", track:"pitch arrivals", dot:"● Pick",
      timing:"Both takes visit the same ten pitches in order. Snap to grid straightens the backing. The slides stay continuous.",
      views:["New picks","All pitch arrivals"],
      notes:["In each take the player picks six times and slides to four more notes. Try a reach of six before taking in one more eighth.",
             "Every slide landing now looks like a pick. The sequence of ten pitch arrivals is identical in both takes."],
      shape:"x???xxx"
    },
    bossa:{
      chart:"Dm7  |  G7   ·   Two bars", bar:8,
      cue:"Follow the top notes of the nylon guitar. B brings G7 in on the last eighth of bar one. A waits for the downbeat. Try it with the brush in, then take it away.",
      guide:"Rim click", track:"the rim clicks", dot:"● Guitar chord",
      timing:"The guitar leans a few milliseconds ahead of the beat. Snap to grid keeps the written anticipation.",
      views:["Guitar chords","Any instrument"],
      notes:["The guitarist plays seven chords in each take. A single stretch of four eighths can tell the parts apart.",
             "The brush sounds on every eighth. Any attack anywhere in the band now fills all sixteen slots in both takes."],
      shape:"xxxx"
    },
    seven:{
      chart:"Em7   ·   Four plus three", bar:4,
      cue:"Count four plus three. The guitar leaves one hole. In A the kick lands in that hole on five. In B the two players hit five together.",
      guide:"Kick", track:"the kick", dot:"● Guitar note",
      timing:"The kit also plays sixteenths between these pulses. Snap to grid keeps those subdivisions.",
      views:["Guitar notes","Guitar with kick"],
      notes:["Slide the missing note around the circle and A becomes B. Try counting only the attacks that coincide with the kick.",
             "Count a hit only when guitar and kick meet on an eighth. Their relationship survives even if we lose the downbeat."],
      shape:"x"
    }
  };

  let key,scene,score,parts,forecast,profile,test,position,other=false;
  let order="ab", context, source, gain, frame, current, epoch=0;
  const cache=new Map();
  const names=["a","b"];
  const pressed=(el,on)=>el.setAttribute("aria-pressed",String(on));
  const display=s=>Array.from(s,v=>v==="x"?"hit":"space").join(", ");
  const plural=k=>k===1?"pulse":"pulses";
  const flags=(...args)=>args.filter(Boolean).join(" ");

  // Draw the intended string motion before vibrato and release. Align the
  // middle of each score cell to its grid time, wrapping continuations.
  function traceNotes(){
    const span=800, step=30/score.bpm, cell=span/score.n;
    const pitches=[...score.a,...score.b].flatMap(e=>[e.midi,...(e.path||[]).map(v=>v[1])]);
    const low=Math.min(...pitches), high=Math.max(...pitches);
    const y=m=>66-58*(m-low)/(high-low);
    const svgPath=(cls,d)=>'<path class="'+cls+'" d="'+d+'"/>';
    const lines=Array.from(parts.guide,(_,i)=>svgPath("tick"+(i%scene.bar?"":" major"),
      "M"+(i+.5)*cell+" 0V74")).join("");
    $("traces").innerHTML=names.map(id=>{
      let events="";
      for(const e of score[id]){
        const start=cell*(.5+e.at+($("grid").checked?0:e.ms/(1000*step)));
        const last=start+cell*e.seconds/step;
        const moves=e.path||[];
        const endPitch=moves.length?moves[moves.length-1][1]:e.midi;
        for(const dx of last>span?[-span,0]:[0]){
          const p="M"+(start+dx)+" "+y(e.midi);
          const slide=moves.map(([t,m])=>"L"+(start+dx+cell*t/step)+" "+y(m)).join("");
          events+=svgPath("string",p+slide+"L"+(last+dx)+" "+y(endPitch));
          events+=svgPath("pick",p+"h.01");
        }
      }
      return '<div class="trace"><b>'+id.toUpperCase()+'</b>'+
        '<svg viewBox="0 0 800 74" preserveAspectRatio="none" aria-hidden="true">'+lines+events+
        svgPath("needle","M0 0V74")+'</svg></div>';
    }).join("");
    $("trace-note").textContent="Higher lines are higher pitches. Each dot starts a string. "+
      (key==="dobro"?"On a slide the line bends into the next note without another dot.":
       key==="bluegrass"?"Watch the strings of a strum line up when you snap to the grid.":
       key==="bossa"?"Follow the three notes of G7 across the bar line. The earlier chord stays early on the grid.":
       "Watch the notes ring across each other. A gap in the picking can still be full of sound.");
  }

  function drawScore(){
    const {base,guide}=parts;
    const labels=Array.from(guide,(_,i)=>key==="seven" ? i+1 : i%2===0 ? 1+i%scene.bar/2 : "+");
    $("score").innerHTML='<div class="gauge" aria-hidden="true"><span></span>'+
      labels.map(v=>'<span class="'+(v==="+"?"":"mainbeat")+'">'+v+'</span>').join("")+'</div>';
    [...base,guide].forEach((word,k)=>{
      const line=document.createElement("div");
      const tag=["A","B","◆"][k];
      line.className="part "+["a","b","shadow"][k];
      line.setAttribute("role","img");
      line.setAttribute("aria-label",(k===2?scene.guide:tag)+" — "+display(word));
      line.innerHTML="<b>"+tag+"</b>"+Array.from(word,(v,i)=>{
        const cls=flags(v==="x" && "attack",k<2 && v==="x" && key==="bluegrass" && i%2 && "lift",
          i===scene.bar && "divider",i%2===0 && key!=="seven" && "beat",
          k<2 && base[0][i]!==base[1][i] && "new");
        return '<i class="'+cls+'"></i>';
      }).join("");
      $("score").append(line);
    });
    $("legend").innerHTML="<strong>"+scene.dot+"　◆ "+scene.guide+"</strong>　Marks above and below show where the attacks change.";
    $("chart").textContent=scene.chart;
    $("tempo").textContent=score.n+" eighths · ♩ = "+score.bpm;
    $("cue").textContent=scene.cue;
    $("alone").textContent=key==="dobro"?"Dobro alone":"Guitar alone";
    $("track").textContent="Also track "+scene.track+" ◆";
    $("timing").textContent=scene.timing;
    $("strings").open=key==="dobro";
    traceNotes();
  }

  function drawTally(){
    const n=score.n, width=Number($("width").value);
    test=profile.tests[width-1];
    $("reach").textContent=width;
    $("start").textContent="Start "+(position+1);
    $("shape").textContent=test.mask;
    $("shape").setAttribute("aria-label","Selection "+test.mask.replaceAll("x","count ").replaceAll("?","skip "));
    const words=other?parts.alternate:parts.base;
    $("count-grid").innerHTML=words.map((word,j)=>{
      const tag=j?"B":"A", cls="part "+names[j];
      const {hits,total}=test[names[j]];
      const attacks=Array.from(word,(c,i)=>{
        const offset=(i-position+n)%n;
        return '<i class="'+flags(c==="x" && "attack",test.mask[offset]==="x" && "pick",i===position && "begin")+'"></i>';
      }).join("");
      const lights=hits.map((h,i)=>'<i class="'+flags(h%2 && "odd",i===position && "here")+'"></i>').join("");
      const here=hits[position];
      return '<div class="'+cls+'" role="img" aria-label="'+tag+' at start '+(position+1)+', '+here+' selected attacks">'+
        '<b>'+tag+'</b>'+attacks+'<span>'+here+' '+(here%2?"odd":"even")+'</span></div>'+
        '<div class="'+cls+' totals" role="img" aria-label="'+tag+' on at '+total+' of '+n+' starts">'+
        '<b></b>'+lights+'<strong>'+total+'/'+n+'</strong></div>';
    }).join("");
    $("split").textContent=test.gap ? "The light ends on "+test.a.total+" times in A and "+test.b.total+" in B." :
      "A and B tie at "+test.a.total+" out of "+n+".";
    drawHistory();
  }

  function look(changeView=false){
    profile=M.profile(other?parts.alternate:parts.base,$("single").checked,scene.shape);
    $("first").disabled=!profile.first;
    $("first").textContent=profile.first?"First split":"No split";
    if(changeView){
      $("width").value=profile.first || (key==="seven"?4:scene.shape.length);
      position=0;
      pressed($("regular"),!other);
      pressed($("alternate"),other);
      $("finding").textContent=scene.notes[Number(other)];
    }
    $("best").textContent="Reach includes the gap. We show the largest difference at this exact width. "+
      (profile.first?"The shortest test that separates A and B spans "+profile.first+" "+plural(profile.first)+".":
       "Every allowed test ties, even at full width.");
    drawTally();
  }

  function drawHistory(){
    const k=Number($("recent").value), {known,joint,next}=forecast;
    const guide=$("extra").checked?parts.guide:"";
    const live=guide ? (test.gap ? Math.max(...parts.base.map(s=>M.memory([s],guide))) :
      M.memory(parts.base,guide)) : (test.gap?known:joint);
    $("length").textContent=k;
    const saved=((joint-live)*30/score.bpm).toFixed(2);
    const clue=guide ? "tracking "+scene.track+(test.gap?" with the tally":"") : "this tally";
    $("saving").innerHTML=joint>live ?
      "For a sure answer at every position, "+clue+" cuts the wait from <strong>"+joint+" to "+live+
        " eighths</strong>. That saves "+saved+" seconds at this tempo." :
      "For a sure answer at every position you still need <strong>"+joint+" eighths</strong>. "+
        (joint===known ? "Even a known take can leave you unsure of your place." : "This tally leaves both takes possible.");
    const histories=parts.base.map((word,j)=>M.trail(word,next[j],k));
    const cues=next.map(i=>guide?M.trail(guide,i,k):"");
    let certain=0;
    document.querySelectorAll(".example").forEach((line,j)=>{
      const history=histories[j], row=line.querySelector(".demo");
      row.classList.toggle("guide",!!guide);
      row.innerHTML=Array.from(history,(c,i)=>'<i class="'+flags(c==="x" && "attack",cues[j][i]==="x" && "mark")+'"></i>').join("");
      row.setAttribute("role","img");
      row.setAttribute("aria-label",names[j].toUpperCase()+" history — "+display(history)+
        (guide?" with "+scene.track+" — "+display(cues[j]):""));
      const options=new Set(M.matches(parts.base,history,guide,cues[j])
        .filter(m=>!test.gap || m.take===j).map(m=>m.hit));
      const prediction=options.size===2 ? "Either" : options.has("x") ? "Attack" : "No attack";
      certain+=Number(options.size===1);
      line.querySelector("output").textContent="→ "+prediction;
    });
    const endings=parts.base.map((word,j)=>names[j].toUpperCase()+
      (word[next[j]]==="x"?" attacks on pulse ":" skips pulse ")+(next[j]+1)+". ").join("");
    $("explain").textContent=(histories[0]!==histories[1]?"The longer histories give the game away. ":
      cues[0]!==cues[1]?"The attacks match. The diamonds give away the difference. ":
      "The last "+k+" "+plural(k)+(k===1?" matches. ":" match. "))+endings+
      (certain===2?"The listener can call both endings.": "“Either” means the same clues also occur before the other ending.");
  }

  function errors(){
    const heard=parts.base.map((s,i)=>{
      const pulse=Number($("error-"+names[i]).value);
      $("change-"+names[i]).textContent=!pulse?"Clean":(s[pulse-1]==="x"?"Miss ":"Add ")+pulse;
      return M.variants(s)[pulse];
    });
    const masks=["xxxx","x???x","x?xxxx"];
    $("errors").innerHTML=masks.map(mask=>{
      const [a,b]=heard.map(s=>M.scan(s,mask).total);
      return '<tr><td><code>'+mask+'</code></td><td>'+a+'</td><td>'+b+'</td>'+
        (a===b?'<td>Tie</td>':'<td class="resolved">Split</td>')+'</tr>';
    }).join("");
    const short=Array.from({length:5},(_,i)=>Array.from(M.shapes(i+1))).flat();
    const tied=M.report(heard[0],short)===M.report(heard[1],short);
    $("collision").textContent=tied ?
      "Even all 15 shapes through width five tie here. The sixth pulse makes a difference of four." :
      "Some shape already distinguishes these two readings within five pulses. Try adding a chord at 6 in A and at 10 in B.";
  }

  let playVisible=true;
  function stopButton(){
    $("silence").hidden=current!=="loop" || playVisible;
  }
  new IntersectionObserver(([entry])=>{
    playVisible=entry.isIntersecting;
    stopButton();
  },{rootMargin:"-76px 0px 0px 0px"}).observe($("toggle"));

  function controls(){
    stopButton();
    $("toggle").textContent=current?"■ Stop":"▶ Play";
    for(const name of names){
      const button=$("hear-"+name);
      const active=current===name;
      button.textContent=(active?"■ Stop":"▶ Hear "+name.toUpperCase());
      pressed(button,active);
    }
  }

  function stop(){
    epoch++;
    cancelAnimationFrame(frame);
    if(source){
      const t=context.currentTime;
      source.onended=null;
      gain.gain.cancelScheduledValues(t);
      gain.gain.setTargetAtTime(0,t,.004);
      source.stop(t+.025);
      source=null;
    }
    document.querySelectorAll("#score .current, #score .now").forEach(el=>el.classList.remove("current","now"));
    document.querySelectorAll(".trace").forEach(el=>el.classList.remove("audible"));
    document.querySelectorAll(".example .playing").forEach(el=>el.classList.remove("playing"));
    current=null;
    controls();
  }

  function recording(sequence,clicks,k){
    if(clicks){
      const j=names.indexOf(sequence), word=parts.base[j], end=forecast.next[j];
      const guide=$("extra").checked?M.trail(parts.guide,end,k):"";
      const step=30/score.bpm;
      return {...PocketAudio.taps(step,M.trail(word,end,k),word[end],guide),step};
    }
    const grid=$("grid").checked, id=sequence+Number(grid);
    if(!cache.has(id)) cache.set(id,PocketAudio.render(score,sequence,grid));
    const audio=cache.get(id);
    return {rate:audio.rate, data:PocketAudio.mix(audio,$("solo").checked),
            step:audio.cycle/audio.rate/score.n};
  }

  // Start a little before the pulse so even an anticipated strum is audible.
  // In a short example loop the chosen take alone, including across the seam.
  let origin=0;
  async function play(which,keepTime=false){
    const sequence=which==="loop"?order:which;
    const k=which==="loop"?0:Number($("recent").value);
    const clicks=k>0 && $("clicks").checked;
    $("problem").textContent="";
    try{
      context ||= new (window.AudioContext || window.webkitAudioContext)();
      const resume=context.resume();
      const audio=recording(sequence,clicks,k);
      const data=context.createBuffer(1,audio.data.length,audio.rate);
      data.copyToChannel(audio.data,0);
      const anchor=origin;
      stop();
      current=which;
      controls();
      const request=epoch;
      await resume;
      if(request!==epoch) return;
      const step=audio.step, pre=.035;
      const t=context.currentTime+.01;
      let offset=keepTime ? (t-anchor)%data.duration : -pre;
      let duration;
      if(k){
        if(!clicks) offset=(forecast.next[names.indexOf(which)]-k)*step-pre;
        duration=(k+1)*step;
      }
      offset=(offset+2*data.duration)%data.duration;
      source=context.createBufferSource();
      source.buffer=data;
      source.loop=true;
      gain=context.createGain();
      gain.gain.setValueAtTime(0,t);
      gain.gain.linearRampToValueAtTime(1,t+.01);
      source.connect(gain).connect(context.destination);
      source.start(t,offset);
      origin=t-offset;
      if(duration){
        gain.gain.setValueAtTime(1,t+duration-.025);
        gain.gain.linearRampToValueAtTime(0,t+duration);
        source.onended=()=>{source=null; stop()};
        source.stop(t+duration);
      }
      const rows=$("score").querySelectorAll(".part");
      const traces=$("traces").children;
      const example=k?$("hear-"+which).parentNode:null;
      let previous;
      function follow(){
        frame=requestAnimationFrame(follow);
        if(example){
          const j=Math.min(k,Math.floor((context.currentTime-t-pre)/step));
          const active=j===k?example.querySelector("output"):example.querySelector(".demo").children[j];
          if(active && !active.classList.contains("playing")){
            example.querySelector(".playing")?.classList.remove("playing");
            active.classList.add("playing");
          }
          if(clicks) return;
        }
        const elapsed=(context.currentTime-origin+data.duration)%data.duration;
        const pulse=Math.min(sequence.length*score.n-1,Math.floor(elapsed/step));
        const take=names.indexOf(sequence[Math.floor(pulse/score.n)]);
        if($("strings").open){
          for(const trace of traces) trace.classList.toggle("audible",trace===traces[take]);
          const x=((elapsed/step+.5)%score.n)*800/score.n;
          traces[take].querySelector(".needle").setAttribute("d","M"+x+" 0V74");
        }
        if(pulse!==previous){
          const row=rows[take];
          for(const line of rows){
            line.classList.toggle("current",line===row);
            line.querySelector(".now")?.classList.remove("now");
          }
          row.children[1+pulse%score.n].classList.add("now");
          previous=pulse;
        }
      }
      follow();
    }catch(err){
      stop();
      $("problem").textContent="Couldn’t start sound. The pulse experiments still work. "+err.message;
    }
  }

  function select(id){
    stop();
    cache.clear();
    key=id;
    scene=cases[key];
    score=POCKET_SCORES[key];
    parts=M.parts(key,score);
    forecast=M.forecast(parts.base);
    for(const k in cases) pressed($(k),k===key);
    document.querySelector("main").style.setProperty("--n",score.n);
    $("regular").textContent=scene.views[0];
    $("alternate").textContent=scene.views[1];
    other=false;
    $("extra").checked=false;
    $("mistakes").hidden=key!=="bossa";
    if(key==="bossa") errors();
    $("single").checked=false;
    $("width").max=score.n;
    $("recent").max=score.n;
    $("recent").value=forecast.joint-1;
    drawScore();
    look(true);
  }

  for(const id of Object.keys(cases)){
    $(id).onclick=()=>{
      if(id===key) return;
      select(id);
      history.replaceState(null,"","#"+id);
    };
  }
  function fromLink(){
    const hash=location.hash.slice(1);
    select(Object.hasOwn(cases,hash)?hash:"bluegrass");
  }
  window.addEventListener("hashchange",fromLink);
  window.addEventListener("pagehide",stop);
  document.addEventListener("keydown",e=>{if(e.key==="Escape") stop()});
  $("toggle").onclick=()=>current?stop():play("loop");
  $("silence").onclick=stop;
  for(const name of names){
    $("hear-"+name).onclick=()=>current===name?stop():play(name);
  }
  for(const button of document.querySelectorAll("#choose button")){
    button.onclick=()=>{
      order=button.dataset.order;
      for(const b of $("choose").children) pressed(b,button===b);
      if(current==="loop") play("loop");
    };
  }
  for(const id of ["solo","grid"]){
    $(id).onchange=()=>{
      if(id==="grid") traceNotes();
      if(current) play(current,current==="loop");
    };
  }
  $("regular").onclick=()=>{other=false; look(true)};
  $("alternate").onclick=()=>{other=true; look(true)};
  $("width").oninput=drawTally;
  $("single").onchange=()=>look();
  $("extra").onchange=()=>{
    if($("clicks").checked && current && current!=="loop") stop();
    drawHistory();
  };
  $("clicks").onchange=()=>{if(current && current!=="loop") stop()};
  for(const name of names) $("error-"+name).oninput=errors;
  $("hard").onclick=()=>{
    $("error-a").value=6;
    $("error-b").value=10;
    errors();
  };
  $("first").onclick=()=>{$("width").value=profile.first; drawTally()};
  for(const [id,step] of [["prev",-1],["next",1]]){
    $(id).onclick=()=>{position=(position+step+score.n)%score.n; drawTally()};
  }
  $("recent").oninput=()=>{
    if(current && current!=="loop") stop();
    drawHistory();
  };
  fromLink();
})();
