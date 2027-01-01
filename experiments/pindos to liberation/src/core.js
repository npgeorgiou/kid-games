// 1: the state and what each move does. 2: who carries out a mission. 3: the computer player, which looks one card ahead.
const KINDS=5, SPOTS=3, PILE_MAX=[3,3,3], LAST_DRAWS=1, HOLD=3, ROUNDS=2, TO_WIN=3;
const [FIGHTER,SUPPLY,BOMB,INFO,STEALTH]=[0,1,2,3,4];
const NEEDS=[[FIGHTER,SUPPLY],[FIGHTER,INFO],[INFO,STEALTH],[SUPPLY,BOMB],[STEALTH,BOMB]];
function newDeck(rnd){const d=[];for(let k=0;k<KINDS;k++)for(let i=0;i<15;i++)d.push(k);for(let i=d.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[d[i],d[j]]=[d[j],d[i]];}return d;}
function newGame(starter,rnd){return{deck:newDeck(rnd),piles:[[],[],[]],taken:[null,null],hands:[[0,0,0,0,0],[0,0,0,0,0]],won:[],mission:0,round:0,turn:starter,firstTaker:null,lastDraws:0,starter};}
const wins=(s,p)=>s.won.filter(w=>w===p).length;
const openSpots=s=>[0,1,2].filter(i=>!s.taken.includes(i));
const canPlace=s=>openSpots(s).filter(i=>s.piles[i].length<PILE_MAX[i]);
const alone=s=>s.taken[1-s.turn]!==null;
const canDraw=s=>canPlace(s).length>0&&!(alone(s)&&s.lastDraws>=LAST_DRAWS);
const canTake=s=>openSpots(s).filter(i=>s.piles[i].length);
const add=(hand,pile)=>{const h=hand.slice();for(const k of pile)h[k]++;return h;};
const without=(hand,k)=>{const h=hand.slice();h[k]=0;return h;};
const kindsOf=hand=>hand.map((n,k)=>k).filter(k=>hand[k]);
const power=(hand,m)=>hand[NEEDS[m][0]]+hand[NEEDS[m][1]];
function carriesOut(hands,m,winsBy,firstTaker){const d=power(hands[0],m)-power(hands[1],m);if(d)return d>0?0:1;if(winsBy[0]!==winsBy[1])return winsBy[0]<winsBy[1]?0:1;return firstTaker;}
function spend(hand,m){return without(without(hand,NEEDS[m][0]),NEEDS[m][1]);}
function draw(s,rnd){if(!s.deck.length)s.deck=newDeck(rnd);return s.deck.pop();}
function place(s,card,spot){s.piles[spot].push(card);if(alone(s))s.lastDraws++;else s.turn=1-s.turn;}
function take(s,spot){const p=s.turn;s.hands[p]=add(s.hands[p],s.piles[spot]);s.piles[spot]=[];s.taken[p]=spot;if(s.firstTaker===null)s.firstTaker=p;}
// After any giving up of kinds: pass the turn, or close the round. Returns 'turn', 'round' or 'mission'.
function afterTake(s){if(s.taken[1-s.turn]===null){s.turn=1-s.turn;return'turn';}s.lastFirst=s.firstTaker;s.piles=[[],[],[]];s.taken=[null,null];s.firstTaker=null;s.lastDraws=0;s.round++;s.turn=(s.starter+s.mission+s.round+(s.round===ROUNDS?1:0))%2;return s.round===ROUNDS?'mission':'round';}
function doMission(s){const w=carriesOut(s.hands,s.mission,[wins(s,0),wins(s,1)],s.lastFirst);s.hands[w]=spend(s.hands[w],s.mission);s.won.push(w);s.mission++;s.round=0;return w;}
const winner=s=>wins(s,0)>=TO_WIN?0:wins(s,1)>=TO_WIN?1:null;
// The computer's estimate of player p's chance to win the whole game with these hands.
function chance(a,b,m,wa,wb,left,firstA){if(wa>=TO_WIN)return 1;if(wb>=TO_WIN)return 0;const d=power(a,m)-power(b,m)+(wa<wb?.4:wa>wb?-.4:firstA?.4:-.4);
 const p=left?1/(1+Math.exp(-d*1.1/Math.sqrt(left))):d>0?1:0;let r=0;if(p>.02)r+=p*chance(spend(a,m),b,m+1,wa+1,wb,left+ROUNDS,firstA);if(p<.98)r+=(1-p)*chance(a,spend(b,m),m+1,wa,wb+1,left+ROUNDS,firstA);return r;}
function rate(s,p,hands,extraLeft,firstA){return chance(hands[p],hands[1-p],s.mission,wins(s,p),wins(s,1-p),ROUNDS-s.round-1+extraLeft,firstA);}
function trims(hand){const k=kindsOf(hand);if(k.length<=HOLD)return[hand];return k.flatMap(x=>trims(without(hand,x)));}
function bestTake(s,p,hands,piles,spots,left,firstA){let best=null;for(const i of spots){if(!piles[i].length)continue;for(const h of trims(add(hands[p],piles[i]))){const hh=[];hh[p]=h;hh[1-p]=hands[1-p];const v=rate(s,p,hh,left,firstA);if(!best||v>best.v)best={v,spot:i,hand:h};}}return best;}
function afterRival(s,p,piles,spots){const q=1-p;if(s.taken[q]!==null){const b=bestTake(s,p,s.hands,piles,spots,0,false);return b?b.v:0;}
 const r=bestTake(s,q,s.hands,piles,spots,.5,true);if(!r)return 0;const hh=[];hh[q]=r.hand;hh[p]=s.hands[p];const rest=spots.filter(i=>i!==r.spot);const mine=bestTake(s,p,hh,piles,rest,0,false);return mine?mine.v:rate(s,p,hh,.3,false);}
function bestPlace(s,card){const p=s.turn;let best=null;for(const i of canPlace(s)){const piles=s.piles.map((x,j)=>j===i?[...x,card]:x),v=afterRival(s,p,piles,openSpots(s));if(!best||v>best.v)best={v,spot:i};}return best;}
function decide(s){const p=s.turn,last=alone(s),t=bestTake(s,p,s.hands,s.piles,openSpots(s),last?0:.5,!last);if(!canDraw(s))return{take:t};let v=0;for(let k=0;k<KINDS;k++)v+=bestPlace(s,k).v/KINDS;return t&&t.v>=v?{take:t}:{draw:true};}
