# Hardware note: a dead motor output traced to a leaking TVS diode

A field write-up of a real fault on a K++ FC, in case it helps someone with
the same symptom. This is about the controller's **output protection
circuit**, not the firmware.

## Symptom

In `Assistant_k++` → Power → **Motor Checkout**, pressing **M3** did nothing:
the motor would not spin and the ESC just kept beeping. Swapping the ESC
signal lead to another FC output proved the ESC was fine — no signal was
coming out of the FC's M3 pin itself.

## Measurement

Using a simple PWM probe on each output:

- M1, M2, M4 → steady PWM.
- M3 → sometimes "no signal", sometimes erratic, occasionally fine.

## Root cause

Opening the FC showed each output line has a **221 Ω series resistor** and a
**protection (TVS) diode to GND**. Eight SOD-123F diodes sit in a row (one per
output), marked **"05W"**.

In diode-test mode, a healthy diode here reads **0.62–0.64 V** one way and
**OL** (open) the other way. The M3 diode read **0.340 / 0.521 V** — i.e. it
was leaking in **both** directions, dragging the output signal down.

## Confirmation and fix

Removing the faulty diode restored a steady, correct PWM on M3.

Repair options:
- Move one "05W" diode from an unused channel (M5–M8) onto M3, in the same
  orientation as its neighbours.
- Substitute part: **SMF5.0A** (5 V stand-off, unidirectional, SOD-123FL).
  The exact part behind the "05W" marking is not yet confirmed.

## Caveat

The log records what value the FC *wanted* to send to each output, not what
actually left the pin. So a log alone can't tell you whether this diode
failed before or during an incident. If you suspect the ESC too, measure
signal-to-GND before reconnecting and re-run ESC calibration.
