// SPDX-License-Identifier: GPL-3.0-only
// Original mono instrument models for the pocket experiment. No samples or devices.
// Render in a circle. Early strokes, string releases and room tails cross the seam.
const PocketAudio = (() => {
  "use strict";
  const rate = 24000, turn = 2*Math.PI;
  const hz = m => 440*Math.pow(2,(m-69)/12);
  const instruments = {
    // strength, attack seconds, amplitude decay rate, brightness, pick position
    guitar: [0.205,.0028,3.6,.68,.19], nylon: [0.237,.004,4.6,.41,.22],
    chop: [0.179,.0015,18,.92,.15], dobro: [0.155,.002,1.6,.95,.108],
    clean: [0.211,.004,3.5,.7,.185], bass: [0.23,.009,2.8,.43,.29],
    electric: [0.207,.005,3.8,.61,.255]
  };

  function random(seed) {
    return () => {
      seed = (Math.imul(seed,1664525)+1013904223) >>> 0;
      return seed / 2147483648 - 1;
    };
  }

  function string(row, add, noise) {
    const [amp, attack, decay, bright, position] = instruments[row.voice];
    const dobro = row.voice==="dobro", bass = row.voice==="bass" || row.voice==="electric";
    const cutoff = row.seconds, release = row.voice==="chop" ? .017 : bass ? .065 : .042;
    const path = [[0,row.midi], ...(row.path || [])];
    const top = hz(Math.max(...path.map(p=>p[1])));
    const harmonics = Math.min(20,Math.floor(9600/top));
    const count = Math.round((cutoff+release)*rate);
    // Continuous phase along the whole stroke, even through several slides.
    const phase = new Float64Array(count);
    let phi = 0, segment = 0, previous = 0;
    for(let i=0;i<count;i++){
      const t=i/rate;
      while(segment+1<path.length && path[segment+1][0]<=t) segment++;
      const [start,m]=path[segment], next=path[segment+1];
      const pitch=next ? m+(next[1]-m)*(t-start)/(next[0]-start) : m;
      const wobble=dobro ? .06*Math.sin(turn*5.3*t)*Math.min(1,t*3) : 0;
      phi+=turn*hz(pitch+wobble)/rate;
      phase[i]=phi;
    }
    const signal = new Float32Array(count);
    for(let h=1;h<=harmonics;h++){
      const f=h*hz(row.midi);
      const cone=dobro ? 1+.65*Math.exp(-(((f-1750)/550)**2)) : 1;
      const wt=cone*Math.sin(Math.PI*h*position)/Math.sin(Math.PI*position) /
               Math.pow(h,1.72-.54*bright);
      const partial=h*Math.sqrt(1+(dobro ? .000032 : .000012)*(h*h-1));
      let env=wt;
      const fall=Math.exp(-(decay+.17*(h-1)**1.6/bright)/rate);
      for(let i=0;i<count;i++){
        signal[i]+=Math.sin(partial*phase[i]+.18*h)*env;
        env*=fall;
      }
    }
    for(let i=0;i<count;i++){
      const t=i/rate, grain=noise(), spread=row.voice==="chop" ? 1.2 : bass ? .07 : .24;
      const touch=spread*(grain-.7*previous)*Math.exp(-t*(row.voice==="chop"?58:145));
      previous=grain;
      const gate=Math.min(1,t/attack)*Math.min(1,(count-1-i)/(release*rate));
      add(i,amp*row.gain*gate*(signal[i]+touch));
    }
  }

  function drum(row, add, noise) {
    const kind=row.voice;
    const count=Math.round(rate*(kind==="kick" ? .27 : row.seconds));
    let prev=0, smooth=0;
    for(let i=0;i<count;i++){
      const t=i/rate, grain=noise(), edge=grain-prev;
      prev=grain;
      smooth+=.46*(grain-smooth);
      const partial=f=>Math.sin(turn*f*t);
      let v;
      if(kind==="kick"){
        v=.36*Math.sin(turn*(52*t+2.45*(1-Math.exp(-46*t))))*Math.exp(-17*t)
           +.107*grain*Math.exp(-310*t);
      }else if(kind==="rim"){
        v=.47*(partial(492)+.55*partial(1560)+.32*partial(2271)+.45*grain)*Math.exp(-75*t);
      }else if(kind==="snare"){
        v=.18*((partial(181)+.47*partial(329))*Math.exp(-33*t)
           +1.7*(grain-.6*smooth)*Math.exp(-20*t));
      }else if(kind==="brush"){
        v=.145*(grain-.72*smooth)*Math.min(1,t*180)*Math.exp(-16*t);
      }else if(kind==="hat" || kind==="ohat"){
        v=.079*(edge+.2*partial(4569)*partial(1694))*Math.exp(-t*(kind==="hat"?42:15));
      }else throw Error("Unknown percussion voice "+kind);
      add(i,v*row.gain*Math.min(1,i/12,(count-1-i)/110));
    }
  }

  function stem(events, size, step, straight) {
    const dry=new Float32Array(size);
    for(const [row,offset] of events){
      const start=offset+Math.round(rate*(row.at*step+(straight?0:row.ms/1000)));
      const noise=random(9871+Math.round(row.at*97)+17*(row.midi||0)+row.voice.charCodeAt(0));
      const play=instruments[row.voice]?string:drum;
      play(row,(i,x)=>{ dry[(size+start+i)%size]+=x; },noise);
    }
    // Short early reflections and a diffuse, quiet tail, identical for both takes.
    const out=dry.slice(), rng=random(6299);
    for(let k=0;k<24;k++){
      const lag=Math.round(rate*(.011+k*.012+.004*rng()));
      const g=.085*Math.exp(-k*.115)*rng();
      for(let i=0;i<size;i++) out[(i+lag)%size]+=g*dry[i];
    }
    return out;
  }

  function render(score, order="ab", straight=false) {
    const step=30/score.bpm, cycle=Math.round(rate*score.n*step);
    const size=cycle*order.length;
    const events=(layer)=>Array.from(order,(id,i)=>score[layer||id].map(e=>[e,i*cycle])).flat();
    const lead=stem(events(null),size,step,straight), backing=stem(events("band"),size,step,straight);
    // One trim per ensemble across A, B, solo, the performed timings and the grid.
    const trim={guitar:.71,dobro:.62,nylon:1.1,clean:.87}[score.a[0].voice];
    for(let i=0;i<size;i++){lead[i]*=trim; backing[i]*=trim}
    return {rate,cycle,lead,backing};
  }

  function mix(audio, solo=false) {
    return audio.lead.map((x,i)=>x+(solo?0:audio.backing[i]));
  }

  // The optional comparison plays the exact observed bits. The high tap
  // stops before the target pulse, even when the kick would play there.
  function taps(step,history,outcome,guide="") {
    const data=new Float32Array(Math.round(rate*step*(history.length+1)));
    function tap(at,hz,level){
      const start=Math.round(at*step*rate);
      for(let i=0;i<rate*.08;i++){
        const t=i/rate, phase=turn*t*hz;
        const env=Math.min(1,i/15)*Math.exp(-t*68);
        data[start+i]+=level*env*(Math.sin(phase)+.35*Math.sin(1.64*phase));
      }
    }
    Array.from(history+outcome,(c,i)=>{if(c==="x") tap(i,490,.36)});
    Array.from(guide,(c,i)=>{if(c==="x") tap(i,1860,.21)});
    return {rate,data};
  }
  return {render, mix, taps};
})();
if (typeof module!=="undefined") module.exports=PocketAudio;
