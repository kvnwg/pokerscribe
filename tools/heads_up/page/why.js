// Why the bot would make a move: the figures that speak for it, worked out from its book, and the words for them. No drawing here.
// It never looks at the other player's cards or at cards that are still to come: it goes through every hand the other one could hold.
const RANKS='23456789TJQKA',SUITS='cdhs',number=c=>4*RANKS.indexOf(c[0])+SUITS.indexOf(c[1]);
const LAB=typeof require==='function'?require('./game.js'):{STACK,LEVELS,levels,bb};

// Hands as numbers: the higher one wins, the same number shares. The highest cards of a set of ranks, for sets of up to 13 bits.
const highest=[0,1,2,3,4,5].map(n=>Uint16Array.from({length:8192},(_,m)=>{let left=n,out=0;for(let r=12;r>=0&&left;r--)if(m>>r&1){out|=1<<r;left--}return out}));
const runs=Uint8Array.from({length:8192},(_,m)=>{const x=m<<1|m>>12;for(let r=9;r>=0;r--)if((x>>r&31)===31)return r+1;return 0}); // 1 for five high, 10 for ace high
const many=Uint8Array.from({length:8192},(_,m)=>{let n=0;for(;m;m&=m-1)n++;return n});
const empty=()=>[0,0,0,0,0,0,0,0]; // ranks there once, twice, three and four times, then the ranks of each suit
function put(t,c){const b=1<<(c>>2);t[3]|=t[2]&b;t[2]|=t[1]&b;t[1]|=t[0]&b;t[0]|=b;t[4+(c&3)]|=b;return t}
const with2=empty();
function together(t,a,b){for(let i=0;i<8;i++)with2[i]=t[i];put(with2,a);put(with2,b);return value(with2)}
function value(t){
  const[one,two,three,four]=t,make=(kind,first,rest)=>kind*2**26+first*2**13+rest;
  let suit=0;for(let s=4;s<8;s++)if(many[t[s]]>4)suit=t[s];
  if(suit&&runs[suit])return make(8,0,runs[suit]);
  if(four)return make(7,four,highest[1][one&~four]);
  if(three){const top=highest[1][three],pair=highest[1][two&~top];if(pair)return make(6,top,pair)}
  if(suit)return make(5,0,highest[5][suit]);
  if(runs[one])return make(4,0,runs[one]);
  if(three)return make(3,three,highest[2][one&~three]);
  if(two){const top=highest[2][two];return many[top]>1?make(2,top,highest[1][one&~top]):make(1,top,highest[3][one&~top])}
  return make(0,0,highest[5][one])}
const strength=cards=>value(cards.reduce(put,empty())),kind=v=>Math.floor(v/2**26),first=v=>Math.floor(v/2**13)%2**13;

// Everybody's card groups on a board, as heads_up_page.rs writes them: [card, card, group] of every two cards that aren't on the board.
function groupsOf(text,board){
  const out=[],gone=new Set(board);let at=0;const next=()=>{const c=text.charCodeAt(at++);return c>160?c-70:c-35-(c>92?1:0)};
  for(let high=12;high>=0;high--)for(let low=high;low>=0;low--){
    const two=[];for(let a=0;a<4;a++)for(let b=0;b<4;b++)if((high!==low||a<b)&&!gone.has(high*4+a)&&!gone.has(low*4+b))two.push([high*4+a,low*4+b]);
    if(!two.length)continue;
    if(text[at]==='!'){at++;for(const t of two)out.push([...t,next()])}else{const g=next();for(const t of two)out.push([...t,g])}}
  return out}

// The cards that can still come: all of them after the turn, otherwise this many draws, the same ones for the same spot.
const DRAWS=400;
function futures(unseen,missing,seed){
  if(!missing)return[[]];if(missing===1)return unseen.map(c=>[c]);
  let s=seed>>>0;const roll=n=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return Math.floor(s/2**32*n)};
  return Array.from({length:DRAWS},()=>{const d=[...unseen];for(let i=0;i<missing;i++){const j=i+roll(d.length-i);[d[i],d[j]]=[d[j],d[i]]}return d.slice(0,missing)})}

// The figures at your decision. texts: everybody's groups before the board, on the flop, turn and river; row(at): a decision point's row of the book.
function facts(tree,hand,you,hole,board,texts,row){
  const{STACK,LEVELS,levels}=LAB,mine=hole.map(number),open=board.map(number),street=hand.street,seen=new Set([...mine,...open]);
  // How likely the book is to have come here with each hand of the other one, and with yours.
  const hands=new Map();let own=1;
  groupsOf(texts[street],open).forEach(([a,b])=>{if(!mine.includes(a)&&!mine.includes(b))hands.set(a*52+b,{a,b,w:1,win:0,n:0,group:0})});
  const me=Math.max(...mine)*52+Math.min(...mine),same=(a,b)=>Math.max(a,b)*52+Math.min(a,b)===me;
  for(let s=0;s<=street;s++){const logs=hand.log.filter(l=>l.street===s).map(l=>[l,row(l.at)]);
    for(const[a,b,group]of groupsOf(texts[s],open.slice(0,[0,3,4,5][s]))){const h=hands.get(a*52+b),is=same(a,b);if(!h&&!is)continue;
      for(const[l,r]of logs){const c=levels(r,tree[l.at],group)[l.i]/LEVELS;if(is&&l.p===you)own*=c;else if(h&&l.p!==you)h.w*=c}
      if(h)h.group=group}}
  const list=[...hands.values()],all=list.reduce((x,h)=>x+h.w,0),reach=all/list.length;if(!all)return null;
  const live=list.filter(h=>h.w>0),unseen=[];for(let c=0;c<52;c++)if(!seen.has(c))unseen.push(c);
  for(const more of futures(unseen,5-open.length,me*7+open.reduce((x,c)=>x*53+c,1))){
    const t=[...open,...more].reduce(put,empty()),v=together(t,...mine);
    for(const h of live)if(!more.includes(h.a)&&!more.includes(h.b)){const x=together(t,h.a,h.b);h.n++;h.win+=v>x?1:v===x?.5:0}}
  const share=(weight)=>{let a=0,b=0;for(const h of live)if(h.n){const w=weight(h);a+=w*h.win/h.n;b+=w}return b?a/b:0};
  const pot=hand.paid[0]+hand.paid[1],cost=hand.bet[1-you]-hand.bet[you],node=tree[hand.at];
  const raises=node.moves.flatMap((m,i)=>{if(m.kind!=='r')return[];
    const then=tree[m.next],r=row(m.next),no=then.moves.findIndex(x=>x.kind==='f'),folds=h=>levels(r,then,h.group)[no]/LEVELS,risk=m.to-hand.bet[you];
    return[{i,to:m.to,risk,all:risk===STACK-hand.paid[you],fold:live.reduce((x,h)=>x+h.w*folds(h),0)/all,called:share(h=>h.w*(1-folds(h))),need:risk/(risk+pot)}]});
  return{hand:called(mine,open),street,win:share(h=>h.w),reach,own,pot,cost,need:cost/(pot+cost),raises,free:!cost,
    last:street===3||cost>0&&hand.paid[1-you]===STACK, // no betting after a call
    checked:street===3&&!cost&&hand.log.some(l=>l.street===3)}} // a check ends the hand

// What you hold, in words.
const ONE=['two','three','four','five','six','seven','eight','nine','ten','jack','queen','king','ace'],MANY=ONE.map(x=>x==='six'?'sixes':x+'s');
function called(mine,open){
  const[hi,lo]=mine.map(c=>c>>2).sort((a,b)=>b-a);
  if(!open.length)return hi===lo?`a pair of ${MANY[hi]}`:`${ONE[hi]}-${ONE[lo]}${(mine[0]&3)===(mine[1]&3)?' of one suit':''}`;
  const v=strength([...mine,...open]),k=kind(v),b=strength(open),of=m=>{const out=[];for(let r=12;r>=0;r--)if(m>>r&1)out.push(r);return out},t=of(first(v));
  let text=[()=>`only ${ONE[hi]} high`,()=>`a pair of ${MANY[t[0]]}`,()=>`two pair, ${MANY[t[0]]} and ${MANY[t[1]]}`,()=>`three ${MANY[t[0]]}`,()=>'a straight',()=>'a flush',
    ()=>`a full house, ${MANY[t[0]]} and ${MANY[of(v%2**13)[0]]}`,()=>`four ${MANY[t[0]]}`,()=>'a straight flush'][k]();
  if(k&&k===kind(b)&&(v===b||first(v)&&first(v)===first(b)&&(k!==6||v===b)))text=`nothing of your own, only ${text.replace(/^a /,'the ')} on the table`;
  if(open.length===5)return text;
  const draws=[],all=[...mine,...open],ranks=cards=>cards.reduce((m,c)=>m|1<<(c>>2),0);
  if(k<5&&[0,1,2,3].some(s=>all.filter(c=>(c&3)===s).length===4&&mine.some(c=>(c&3)===s)))draws.push('a flush draw');
  if(k<4){let n=0;for(let r=0;r<13;r++)if(runs[ranks(all)|1<<r]>runs[ranks(open)|1<<r])n++;if(n)draws.push(n>1?'an open straight draw':'a straight draw that needs one exact rank')}
  return[text,...draws].join(' and ')}

// The words: the reason in one sentence, then the figures it rests on. chances: the book's for your hand, out of LEVELS.
function words(f,moves,chances){
  const{LEVELS,bb}=LAB,pct=x=>Math.round(100*x)+'%',top=chances.indexOf(Math.max(...chances)),kind=moves[top].kind,figures=[];let main;
  const up=f.cost||f.street===0,does=r=>r.all?'go all in':`${up?'raise to':'bet'} ${bb(r.to)}`,likely=f.raises.reduce((a,b)=>!a||chances[b.i]>chances[a.i]?b:a,null);
  const weak='By the figures below, another move looks better. This may be a weak spot in its book.';
  const price=()=>figures.push(`A call costs ${bb(f.cost)} for a pot of ${bb(f.pot)}, so it pays if you win more than ${pct(f.need)} of the time.`);
  const raised=r=>figures.push(`If you ${does(r)}, my bot folds about ${pct(r.fold)} of the time. Against the hands that stay you win ${pct(r.called)}.`);
  figures.push(`You have ${f.hand}.`,`Against all the hands my bot can have here, yours wins about ${pct(f.win)} of the time if nobody folds.`);
  if(kind==='f'){price();
    main=f.win<f.need?'You win too seldom for the price of a call.':f.last?weak:'A call looks fair right now, but more bets are likely to follow, and they would cost this hand more than they bring.'}
  if(kind==='c'){price();if(likely&&likely.called<.45)raised(likely);
    main=f.win>=f.need?'You win often enough for the price of a call.':f.last?weak:'You fall a little short of the price right now, but a good card can make up for it later.'}
  if(kind==='x'){if(likely)raised(likely);
    main=!likely?'There is nothing left to bet.':likely.called>=.5?'You could bet too. But it also checks good hands, so that a check doesn\'t give away a weak one.':
      f.win>=.4?'You win often enough without a bet, and a bet would mostly lose the hands you beat.':
      likely.fold<likely.need+.03?'A bet would mostly be paid by better hands, and checking is free.':'A bluff could work here, but if it bluffed with every weak hand, it would be easy to catch.'}
  if(kind==='r'){const r=f.raises.find(r=>r.i===top),noun=up?'raise':'bet',it=f.pot*r.fold+(1-r.fold)*(r.called*(f.pot+2*r.risk-f.cost)-r.risk);raised(r);
    if(r.called<.45)figures.push(`It risks ${bb(r.risk)} to win ${bb(f.pot)}. That pays by itself if my bot folds more than ${pct(r.need)} of the time.`);
    main=r.called>=.55?`It ${noun}s for value: worse hands pay you.`:
      r.called>=.45?`The ${noun} wins some pots at once, and in the others you have about an even chance.`:
      r.fold>=r.need-.03?(r.called<.25?'This is a bluff':`The ${noun} is mostly there to make my bot fold`)+', and my bot folds about often enough for that to pay.':
      f.checked&&it<.95*f.win*f.pot||f.street===3&&r.called<.15?weak:
      f.street<3?`The ${noun} is partly a bluff: it wins some pots at once, and when my bot stays, your hand can still get better.`:`The ${noun} is partly a bluff: some better hands fold, and some worse ones pay.`}
  if(chances[top]<.8*LEVELS)figures.push('It doesn\'t always do the same here, so that nobody can read it.');
  if(Math.min(f.reach,f.own)<.001)figures.push('It hardly ever got here in practice, so its book is less sure in this spot.');
  return[main,...figures]}

if(typeof module!=='undefined')module.exports={number,strength,kind,groupsOf,facts,words};
