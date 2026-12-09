# AES-128 lab demo

The browser visualizer shows what happens to the data. The Verilog testbenches and GTKWave show the circuit's output and timing. Both use the same default AES test example.

## Start the browser visualizer

Open PowerShell in the project folder. Run these commands and leave the terminal open.

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Run `npm.cmd ci` the first time or after the dependency lockfile changes. Open the local URL printed by Vite. Select **Use FIPS-197 sample** on the Encryption page. The **Ciphertext** result should be `69c4e0d86a7b0430d8cdb78070b4c55a`. Click **Next** to see how a full round changes the data.

Open **Decryption** and use the same sample. **Recovered Plaintext** should be `00112233445566778899aabbccddeeff`.

## Run the Verilog testbenches

Use a second terminal in the project folder. These commands require Icarus Verilog. GTKWave is used to open the saved waveforms.

```powershell
iverilog -g2012 -o aes_test hdl/aes128_nist.v test/aes_encryption_testbench.v
vvp aes_test

iverilog -g2012 -o aes_decrypt_test hdl/aes128_decrypt.v test/aes_decryption_testbench.v
vvp aes_decrypt_test
```

Each testbench checks three outputs and only prints its `PASS` line when every case completes and matches the expected result.

| Set | Plaintext | Key | Ciphertext |
|---|---|---|---|
| 1 · FIPS-197 sample | `00112233445566778899aabbccddeeff` | `000102030405060708090a0b0c0d0e0f` | `69c4e0d86a7b0430d8cdb78070b4c55a` |
| 2 · NIST SP 800-38A example | `6bc1bee22e409f96e93d7e117393172a` | `2b7e151628aed2a6abf7158809cf4f3c` | `3ad77bb40d7a3660a89ecaf32466ef97` |
| 3 · Hello World!!!!! | `48656c6c6f20576f726c642121212121` | `436f64696e672049732046756e212121` | `45e85f234911a3197c16c18a1bc334b9` |

## Show the timing in GTKWave

```powershell
gtkwave encryption_test.vcd
gtkwave decryption_test.vcd
```

1. In the encryption waveform, select the `encryption_test` scope. Add `clk`, `rst_n`, `w_Round_Count`, `w_State`, `w_Done`, and `w_Cipher_Text`.
2. Show Set 1 around **40–270 ns**. Point to the counter increasing on each rising clock edge. At **250 ns**, the counter reaches 11, `w_Done` goes high, and the ciphertext appears. Set 2 finishes at **770 ns**, and Set 3 finishes at **1290 ns**.
3. In the decryption waveform, select the `decryption_test` scope. Use `w_Plain_Text` as the output signal. Compare it with the original plaintext in the table.

## What to say in the lab

> Our circuit scrambles a message with a secret key. The decryption circuit uses the same key to get the message back. The Verilog simulator shows the circuit advancing one step per clock tick. The circuit remembers the result of each step and signals when the final result is ready.

The circuit takes **11 rising clock edges per block**, one for the initial key operation and ten for the AES rounds. The clocked register and round counter demonstrate sequential logic. The operations that calculate each round demonstrate combinational logic.

[Encryption RTL](hdl/aes128_nist.v) · [Decryption RTL](hdl/aes128_decrypt.v) · [Architecture](Technique.md)
