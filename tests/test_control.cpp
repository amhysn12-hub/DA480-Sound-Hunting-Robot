#include "../firmware/SoundHunting/control.h"
#include <cassert>
#include <iostream>
int main(){
  auto check=[](Readings r,State want){auto d=decide(r,BASELINE);assert(d.state==want);if(want==IDLE||want==LISTEN||want==BLOCKED||want==SENSOR_FAULT)assert(!d.left&&!d.right);if(want==TURN_LEFT)assert(d.left<0&&d.right>0);if(want==TURN_RIGHT)assert(d.right<0&&d.left>0);if(want==ADVANCE)assert(d.left>0&&d.right>0);};
  check({50,30,10,100,true,false},IDLE);
  check({50,30,10,100,true,true},TURN_LEFT);
  check({10,30,50,100,true,true},TURN_RIGHT);
  check({40,70,40,100,true,true},ADVANCE);
  check({2,2,2,100,true,true},LISTEN);
  check({50,2,50,100,true,true},LISTEN);
  check({50,70,50,25,true,true},BLOCKED);
  check({50,70,50,-1,false,true},SENSOR_FAULT);
  check({NAN,70,50,100,true,true},SENSOR_FAULT);
  check({50,70,50,NAN,true,true},SENSOR_FAULT);
  check({-1,70,50,100,true,true},SENSOR_FAULT);
  assert(decide({19,20,19,100,true,true},BASELINE).state==ADVANCE);
  assert(decide({19,20,19,100,true,true},TUNED).state==LISTEN);
  std::cout<<"13 controller assertions passed (host; not hardware)\n";
}
