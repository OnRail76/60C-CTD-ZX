#include "antisystem.h"
static uint8_t dist(uint8_t a,uint8_t b){return a>b?a-b:b-a;}
static uint8_t move(uint8_t a,int8_t delta,uint8_t lo,uint8_t hi){int16_t b=(int16_t)a+delta;return b<lo?lo:b>hi?hi:(uint8_t)b;}
void as_init(AS_State *s,uint8_t x,uint8_t y,uint8_t hp){uint8_t i;uint8_t *p=(uint8_t*)s;for(i=0;i<sizeof(*s);++i)p[i]=0;s->x=x;s->y=y;s->hp=hp;}
void as_spawn(AS_State *s,uint8_t i,uint8_t x,uint8_t y,uint8_t hp,uint8_t boss){AS_Enemy *e;if(i>=AS_MAX_ENEMIES)return;e=&s->enemies[i];e->x=x;e->y=y;e->hp=hp;e->boss=boss;e->contact_cd=0;}
static void strike(AS_State *s,AS_Enemy *e,uint8_t damage){if(!e->hp)return;if(!e->boss||e->hp<=damage){e->hp=0;s->events|=AS_EVENT_KILL;}else{e->hp-=damage;s->events|=AS_EVENT_BOSS_HIT;}}
void as_tick(AS_State *s,uint8_t input){uint8_t i,moving=0,old_x=s->x,old_y=s->y;int8_t dx=0,dy=0;AS_Enemy *e;s->events=0;
 if(s->hit_cd)--s->hit_cd;
 for(i=0;i<AS_MAX_ENEMIES;++i)if(s->enemies[i].contact_cd)--s->enemies[i].contact_cd;
 if(!s->hp){s->prev_input=input;s->moving=0;return;}
 if((input&AS_SPECIAL)&&!(s->prev_input&AS_SPECIAL)&&!s->timer&&s->hp>1){s->timer=AS_DURATION;s->hp=1;s->fire_cd=0;s->beam=0;s->events|=AS_EVENT_START;}
 s->prev_input=input;
 if((input&AS_LEFT)&&!(input&AS_RIGHT)){dx=-2;s->face=1;}if((input&AS_RIGHT)&&!(input&AS_LEFT)){dx=2;s->face=0;}
 if((input&AS_UP)&&!(input&AS_DOWN))dy=-1;if((input&AS_DOWN)&&!(input&AS_UP))dy=1;
 s->x=move(s->x,dx,32,223);s->y=move(s->y,dy,100,182);moving=(s->x!=old_x||s->y!=old_y);
 if(moving){if(!s->moving){s->anim=0;s->walk_clock=0;}else if(++s->walk_clock>=6){s->walk_clock=0;s->anim=(s->anim+1)&3;}}else{s->anim=0;s->walk_clock=0;}s->moving=moving;
 if(s->beam)--s->beam;if(s->fire_cd)--s->fire_cd;
 if(!s->timer)return;
 for(i=0;i<AS_MAX_ENEMIES;++i){e=&s->enemies[i];if(e->hp&&dist(e->x,s->x)<=AS_CONTACT_X&&dist(e->y,s->y)<=AS_CONTACT_Y){if(!e->boss||!e->contact_cd){strike(s,e,AS_BOSS_CONTACT_DAMAGE);e->contact_cd=AS_FIRE_DELAY;}}}
 if((input&AS_FIRE)&&!s->fire_cd){s->fire_cd=AS_FIRE_DELAY;s->beam=AS_BEAM_TICKS;s->beam_face=s->face;s->beam_x=s->face?s->x-24:s->x+24;s->beam_y=s->y;s->events|=AS_EVENT_FIRE;
  for(i=0;i<AS_MAX_ENEMIES;++i){e=&s->enemies[i];if(e->hp&&dist(e->y,s->beam_y)<=AS_LASER_DEPTH&&(s->face?e->x<=s->beam_x:e->x>=s->beam_x))strike(s,e,AS_BOSS_DAMAGE);}
 }
 if(!--s->timer){s->beam=0;s->fire_cd=0;s->events|=AS_EVENT_END;}
}
void as_damage(AS_State *s,uint8_t damage){if(s->timer||!s->hp||s->hit_cd||!damage)return;s->hp=s->hp>damage?s->hp-damage:0;s->hit_cd=25;s->events|=AS_EVENT_PLAYER_HIT;if(!s->hp)s->events|=AS_EVENT_PLAYER_DEAD;}
void as_heal(AS_State *s,uint8_t amount,uint8_t max_hp){uint16_t sum;if(!s->hp||s->timer)return;sum=(uint16_t)s->hp+amount;s->hp=sum>max_hp?max_hp:(uint8_t)sum;}
uint8_t as_frame(const AS_State *s){if(s->moving)return 1+s->anim;if(s->beam)return 5;return 0;}
