// Plays the page's own code (page/game.js) with the page's own files, without a browser.
//   node tools/heads_up/check.js FOLDER call          the bot against somebody who always checks or calls, both seats of every hand: bb/100
//   node tools/heads_up/check.js FOLDER random N      N hands of a player who moves at random, one JSON line each, for check.py
const fs=require('fs'),path=require('path'),g=require('./page/game.js');
const [dir,who,many='0']=process.argv.slice(2),read=f=>JSON.parse(fs.readFileSync(path.join(dir,f)));
const tree=g.loadTree(read('tree.json')),deals=read('deals.json').map(g.readDeal),files={};
// A small generator with a fixed start, so that a run can be repeated.
let state=1;const roll=n=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return Math.floor(state/2**32*n)};
const row=(street,group)=>{const[f,i]=g.fileOf(street,group);return(files[f]??=read(f))[i]};
const other={call:node=>node.moves.findIndex(m=>'xc'.includes(m.kind)),random:node=>roll(node.moves.length)}[who];
function hand(deal,bot){
  let h=g.newHand();
  while(!h.over){const node=tree[h.at];
    h=g.play(tree,h,node.player===bot?g.drawMove(g.levels(row(node.street,deal.groups[bot][node.street]),node),roll(g.LEVELS)):other(node))}
  return h}
if(who==='call'){
  const x=deals.map(d=>[0,1].reduce((sum,bot)=>sum+g.result(hand(d,bot),d)*(bot?-1:1),0)/200);
  const mean=x.reduce((a,b)=>a+b)/x.length,sd=Math.sqrt(x.reduce((a,b)=>a+(b-mean)**2,0)/(x.length-1)/x.length);
  console.log(`${2*x.length} hands: ${(100*mean).toFixed(1)} +- ${(100*sd).toFixed(1)} bb/100`);
}else for(let k=0;k<+many;k++){const d=k%deals.length,h=hand(deals[d],k%2);
  console.log(JSON.stringify({deal:d,moves:h.log.map(l=>{const m=tree[l.at].moves[l.i];return[l.p,l.street,m.kind,m.to]}),net:g.result(h,deals[d])}))}
