#include "../firmware/SoundHunting/control.h"
#include <iostream>
int main(){float l,f,r,cm;int valid,armed,t;while(std::cin>>l>>f>>r>>cm>>valid>>armed>>t){auto d=decide({l,f,r,cm,bool(valid),bool(armed)},t?TUNED:BASELINE);std::cout<<stateName(d.state)<<" "<<d.left<<" "<<d.right<<"\n";}}
