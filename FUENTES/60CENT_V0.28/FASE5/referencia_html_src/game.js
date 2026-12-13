/* 60 CENT phase 1 reference simulation. Fixed 25 Hz, integral coordinates.
   No DOM dependencies; portable rules for future Z80 integration. */
(function(root){
'use strict';
const W=256, H=192, FPS=25, MAXHP=32, SPECIAL=125;
const KEYS={L:1,R:2,U:4,D:8,F:16,M:32,J:64};
const NAMES={sin:'SISTER SIN',blasphemy:'SISTER BLASPHEMY',pater:'PÁTER MUERTE',papa:'ANTI PAPA'};
const TYPES={sin:{hp:6,speed:2,range:21,wind:7,damage:2,recover:13,score:100},blasphemy:{hp:8,speed:1,range:34,wind:10,damage:3,recover:16,score:180},pater:{hp:12,speed:1,range:25,wind:13,damage:5,recover:20,score:260},papa:{hp:56,speed:1,range:38,wind:14,damage:6,recover:18,score:2000}};
const WAVES=[['sin','sin','blasphemy'],['sin','pater','sin','blasphemy'],['blasphemy','pater','sin','pater'],['papa']];
const AREAS=['EL BARRIO','BAR LOS CUÑAOS','DOBLE DRAGÓN','ANTI PAPA'];
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)); const sgn=x=>x<0?-1:x>0?1:0; const bit=(i,k)=>(i&k)!==0;
function makeEnemy(type,x,y,id){return {type,x,y,id,hp:TYPES[type].hp,max:TYPES[type].hp,face:x>128?-1:1,anim:0,moving:false,state:'walk',clock:0,hit:0,dead:0,cool:0,contact:0,attackDone:false}}
class Game{
 constructor(){this.reset()}
 reset(){this.tickCount=0;this.stage=0;this.camera=0;this.scroll=0;this.score=0;this.lives=3;this.status='play';this.prev=0;this.events=[];this.items=[];this.enemies=[];this.clear=false;this.p={x:48,y:160,face:1,hp:MAXHP,mecha:0,inv:0,move:false,walk:0,attack:0,combo:0,hit:0,jump:0,beam:0,beamX:0,beamY:0,beamFace:1,fireCD:0};this.spawn()}
 spawn(){this.clear=false;this.items=[];this.enemies=WAVES[this.stage].map((t,i)=>makeEnemy(t,t==='papa'?208:[222,22,209,36][i],[143,168,177,150][i],i));this.p.x=48;this.p.y=160;this.p.inv=Math.max(this.p.inv,25);this.p.attack=0;this.p.jump=0;this.p.beam=0;this.events.push('stage')}
 damage(e,d,knock=0){if(e.hp<=0)return; e.hp=Math.max(0,e.hp-d); e.hit=7;e.state='recover';e.clock=8;e.x=clamp(e.x+knock,20,236);if(!e.hp){e.dead=20;this.score+=TYPES[e.type].score;this.events.push('kill');if(e.type!=='papa'&&(e.id===2||this.stage===1&&e.id===1))this.items.push({x:e.x,y:e.y,hp:8,life:500});}else this.events.push('hit')}
 hurt(d){const p=this.p;if(p.mecha||p.inv||p.jump>0||this.status!=='play')return;p.hp=Math.max(0,p.hp-d);p.hit=10;p.inv=22;p.attack=0;this.events.push('hurt');if(!p.hp){this.lives--;if(this.lives<=0){this.status='over';return}p.hp=MAXHP;p.inv=65;p.x=48;p.y=170;p.hit=0;p.jump=0;this.events.push('life')}}
 step(input=0){this.events=[];if(this.status!=='play')return;this.tickCount++;const p=this.p, rising=input&~this.prev;this.prev=input;
  if(this.scroll){if(p.mecha&&!--p.mecha){p.hp=1;p.beam=0;p.inv=12;this.events.push('end')}this.camera=Math.min(this.stage*256,this.camera+8);if(this.camera>=this.stage*256){this.scroll=0;this.spawn()}return}
  for(const k of ['inv','hit','fireCD','beam'])if(p[k]>0)p[k]--;
  if(p.mecha>0){p.mecha--;if(!p.mecha){p.hp=1;p.beam=0;p.inv=12;p.attack=0;this.events.push('end')}}
  if(bit(rising,KEYS.M)&&!p.mecha&&p.hp>1){p.mecha=SPECIAL;p.jump=0;p.attack=0;p.hit=0;p.fireCD=0;this.events.push('special')}
  let dx=Number(bit(input,KEYS.R))-Number(bit(input,KEYS.L)),dy=Number(bit(input,KEYS.D))-Number(bit(input,KEYS.U));if(dx)p.face=dx;
  if(!p.mecha&&bit(rising,KEYS.J)&&!p.jump&&!p.hit&&!p.attack){p.jump=16;this.events.push('jump')}
  if(p.jump)p.jump--;
  p.move=!!((dx||dy)&&(!p.hit||p.mecha)&&(!p.attack||p.mecha||p.jump));
  if(p.move){p.x=clamp(p.x+dx*(p.mecha?3:2),p.mecha?30:20,this.clear?244:(p.mecha?226:236));p.y=clamp(p.y+dy,132,180);p.walk=(p.walk+1)%16}else p.walk=0;
  if(p.mecha){if(bit(input,KEYS.F)&&!p.fireCD){p.fireCD=5;p.beam=3;p.beamFace=p.face;p.beamX=p.x+p.face*22;p.beamY=p.y-33;this.events.push('laser');for(const e of this.enemies){if(e.hp&&Math.abs(e.y-p.y)<=8&&(e.x-p.beamX)*p.face>=-8)this.damage(e,e.type==='papa'?12:255,p.face*5)}}
   for(const e of this.enemies){if(e.hp&&Math.abs(e.y-p.y)<=11&&Math.abs(e.x-p.x)<=27&&!e.contact){e.contact=10;this.damage(e,e.type==='papa'?8:255,p.face*6)}}
  } else {
   if(p.attack>0){p.attack--;if(p.attack===6){this.events.push('punch');for(const e of this.enemies){if(e.hp&&Math.abs(e.y-p.y)<=10&&Math.abs(e.x-p.x)<= (p.combo===2?34:27)&&(e.x-p.x)*p.face>=-5)this.damage(e,p.combo===2?4:3,p.face*(p.combo===2?12:5))}}}
   if(!p.attack&&!p.hit&&bit(input,KEYS.F)){p.combo=(p.combo+1)%3;p.attack=11;}
  }
  let attackers=this.enemies.filter(e=>e.hp&&e.state==='wind').length;
  for(const e of this.enemies){if(e.contact)e.contact--;if(e.dead){e.dead--;continue}if(!e.hp)continue;const t=TYPES[e.type];if(e.hit)e.hit--;if(e.cool)e.cool--;e.moving=false;
   if(e.state==='recover'){if(--e.clock<=0){e.state='walk';e.cool=t.recover}continue}
   if(e.state==='wind'){if(--e.clock<=0){if(Math.abs(e.x-p.x)<=t.range+4&&Math.abs(e.y-p.y)<=12&&(p.x-e.x)*e.face>=-5)this.hurt(t.damage);e.state='strike';e.clock=5;this.events.push('enemystrike')}continue}
   if(e.state==='strike'){if(--e.clock<=0){e.state='recover';e.clock=t.recover}continue}
   let xdiff=p.x-e.x,ydiff=p.y-e.y;e.face=xdiff<0?-1:1;
   if(Math.abs(xdiff)<=t.range&&Math.abs(ydiff)<=8&&!e.cool&&attackers<2){e.state='wind';e.clock=t.wind;attackers++;continue}
   // alternate depth approach lanes; spread bodies, no queues of identical enemies.
   let desiredY=clamp(p.y+((e.id%2?1:-1)*((e.cool?9:0))),132,180),my=sgn(desiredY-e.y),mx=Math.abs(xdiff)>t.range-7?sgn(xdiff):0;
   if(p.mecha&&e.type!=='papa'){mx=sgn(e.x-p.x);my=sgn(e.y-p.y)}
   let nx=clamp(e.x+mx*t.speed,20,236),ny=clamp(e.y+my,132,180);
   for(const o of this.enemies){if(o===e||!o.hp)continue;if(Math.abs(o.x-nx)<12&&Math.abs(o.y-ny)<7){ny=clamp(ny+(e.id%2?1:-1),132,180);if(Math.abs(o.y-ny)<6)nx=e.x;}}
   e.moving=nx!==e.x||ny!==e.y;e.x=nx;e.y=ny;if(e.moving)e.anim=(e.anim+1)%20;else e.anim=0;
  }
  for(const item of this.items){if(item.life>0)item.life--;if(item.life&&Math.abs(item.x-p.x)<=12&&Math.abs(item.y-p.y)<=9&&!p.mecha){p.hp=Math.min(MAXHP,p.hp+item.hp);item.life=0;this.events.push('heal')}}this.items=this.items.filter(i=>i.life);
  if(this.enemies.every(e=>!e.hp&&!e.dead)){if(this.stage===3){if(p.mecha){p.mecha=0;p.hp=1;p.beam=0}this.status='win';this.events.push('win');return}if(!this.clear){this.clear=true;this.events.push('clear')}}
  if(this.clear&&p.x>=242&&dx>0){this.stage++;this.scroll=1;p.attack=0;p.beam=0;this.events.push('advance')}
 }
 frameP(){let p=this.p;if(p.mecha)return p.move?'walk_'+(1+(p.walk>>2)):p.beam?'fire':'idle';if(p.hit)return 'hit_1';if(p.jump)return p.attack?'jump_kick':'jump';if(p.attack)return p.combo===2?(p.attack>7?'kick_ready':'kick_1'):(p.attack>7?'guard_1':p.combo?'punch_2':'punch_1');return p.move?'walk_'+(1+(p.walk>>2)):'idle_1'}
 frameE(e){if(!e.hp)return 'down';if(e.hit)return 'hit';if(e.state==='wind')return e.type==='sin'?'rosary_windup':'attack_1';if(e.state==='strike')return e.type==='sin'?'rosary_swing':'attack_4';if(e.state==='recover')return e.type==='sin'?'recover':'attack_2';return e.moving?'walk_'+(1+Math.floor(e.anim/5)):'idle'}
 jumpZ(){let j=this.p.jump;return j?Math.floor(j*(16-j)/4):0}
}
const api={Game,KEYS,TYPES,NAMES,AREAS,WAVES,FPS,MAXHP,SPECIAL};if(typeof module!=='undefined')module.exports=api;else root.CENT=api;
})(typeof globalThis!=='undefined'?globalThis:this);
