// Heads-up against a strategy file, without anything that draws: the page, why.js and check.js all play with this.
// The tree, the chances and the hands come from the engine (engine/crates/play/src/bin/heads_up_page.rs has the format).
const STACK=10000,LEVELS=90,NODES=[100,300,300,300],HANDS=100; // decision points a file, by street, and dealt hands a file

function loadTree(rows){
  const count=[0,0,0,0];
  return rows.map(([player,street,text])=>{
    const moves=text.split(' ').map(t=>{const[,kind,to,next]=t.match(/^([fxcr])(\d*)(?:>(\d+)|!)$/);return{kind,to:+to||0,next:next===undefined?null:+next}});
    return{player,street,moves,nth:count[street]++}})}

// "cards;groups;groups;winner;name;name": the button's hand first.
function readDeal(text){
  const[cards,g0,g1,winner,n0,n1]=text.split(';'),two=cards.match(/../g);
  return{hole:[two.slice(0,2),two.slice(2,4)],board:two.slice(4),groups:[g0,g1].map(g=>g.split(',').map(Number)),winner:+winner,names:[n0,n1]}}

// A decision point's row has the chances of all card groups one after the other. This is one group's, out of LEVELS.
const levels=(row,node,group)=>node.moves.map((_,i)=>{const c=row.charCodeAt(group*node.moves.length+i);return c-35-(c>92?1:0)});
const fileOf=node=>[`s${node.street}-${Math.floor(node.nth/NODES[node.street])}.json`,node.nth%NODES[node.street]];
const bb=x=>String(+(x/100).toFixed(2)); // chips as big blinds
function drawMove(chances,roll){ // roll: a whole number from 0 to LEVELS-1
  let i=0;while(roll>=chances[i])roll-=chances[i++];return i}

// Player 0 is the button and pays the small blind.
const newHand=()=>({at:0,street:0,paid:[50,100],bet:[50,100],log:[],over:null});
// The hand after this move: over is null, or {how:'fold'|'show', loser?}.
function play(tree,hand,i){
  const node=tree[hand.at],move=node.moves[i],p=node.player,h={...hand,paid:[...hand.paid],bet:[...hand.bet]};
  const added=move.kind==='c'?h.bet[1-p]-h.bet[p]:move.kind==='r'?move.to-h.bet[p]:0;
  h.paid[p]+=added;h.bet[p]+=added;h.log=[...hand.log,{p,i,at:hand.at,street:node.street}];
  if(move.next!==null){h.at=move.next;const street=tree[h.at].street;if(street!==h.street){h.street=street;h.bet=[0,0]}}
  else{h.at=null;h.over=move.kind==='f'?{how:'fold',loser:p}:{how:'show'}}
  return h}
// What the button won or lost, in chips. What nobody called goes back, so it is never more than the smaller of the two.
function result(hand,deal){
  const least=Math.min(...hand.paid),winner=hand.over.how==='fold'?1-hand.over.loser:deal.winner;
  return winner===2?0:winner===0?least:-least}

if(typeof module!=='undefined')module.exports={STACK,LEVELS,HANDS,bb,loadTree,readDeal,levels,fileOf,drawMove,newHand,play,result};
