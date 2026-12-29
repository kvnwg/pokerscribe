// Plays the page's own code (page/game.js) with the page's own files, without a browser.
//   node tools/heads_up/check.js FOLDER call          the bot against somebody who always checks or calls, both seats of every hand: bb/100
//   node tools/heads_up/check.js FOLDER random N      N hands of a player who moves at random, one JSON line each, for check.py
//   node tools/heads_up/check.js FOLDER why N         the figures behind the reasons (page/why.js) at N decisions of random hands, one JSON line each, for check.py;
//                                                    before that, who wins and with what in all dealt hands, by why.js's own count
const fs=require('fs'),path=require('path'),g=require('./page/game.js'),w=require('./page/why.js');
const [dir,who,many='0']=process.argv.slice(2),read=f=>JSON.parse(fs.readFileSync(path.join(dir,f)));
const tree=g.loadTree(read('tree.json')),deals=read('deals.json').map(g.readDeal),files={};
// A small generator with a fixed start, so that a run can be repeated.
let state=1;const roll=n=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return Math.floor(state/2**32*n)};
const row=node=>{const[f,i]=g.fileOf(node);return(files[f]??=read(f))[i]};
if(who==='why'){
  const names=['high card','pair','two pair','three of a kind','straight','flush','full house','four of a kind','straight flush'];
  deals.forEach((d,k)=>{const s=d.hole.map(two=>w.strength([...two,...d.board].map(w.number)));
    if((s[0]===s[1]?2:s[0]>s[1]?0:1)!==d.winner||s.some((x,p)=>names[w.kind(x)]!==d.names[p]))throw Error(`hand ${k}: who wins`)});
  const others=k=>k<0?read('g.json')[0]:(files['g'+Math.floor(k/g.HANDS)]??=read(`g-${Math.floor(k/g.HANDS)}.json`))[k%g.HANDS];
  for(let k=0,made=0;made<+many;k++){const no=roll(deals.length),deal=deals[no],you=k%2;let h=g.newHand();
    while(!h.over){const node=tree[h.at];
      if(node.player===you&&(k%4===0||node.street===3&&k%4>1)){const t=process.hrtime.bigint(),rows=n=>row(tree[n]);
        const f=w.facts(tree,h,you,deal.hole[you],deal.board.slice(0,[0,3,4,5][node.street]),[others(-1),...others(no)],rows);
        const chances=g.levels(row(node),node,deal.groups[you][node.street]);
        console.log(JSON.stringify({deal:no,you,street:node.street,at:h.at,log:h.log.map(l=>[l.p,l.at,l.i]),...f,chances,ms:Number(process.hrtime.bigint()-t)/1e6,words:w.words(f,node.moves,chances)}));made++;break}
      h=g.play(tree,h,node.player===you?Math.min(roll(node.moves.length+1),node.moves.length-1)&&roll(4)?node.moves.findIndex(m=>'xc'.includes(m.kind)):roll(node.moves.length):g.drawMove(g.levels(row(node),node,deal.groups[1-you][node.street]),roll(g.LEVELS)))}}
}
const other={call:node=>node.moves.findIndex(m=>'xc'.includes(m.kind)),random:node=>roll(node.moves.length)}[who];
function hand(deal,bot){
  let h=g.newHand();
  while(!h.over){const node=tree[h.at];
    h=g.play(tree,h,node.player===bot?g.drawMove(g.levels(row(node),node,deal.groups[bot][node.street]),roll(g.LEVELS)):other(node))}
  return h}
if(who==='call'){
  const x=deals.map(d=>[0,1].reduce((sum,bot)=>sum+g.result(hand(d,bot),d)*(bot?-1:1),0)/200);
  const mean=x.reduce((a,b)=>a+b)/x.length,sd=Math.sqrt(x.reduce((a,b)=>a+(b-mean)**2,0)/(x.length-1)/x.length);
  console.log(`${2*x.length} hands: ${(100*mean).toFixed(1)} +- ${(100*sd).toFixed(1)} bb/100`);
}else if(who==='random')for(let k=0;k<+many;k++){const d=k%deals.length,h=hand(deals[d],k%2);
  console.log(JSON.stringify({deal:d,moves:h.log.map(l=>{const m=tree[l.at].moves[l.i];return[l.p,l.street,m.kind,m.to]}),net:g.result(h,deals[d])}))}
