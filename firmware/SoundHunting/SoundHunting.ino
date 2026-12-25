#include <Arduino.h>
#include "control.h"
// ESP32 DOIT DevKit V1, Arduino-ESP32 3.x. MAX4466 analog microphone modules at 3.3V.
constexpr int MIC[3]={34,32,35}; // left, front, right; ADC1 only
constexpr int ENL=25, IN1=26, IN2=27, ENR=33, IN3=16, IN4=17;
constexpr int TRIG=23, ECHO=22, BUTTON=13;
constexpr int N=256, SAMPLE_US=250, BURST_MS=150;
constexpr float GAIN[3]={1,1,1}; // replace after equal-distance calibration; RMS in ADC counts, not dB SPL
constexpr bool TUNE=false; // after physical baseline, select true only after documented comparison
bool armed=false, lastButton=false, pwmReady=false; uint32_t missionStart=0, lastPress=0;
void motor(int en,int a,int b,int v) {
  ledcWrite(en,0); digitalWrite(a,v>0); digitalWrite(b,v<0); ledcWrite(en,abs(v));
}
void stopMotors(){if(pwmReady){motor(ENL,IN1,IN2,0);motor(ENR,IN3,IN4,0);}}
void button() {
  bool pressed=digitalRead(BUTTON)==LOW;
  if(pressed&&!lastButton && millis()-lastPress>250){
    if(armed) {armed=false;stopMotors();}
    else {armed=true;missionStart=millis();}
    lastPress=millis();
  }
  lastButton=pressed;
}
float rangeCm(){
  digitalWrite(TRIG,LOW);delayMicroseconds(2);digitalWrite(TRIG,HIGH);delayMicroseconds(10);digitalWrite(TRIG,LOW);
  unsigned long echo=pulseIn(ECHO,HIGH,25000);
  float cm=echo*0.0343f/2;
  return echo && cm>=2 && cm<=400 ? cm : -1;
}
bool scan(float out[3]){
  uint32_t sum[3]={}, sq[3]={}; int clips[3]={}; int missed=0; uint32_t next=micros();
  for(int n=0;n<N;n++){
    while((int32_t)(micros()-next)<0) {} 
    for(int i=0;i<3;i++){int v=analogRead(MIC[i]);sum[i]+=v;sq[i]+=(uint32_t)v*v;clips[i]+=(v<=8||v>=4087);}
    next+=SAMPLE_US;
    if((int32_t)(micros()-next)>0){missed++; next=micros();}
  }
  bool valid=missed< N/10;
  for(int i=0;i<3;i++){
    float mean=(float)sum[i]/N;out[i]=sqrtf(fmaxf(0,(float)sq[i]/N-mean*mean))*GAIN[i];
    valid &= clips[i]<N/20 && mean>100 && mean<3995;
  }
  return valid;
}
void setup(){
  Serial.begin(115200);
  for(int p:{ENL,ENR,IN1,IN2,IN3,IN4,TRIG}){pinMode(p,OUTPUT);digitalWrite(p,LOW);}
  pinMode(ECHO,INPUT);pinMode(BUTTON,INPUT_PULLUP);
  analogReadResolution(12); for(int p:MIC) analogSetPinAttenuation(p,ADC_11db);
  bool l=ledcAttach(ENL,1000,8), r=ledcAttach(ENR,1000,8);pwmReady=l&&r;
  if(!pwmReady){Serial.println("# PWM initialization FAILED; outputs disabled");return;}
  stopMotors();lastButton=digitalRead(BUTTON)==LOW;
  Serial.println("ms,profile,left_rms,front_rms,right_rms,distance_cm,valid,armed,state,left_pwm,right_pwm");
}
void loop(){
  if(!pwmReady){delay(100);return;}
  stopMotors();delay(35);button();
  float sound[3];bool ok=scan(sound);button();
  float cm=rangeCm();button();
  bool expired=armed && millis()-missionStart>=60000;
  if(expired)armed=false;
  Decision d=expired?Decision{TIMEOUT,0,0}:decide({sound[0],sound[1],sound[2],cm,ok&&cm>0,armed},TUNE?TUNED:BASELINE);
  if(d.state==BLOCKED || d.state==SENSOR_FAULT)armed=false; // latched until deliberate re-arm
  Serial.printf("%lu,%s,%.2f,%.2f,%.2f,%.2f,%d,%d,%s,%d,%d\n",(unsigned long)millis(),TUNE?"tuned":"baseline",sound[0],sound[1],sound[2],cm,ok&&cm>0,armed,stateName(d.state),d.left,d.right);
  if(d.left||d.right){
    motor(ENL,IN1,IN2,d.left);motor(ENR,IN3,IN4,d.right);
    uint32_t start=millis();
    while(armed&&millis()-start<BURST_MS){button();delay(5);}
  }
  stopMotors();
}
