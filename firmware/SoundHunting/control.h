#pragma once
#include <cmath>
#include <cstdint>
enum State { IDLE, LISTEN, TURN_LEFT, TURN_RIGHT, ADVANCE, BLOCKED, SENSOR_FAULT, TIMEOUT };
struct Decision { State state; int left, right; };
struct Readings { float left, front, right, distance; bool valid, armed; };
struct Profile { float gate, contrast, frontRatio; int drive, turn; };
constexpr Profile BASELINE{18, 0.09f, 0.78f, 110, 105};
constexpr Profile TUNED{24, 0.14f, 0.85f, 100, 95};
inline Decision decide(Readings r, Profile p) {
  if (!r.armed) return {IDLE,0,0};
  if (!r.valid || !std::isfinite(r.distance) || r.distance<=0 || !std::isfinite(r.left) || !std::isfinite(r.front) || !std::isfinite(r.right) || r.left<0 || r.front<0 || r.right<0) return {SENSOR_FAULT,0,0};
  if (r.distance<=25) return {BLOCKED,0,0};
  float strongest = fmaxf(r.front,fmaxf(r.left,r.right));
  if (strongest<p.gate) return {LISTEN,0,0};
  float contrast=(r.left-r.right)/fmaxf(r.left+r.right,1.0f);
  if (contrast>p.contrast) return {TURN_LEFT,-p.turn,p.turn};
  if (contrast < -p.contrast) return {TURN_RIGHT,p.turn,-p.turn};
  if (r.front >= p.frontRatio*fmaxf(r.left,r.right)) return {ADVANCE,p.drive,p.drive};
  return {LISTEN,0,0}; // ambiguous direction: wait for a new sound
}
inline const char* stateName(State s) {
  const char* names[]={"IDLE","LISTEN","TURN_LEFT","TURN_RIGHT","ADVANCE","BLOCKED","SENSOR_FAULT","TIMEOUT"}; return names[s];
}
