# CRYPTOCORE project plan

RV College of Engineering · CS B1 · ADLD Experiential Learning

1. Keep the existing AES RTL, original testbenches and frontend. Establish a baseline by running the checked-in tests.
2. Add an independent OpenSSL reference, a reset and round-trip testbench, and reproducible GTKWave traces.
3. Validate Logisim primitives in the simulator, then assemble the forward and inverse datapaths, dynamic schedule and clocked controllers.
4. Compare the two hardware models against the reference on known answers, boundary cases and 20 seeded random cases.
5. Document the lab procedure and provide launch scripts. Record executed checks and platform limitations in TEST_RESULTS.md.

Acceptance requires valid simulation outputs, exact round timing and reset behavior, and a clean checkout of all pre-existing working source files.

## Status

The checked-in baseline passed. The new Verilog round-trip suite and Logisim 3.7.2 simulations agreed with the independent OpenSSL outputs. GTKWave loaded the three regenerated traces. Windows launcher execution remains a lab-machine check. See [Test results](TEST_RESULTS.md) for counts and coverage.
