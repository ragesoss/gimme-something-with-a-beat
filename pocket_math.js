// SPDX-License-Identifier: GPL-3.0-only
// Exact score pulses. The sound generator knows nothing about the tallies.
const PocketMath = (() => {
  "use strict";

  function parts(key, score) {
    const {n,a,b,band,arrivals}=score;
    const pulses=events=>new Set(events.map(e=>e.at));
    const word=test=>Array.from({length:n},(_,i)=>test(i)?"x":".").join("");
    const base=[a,b].map(rows=>word(i=>rows.some(e=>e.at===i)));
    const voice={bluegrass:"bass", bossa:"rim", seven:"kick"}[key];
    const reference=arrivals?new Set(arrivals):pulses(band.filter(e=>e.voice===voice));
    const backing=pulses(band);
    const guide=word(i=>reference.has(i));
    const alternate=base.map((s,j)=>word(i=>{
      switch(key){
        case "bluegrass": return [a,b][j].some(e=>e.at===i && e.role!=="up");
        case "dobro": return reference.has(i);
        case "bossa": return s[i]==="x" || backing.has(i);
        case "seven": return s[i]==="x" && reference.has(i);
      }
    }));
    return {base, guide, alternate};
  }

  // Read each shape in every orientation. Include the gap in its reach.
  function scan(word,mask) {
    const hits=Array.from(word,(_,i)=>{
      let k=0;
      for(let j=0;j<mask.length;j++){
        if(mask[j]==="x" && word[(i+j)%word.length]==="x") k++;
      }
      return k;
    });
    return {hits, total:hits.reduce((sum,x)=>sum+x%2,0)};
  }

  function* shapes(w,one) {
    yield "x".repeat(w);
    if(!one) for(let i=1;i<w-1;i++) for(let j=i+1;j<w;j++){
      yield "x".repeat(i)+"?".repeat(j-i)+"x".repeat(w-j);
    }
  }

  // At each exact width prefer a largest contrast, retaining the study's
  // worked example when several shapes have that contrast.
  function profile(words,one=false,example="") {
    const tests=[];
    for(let w=1;w<=words[0].length;w++){
      let best=null;
      for(const mask of shapes(w,one)){
        const [a,b]=words.map(s=>scan(s,mask));
        const gap=Math.abs(a.total-b.total);
        if(!best || gap>best.gap || (gap===best.gap && mask===example)){
          best={mask,a,b,gap};
        }
      }
      tests.push(best);
    }
    const first=tests.find(t=>t.gap);
    return {tests, first:first ? first.mask.length : null};
  }

  function trail(s,next,k) {
    return (s+s).slice(s.length+next-k,s.length+next);
  }

  function matches(words,history,guide="",clue="") {
    const out=[];
    words.forEach((s,take)=>{
      for(let i=0;i<s.length;i++){
        if(trail(s,i,history.length)===history && (!guide || trail(guide,i,history.length)===clue))
          out.push({take,i,hit:s[i]});
      }
    });
    return out;
  }

  // A second observed voice can disambiguate *past* pulses. The one next
  // symbol we ask for is still just the foreground attack.
  function memory(words,guide="") {
    for(let k=0;k<=words[0].length;k++){
      const prediction=new Map();
      let conflict=false;
      for(const s of words) for(let i=0;i<s.length;i++){
        const h=trail(s,i,k)+(guide?trail(guide,i,k):"");
        if(prediction.has(h) && prediction.get(h)!==s[i]) conflict=true;
        prediction.set(h,s[i]);
      }
      if(!conflict) return k;
    }
  }

  // Keep a concrete place where one less pulse still permits opposite answers.
  function forecast(words) {
    const joint=memory(words), known=Math.max(...words.map(s=>memory([s])));
    for(const [take,s] of words.entries()) for(let i=s.length-1;i>=0;i--){
      const history=trail(s,i,joint-1);
      const clash=matches(words,history).find(m=>m.take!==take && m.hit!==s[i]);
      if(clash){
        const next=[];
        next[take]=i;
        next[clash.take]=clash.i;
        return {joint,known,next};
      }
    }
    throw Error("Expected a shared ambiguous history in this exercise");
  }

  function variants(word) {
    return [word,...Array.from(word,(v,i)=>word.slice(0,i)+(v==="x"?".":"x")+word.slice(i+1))];
  }

  function report(word,masks) {
    return masks.map(mask=>scan(word,mask).total).join(" · ");
  }

  return {parts,scan,shapes,profile,trail,matches,memory,forecast,variants,report};
})();
if (typeof module!=="undefined") module.exports=PocketMath;
