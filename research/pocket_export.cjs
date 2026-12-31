// SPDX-License-Identifier: GPL-3.0-only
// Optional offline copy and a 24 kHz mono listening reel. Uses only Node.
const fs=require("node:fs"), path=require("node:path");
const sound=require("../pocket_audio"), scores=require("../pocket_scores");
const out=process.argv[2] || path.join(__dirname,"_site");
fs.mkdirSync(out,{recursive:true});

const read=file=>fs.readFileSync(path.join(__dirname,"..",file),"utf8");
const page=read("pocket.html")
  .replace(/<script src="([^"]+)"><\/script>/g,(_,file)=>"<script>\n"+read(file)+"\n</script>")
  .replace(/<noscript>.*<\/noscript>/,"<noscript>Enable JavaScript for the synthesizer and pulse experiments.</noscript>")
  .replace(/  <a href="studies\/00h-pocket.md">.*\n/,
    "  Gimme Something with a Beat · Study 0h · Original text and sound CC BY 4.0 · Code GPL v3<br>\n"+
    "  Event sources · Ugly Duckling String Band (72030c8) and Mode Collapse (b2855ab)\n");
fs.writeFileSync(path.join(out,"pocket.html"),page);

const rate=24000, clips=[];
let cursor=0;
for(const [id,s] of Object.entries(scores)){
  if(cursor){
    const gap=rate*.75;
    clips.push(Buffer.alloc(2*gap));
    cursor+=gap;
  }
  const audio=sound.render(s,"aabb");
  const mixed=sound.mix(audio);
  const clip=Buffer.alloc(mixed.length*2);
  const start=Math.round(rate*.035);
  console.log(id, "A at", (cursor/rate).toFixed(2), "B at", ((cursor+audio.cycle*2)/rate).toFixed(2));
  // Begin 35 ms before the grid, fade up over 10 ms, down over 25 ms.
  for(let i=0;i<mixed.length;i++){
    const y=mixed[(mixed.length+i-start)%mixed.length];
    const g=Math.min(1,i/(rate*.01),(mixed.length-1-i)/(rate*.025));
    clip.writeInt16LE(Math.round(y*g*32767),i*2);
  }
  clips.push(clip);
  cursor+=mixed.length;
}
const header=Buffer.alloc(44);
header.write("RIFF");
header.writeUInt32LE(36+2*cursor,4);
header.write("WAVEfmt ",8);
header.writeUInt32LE(16,16);
header.writeUInt16LE(1,20);
header.writeUInt16LE(1,22);
header.writeUInt32LE(rate,24);
header.writeUInt32LE(2*rate,28);
header.writeUInt16LE(2,32);
header.writeUInt16LE(16,34);
header.write("data",36);
header.writeUInt32LE(2*cursor,40);
fs.writeFileSync(path.join(out,"pocket.wav"),Buffer.concat([header,...clips]));
