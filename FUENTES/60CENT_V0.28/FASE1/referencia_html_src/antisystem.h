#ifndef ANTISYSTEM_H
#define ANTISYSTEM_H
#include <stdint.h>
/* All coordinates are screen-local feet anchors, 0..255. Call at 50 Hz.
   No heap, platform I/O, floating point or renderer dependencies. */
#define AS_DURATION 250u
#define AS_MAX_ENEMIES 8u
#define AS_LEFT 1u
#define AS_RIGHT 2u
#define AS_UP 4u
#define AS_DOWN 8u
#define AS_FIRE 16u
#define AS_SPECIAL 32u
#define AS_NONE 255u
#define AS_CONTACT_X 25u
#define AS_CONTACT_Y 11u
#define AS_LASER_DEPTH 8u
#define AS_FIRE_DELAY 10u
#define AS_BEAM_TICKS 4u
#define AS_BOSS_DAMAGE 12u
#define AS_BOSS_CONTACT_DAMAGE 8u
#define AS_EVENT_START 1u
#define AS_EVENT_END 2u
#define AS_EVENT_FIRE 4u
#define AS_EVENT_KILL 8u
#define AS_EVENT_BOSS_HIT 16u
#define AS_EVENT_PLAYER_HIT 32u
#define AS_EVENT_PLAYER_DEAD 64u

typedef struct { uint8_t x,y,hp,boss,contact_cd; } AS_Enemy;
typedef struct {
 uint8_t x,y,hp,face,timer,fire_cd,beam,beam_face,beam_x,beam_y;
 uint8_t anim,walk_clock,prev_input,events,hit_cd,moving;
 AS_Enemy enemies[AS_MAX_ENEMIES];
} AS_State;
void as_init(AS_State *s,uint8_t x,uint8_t y,uint8_t hp);
void as_spawn(AS_State *s,uint8_t i,uint8_t x,uint8_t y,uint8_t hp,uint8_t boss);
void as_tick(AS_State *s,uint8_t input);
void as_damage(AS_State *s,uint8_t damage);
void as_heal(AS_State *s,uint8_t amount,uint8_t max_hp);
uint8_t as_frame(const AS_State *s); /* 0 idle, 1..4 walk, 5 fire; multiply by 2 + face (0 right / 1 left). */
#endif
