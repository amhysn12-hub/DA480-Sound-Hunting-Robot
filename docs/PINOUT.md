# Wiring and commissioning (assumed ESP32 WROOM-32 DevKit V1)
|ESP32 pin|Endpoint|Electrical detail|
|---|---|---|
|GPIO34|Left MAX4466 OUT|ADC1 input only, 3.3 V module|
|GPIO32|Front MAX4466 OUT|ADC1, 3.3 V module|
|GPIO35|Right MAX4466 OUT|ADC1 input only, 3.3 V module|
|GPIO23|HC-SR04 TRIG|3.3 V logic; validate trigger with exact module|
|GPIO22|HC-SR04 ECHO|5 V echo via divider: ECHO -> 1 kΩ -> GPIO22; GPIO22 -> 2 kΩ -> GND|
|GPIO25|L298N ENA|Remove jumper; 10 kΩ pull-down to GND|
|GPIO26 / 27|L298N IN1 / IN2|Left motor direction|
|GPIO33|L298N ENB|Remove jumper; 10 kΩ pull-down to GND|
|GPIO16 / 17|L298N IN3 / IN4|Right motor direction; WROOM only, confirm board|
|GPIO13|Pushbutton|Other terminal GND; internal pull-up|
|3V3 and GND|All 3 microphone modules|Use fixed-gain analog OUT; NOT digital-only modules|
|5V regulated and GND|HC-SR04; L298N logic|Check exact regulator jumper, don't connect two regulators|
|USB|ESP32 power|Separate from motor supply, common GND|
|Motor battery through fuse/switch|L298N VS, GND|Select from motor rated voltage and stall current; verify driver thermal/current limits|
|OUT1/2; OUT3/4|Left; right motors|Confirm forward with wheels lifted; power off before swapping leads|

Fit baffles oriented at -60°, 0°, +60° relative to forward; equal gain and spacing; isolate motors mechanically and electrically. RMS in ADC counts is not dB SPL or precise bearing. Use physical power switch as emergency stop. No motion near stairs/people, small clear area and low speed. Do not connect 5 V logic directly to ESP32. Verify actual module schematic and voltage levels before power. Motor power remains off while wiring/calibrating. Inspect shorts and battery rating/fuse; never charge unattended.
