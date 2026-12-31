// SPDX-License-Identifier: GPL-3.0-only
// Run via test_pocket.py, without devices or browser automation.
const assert=require("node:assert/strict");
const M=require("../pocket_math"), sound=require("../pocket_audio");
const scores=require("../pocket_scores");
const out={};
for(const [key,score] of Object.entries(scores)){
  const {base:words,guide,alternate}=M.parts(key,score);
  const {known,joint,next}=M.forecast(words);
  const history=words.map((word,j)=>M.trail(word,next[j],joint-1));
  assert.equal(history[0],history[1]);
  assert.notEqual(words[0][next[0]],words[1][next[1]]);
  const taps=words.map((w,i)=>sound.taps(30/score.bpm,history[i],w[next[i]]));
  const end=Math.round(taps[0].rate*30/score.bpm*(joint-1));
  assert.deepEqual(taps[0].data.slice(0,end),taps[1].data.slice(0,end));
  for(const [i,t] of taps.entries()){
    const last=t.data.slice(end);
    assert.equal(last.some(v=>Math.abs(v)>.1),words[i][next[i]]==="x");
    const ref=M.trail(guide,next[i],joint-1);
    const extra=sound.taps(30/score.bpm,history[i],words[i][next[i]],ref);
    assert.deepEqual(extra.data.slice(end),last);
    assert.ok(extra.data.every(v=>Math.abs(v)<.97));
  }
  const test=M.profile(words,false,key==="dobro"?"x???xxx":"x??xxxx");
  const example=test.tests[(test.first||4)-1].mask;
  assert.equal(M.profile(words,true).first,key==="bossa"?4:null);
  assert.equal(M.profile(alternate).first,key==="seven"?1:null);
  if(key==="seven") assert.deepEqual(alternate,["x..x...","x..xx.."]);
  else assert.equal(alternate[0],alternate[1]);
  const counts=[];
  for(let k=1;k<=score.n;k++){
    let gap=0;
    for(const shape of M.shapes(k)){
      const pair=words.map(w=>M.scan(w,shape).total);
      counts.push(pair);
      gap=Math.max(gap,Math.abs(pair[0]-pair[1]));
    }
    assert.equal(test.tests[k-1].gap,gap);
  }
  const memory=[joint,known,M.memory(words,guide),Math.max(...words.map(s=>M.memory([s],guide)))];
  out[key]={words,guide,counts,memory,example};

  for(const straight of [false,true]){
    const takes=["a","b","ab"].map(order=>{
      const track=sound.render(score,order,straight);
      assert.equal(track.rate,24000);
      assert.equal(track.cycle,Math.round(24000*30*score.n/score.bpm));
      for(const solo of [true,false]){
        const x=sound.mix(track,solo);
        assert.equal(x.length,track.cycle*order.length);
        assert.ok(x.every(v=>Math.abs(v)<.97));
        const power=x.reduce((sum,v)=>sum+v*v,0)/x.length;
        assert.ok(power>.03**2 && power<.2**2);
        if(solo) assert.deepEqual(x,track.lead);
      }
      return track;
    });
    const [a,b,both]=takes;
    assert.deepEqual(a.backing,b.backing);
    assert.ok(a.lead.some((v,i)=>Math.abs(v-b.lead[i])>.05));
    assert.ok(both.backing.every((v,i)=>Math.abs(v-a.backing[i%a.cycle])<1e-6));
  }
}
const bossa=out.bossa.words.map(M.variants);
const masks=["xxxx","x???x","x?xxxx"];
for(const a of bossa[0]) for(const b of bossa[1]){
  assert.notEqual(M.report(a,masks),M.report(b,masks));
}
process.stdout.write(JSON.stringify(out));
