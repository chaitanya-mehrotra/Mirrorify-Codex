# GTKWave

The repository contains real Icarus Verilog traces. To refresh them, run the three [Icarus simulations](VERILOG_GUIDE.md). Windows launchers copy them automatically. On Unix copy `encryption_test.vcd`, `decryption_test.vcd`, and `round_trip.vcd` from the simulation directory to `waveforms/encryption.vcd`, `waveforms/decryption.vcd`, and `waveforms/round_trip.vcd`, respectively.

From `waveforms/` run `gtkwave encryption.vcd encryption.gtkw`, `gtkwave decryption.vcd decryption.gtkw`, or `gtkwave round_trip.vcd round_trip.gtkw`. The Windows scripts `open_encryption_waveform.bat`, `open_decryption_waveform.bat` and `open_round_trip_waveform.bat` load the same views.

- The standalone traces show the original inputs, key, count, registered intermediate state, Done and final output. The first result appears at **250 ns**, the second at **770 ns**, and the third at **1290 ns**.
- The round-trip trace adds the independent reset signals and the selected round key for each core. Move the marker to just before a rising edge to see the key for that edge.
- The round-trip test deliberately aborts both cores once in the first case. Find the second release of each reset and follow 11 rising edges to completion. Decryption releases after the encryption output becomes available.
- Wide buses use hexadecimal radix. After Done rises, the count remains decimal 11, or `b` in hexadecimal, and the final output remains stable until reset.
