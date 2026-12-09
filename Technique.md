# AES-128 Verilog implementation

The [encryption module](hdl/aes128_nist.v) and [decryption module](hdl/aes128_decrypt.v) each process one 128-bit block using a 128-bit key. Each module processes a round per rising clock edge after the initial AddRoundKey operation.

## Data and control

```text
Data input → Round logic → Final output register
                ↑ ↓
            State register

Key → Key expansion → Round logic
Clock and reset → Round counter → Round selection
```

| Signal | Width | What it does |
|---|---:|---|
| `clk` | 1 | Updates registers on each rising edge. |
| `rst_n` | 1 | Clears the state, counter, output, and `done` when driven low. |
| `key` | 128 | Supplies the key for the current block. |
| `plaintext` / `ciphertext` | 128 | Carries the block being processed. Their directions swap between encryption and decryption. |
| `round_count_out` | 4 | Exposes the round counter for inspection. |
| `state_out` | 128 | Exposes the intermediate value in the state register. |
| `done` | 1 | Goes high when the output register receives the final block. |

The modules use a 128-bit state register to retain intermediate data. The 4-bit counter selects the operation to perform. The design holds the final output and keeps `done` high until reset. Keep the key stable while a block is processing and reset before starting another block.

## Combinational operations

- **Key expansion** derives 11 round keys from the input key. It uses byte rotation, substitution, XOR, and round constants. The original key is round key 0.
- **SubBytes** replaces bytes through the S-box lookup table. Decryption uses the inverse S-box.
- **ShiftRows** rearranges the bytes within rows. Decryption shifts in the opposite direction.
- **MixColumns** combines the four bytes in each column using AES finite-field arithmetic. Decryption uses the inverse transformation.
- **AddRoundKey** uses bitwise XOR to combine the state with the selected round key.

## Clock sequence

| Counter before the rising edge | Encryption | Decryption |
|---|---|---|
| 0 | XOR input with round key 0. | XOR input with round key 10. |
| 1–9 | Apply SubBytes, ShiftRows, MixColumns, and AddRoundKey. | Apply InvShiftRows, InvSubBytes, AddRoundKey, and InvMixColumns. |
| 10 | Apply the final round with round key 10 and write ciphertext. | Apply the final inverse round with round key 0 and write plaintext. |
| 11 | Hold ciphertext and `done` until reset. | Hold plaintext and `done` until reset. |

The counter changes from 10 to 11 on the edge that writes the output and asserts `done`. The testbench clock period is 20 ns. It sets the timescale of the demonstration and does not measure FPGA timing.

## Verification

The [encryption testbench](test/aes_encryption_testbench.v) and [decryption testbench](test/aes_decryption_testbench.v) check two published AES examples and a text example. Each writes a waveform file. The browser visualizer performs the transformations in JavaScript so you can inspect the intermediate values.

See the [lab demo guide](EXAM_DEMO_GUIDE.md) for the commands, input values, and waveform signals.
