# Logisim Evolution 3.7.2

Open `logisim/CRYPTOCORE.circ` in Logisim Evolution 3.7.2 and choose `CRYPTOCORE_Main` in the circuit tree. Use the Auto zoom button to fit the canvas, then use the Poke Tool to edit hexadecimal pins. State and round-key probes are on the far right. The four words are ordered from most to least significant. Set `AutoClock=0` for manual timing and set `ManualClock=0` before releasing reset.

| Pins 0 to 3 | Word 0 | Word 1 | Word 2 | Word 3 |
| --- | --- | --- | --- | --- |
| Plaintext | 00112233 | 44556677 | 8899aabb | ccddeeff |
| Key | 00010203 | 04050607 | 08090a0b | 0c0d0e0f |
| CipherIn | 69c4e0d8 | 6a7b0430 | d8cdb780 | 70b4c55a |

1. Set Reset to 1, then return it to 0 with the clock low.
2. Toggle ManualClock high and back low. Both round counters advance on the rising edge. Repeat until each counter shows hexadecimal `B`, which is decimal 11.
3. Both Done LEDs light. Read Ciphertext from the encryption side and Recovered from the decryption side. The two cores run in parallel with separate data inputs and a shared key, reset and clock.
4. Give the circuit more edges to show that results hold. Assert Reset before entering the next vector.
5. To use the built-in Clock, stop simulation ticks while changing inputs, enable AutoClock, then enable ticks in the Simulate menu. Return to manual mode with reset asserted if changing modes mid-run.

Open the `AES_Encryption` and `AES_Decryption` subcircuits to locate the state and selected round-key outputs. The circuit view exposes the registered state, count and output. Tunnels carrying the same label in one circuit are electrically joined. Follow the named ports through `StateRegister`, `KeyExpansion`, and the forward or inverse transforms to inspect the connections.

## Run the simulator checks

Set LOGISIM_JAR to the path of the 3.7.2 all-in-one JAR. On Windows, run `scripts\run_logisim_tests.bat`. On Unix, from the project root:

```sh
scratch=$(mktemp -d)
python3 test/reference_vectors.py "$scratch/vectors.txt"
python3 logisim/reference_sboxes.py "$scratch/sboxes.txt"
java -Xmx512m -Djava.awt.headless=true -cp "$LOGISIM_JAR" logisim/VerifyCircuit.java \
  logisim/CRYPTOCORE.circ "$scratch/sboxes.txt" "$scratch/vectors.txt"
```

The Java file drives Logisim pins and reads Logisim's propagated outputs. The AES logic lives in the circuit. Recreate the same circuit file with `python3 logisim/generate_circuit.py`. The generator derives forward and inverse ROM bytes mathematically. The verifier separately compares them with the unchanged Verilog substitution tables.
