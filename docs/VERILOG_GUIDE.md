# Verilog and Icarus Verilog

The original `aes128_encrypt` and `aes128_decrypt` modules are in `hdl/aes128_nist.v` and `hdl/aes128_decrypt.v`. Both ports use the standard AES byte order in a 128-bit vector.

| Signal | Purpose |
| --- | --- |
| `clk` | Active rising edge |
| `rst_n` | Asynchronous active-low reset |
| `key` | 128-bit input key, held stable until Done |
| `plaintext` / `ciphertext` | Input or output data, depending on the module |
| `state_out` | State register containing initial or middle-round state |
| `round_count_out` | Number of processing edges accepted, stopped at 11 |
| `done` | Result available and stable until reset |

Substitution uses byte lookup functions. Shifts permute byte positions. MixColumns functions combine bytes with finite-field multiplication and XOR. Continuous assignments expand the input key into all 44 words and select the needed round key. The rising-edge `always` block uses nonblocking assignments for state, count, completion and the result register. Prepare the data and key before releasing reset. Repeat the reset protocol for another block.

The original encryption and decryption tests each assert three vectors. The round-trip bench connects encryption ciphertext to decryption and holds the inverse module in reset until encryption is complete. It checks 26 independent reference pairs, control on each edge, reset during operation, selected known FIPS keys and stable outputs.

## Linux or macOS

From the project root, using a standard Icarus install:

```sh
repo=$PWD
scratch=$(mktemp -d)
cd "$scratch"
python3 "$repo/test/reference_vectors.py" vectors.txt
iverilog -g2012 -o encryption "$repo/hdl/aes128_nist.v" "$repo/test/aes_encryption_testbench.v"
vvp encryption
iverilog -g2012 -o decryption "$repo/hdl/aes128_decrypt.v" "$repo/test/aes_decryption_testbench.v"
vvp decryption
iverilog -g2012 -o round_trip "$repo/hdl/aes128_nist.v" "$repo/hdl/aes128_decrypt.v" "$repo/test/round_trip_testbench.v"
vvp round_trip +vectors=vectors.txt
```

On this cloud machine, the extracted Icarus package is under `/workspace/.mirrorify-tools/iverilog/usr`. Put its `bin` directory on PATH and pass `-B /workspace/.mirrorify-tools/iverilog/usr/lib/x86_64-linux-gnu/ivl` to each `iverilog` command.

On Windows, use `scripts\run_encryption.bat`, `scripts\run_decryption.bat` and `scripts\run_round_trip.bat`.
