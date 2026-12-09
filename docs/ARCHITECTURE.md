# Architecture

```mermaid
flowchart LR
    D[Block input] --> M[Initial / feedback selection]
    K[128-bit key] --> S[Eleven dynamic round keys]
    C[Clock and reset] --> R[Round counter and controller]
    R --> S
    M --> A[AES transforms and round-key XOR]
    S --> A
    R --> A
    A --> Q[State register]
    Q --> M
    A --> O[Result register]
    R --> Q
    R --> O
    R --> F[Done]
```

The two models run the same round algorithm. Verilog models combinational operations with functions, continuous assignments, and a rising-edge state machine. Logisim realizes each operation with visible components and hierarchical subcircuits. Each block is a 4×4 byte matrix. AES places consecutive bytes down a column. In Logisim, word 0 is the most significant 32 bits and its most significant byte is row 0.

| Operation | Logisim implementation |
| --- | --- |
| AddRoundKey | Four 32-bit XOR gates |
| SubBytes and InvSubBytes | Four word blocks of four 8×256 ROM lookups each |
| ShiftRows and InvShiftRows | Splitters and labelled connections route each byte to its destination |
| Multiply by 2 | Splitter shift and a mux choose whether to XOR the reduction constant `1B` |
| Other field products | XOR selected terms from repeated doubling |
| MixColumns and InvMixColumns | Four parallel MixColumn or InvMixColumn blocks use the AES coefficient matrices |
| KeyExpansion | Ten cascaded KeyStep blocks compute K1 through K10 from K0. RotWord, SubWord, and RoundConstant implement the first word update, followed by a chain of XORs. Four muxes select a round key |
| StateRegister | Four rising-edge registers with common enable and reset |
| RoundCounter | A 4-bit rising-edge counter stops at 11 |
| EncryptionControl and DecryptionControl | Comparators detect counts 0, 10 and 11. The inverse controller selects keys from K10 down to K0 |

Encryption starts with plaintext XOR K0. The nine middle rounds apply SubBytes, ShiftRows, MixColumns, then XOR the selected key. Round 10 omits MixColumns. Decryption starts with ciphertext XOR K10. Its nine middle rounds apply InvShiftRows, InvSubBytes, round-key XOR, then InvMixColumns. Its final round omits InvMixColumns.

| Rising edge after reset | Count after edge | Register update |
| --- | --- | --- |
| 1 | 1 | Initial AddRoundKey is stored in state |
| 2 through 10 | 2 through 10 | The nine middle rounds update state |
| 11 | 11 | The result register captures the final output and Done asserts |
| Later edges | 11 | State, result and Done hold until reset |

At completion the state port still holds the result of the ninth middle round. Read the separate result register for the final block. Input data must be in place before the first edge, and the key must be stable until Done because round keys are combinational. Logisim resets high and Verilog resets low. Each starts automatically when reset is released and the first rising edge arrives.
