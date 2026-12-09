# Faculty demonstration

1. Introduce CRYPTOCORE as an AES-128 digital-logic project. Name the two independent circuit models and point out which tools run them.
2. Open `logisim/CRYPTOCORE.circ` using Logisim Evolution 3.7.2. In `CRYPTOCORE_Main`, enter the three four-word values from the [Logisim guide](LOGISIM_GUIDE.md).
3. Keep AutoClock low. Set ManualClock low, pulse Reset high and release it. Apply one rising edge. Explain that it stores the initial round-key XOR and advances the counter from 0 to 1.
4. Apply ten more rising edges. Both LEDs light when the counters reach `B`. Read out `69c4e0d86a7b0430d8cdb78070b4c55a` and `00112233445566778899aabbccddeeff`. Apply one extra edge and show the outputs hold.
5. Open `KeyExpansion`, `SBox`, and `StateRegister` in the circuit tree. Explain why the ROM is combinational and the state register needs a clock.
6. Open the original two Verilog modules. Point out the functions, continuous key expansion and sequential `always` blocks. Explain active-low reset and the separate output register.
7. Run `scripts\run_all_tests.bat` in Command Prompt. Show the baseline test results and the 26 OpenSSL-checked cases from both models.
8. Run `scripts\open_round_trip_waveform.bat`. Use the first test vector to show reset, 11 rising edges, the selected round keys, and the point at which decryption starts from the encryption result.
9. Compare all three ciphertexts and the two recovered plaintexts. Explain how XOR, ROM, splitters, multiplexers, registers, a counter and comparators implement the datapath and its timing.
10. Use the original Mirrorify visualizer if the examiner wants another view of the byte transformations.
