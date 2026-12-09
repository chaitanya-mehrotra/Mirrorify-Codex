# Test results

Tools used in Cloud Linux were Logisim Evolution 3.7.2, OpenJDK 21.0.13, Icarus Verilog 12.0, GTKWave 3.3.121, OpenSSL 3.5.7, Node.js 24.22.3 and Vite 5.4.21. See the [Verilog](VERILOG_GUIDE.md), [Logisim](LOGISIM_GUIDE.md) and [GTKWave](GTKWAVE_GUIDE.md) guides for the commands.

## HDL and Logisim simulation

| Executed check | Expected and observed outcome | Passed |
| --- | --- | ---: |
| Original Verilog encryption bench | All three known ciphertexts matched | 3 |
| Original Verilog decryption bench | All three known plaintexts recovered | 3 |
| Verilog round-trip bench | All 26 OpenSSL pairs matched, with exact edge count, asynchronous reset, repeated operations and stable output checks | 26 |
| Logisim AddRoundKey | FIPS initial state matched `00102030405060708090a0b0c0d0e0f0` | 1 |
| SBox and InvSBox | All 256 entries of each ROM matched the unchanged Verilog FIPS lookup tables | 512 |
| ShiftRows and InvShiftRows | Forward result matched `0055aaff4499ee3388dd2277cc1166bb` and inverse restored the original four words | 2 |
| Six field multipliers | Every byte matched independent polynomial multiplication and reduction | 1,536 |
| MixColumn and InvMixColumn | 32 cases each matched independently computed matrix results | 64 |
| KeyExpansion | K0 through K10 matched the FIPS-197 schedule | 11 |
| Logisim manual-clock end-to-end cases | Both cores agreed with OpenSSL and Verilog. Count advanced only on rising edges, reset worked during processing and both outputs held after Done | 26 |
| Logisim built-in clock end-to-end case | Both FIPS-197 results matched and both counters stopped at 11 | 1 |

**Totals:** 32 HDL cases and 2,153 Logisim cases passed, with zero failures in the completed suites. Counts are per vector or component check, with control assertions included in their respective cases.

The original benches also check the ASCII example, which yielded `45e85f234911a3197c16c18a1bc334b9` and recovered `48656c6c6f20576f726c642121212121`. The FIPS and first SP 800-38A results are listed in the comparison below.

## Cross-model results

For each row, both simulated ciphertexts matched the OpenSSL ciphertext shown, and both recovered blocks matched the original plaintext shown. Cases 7 through 26 came from reproducible seed 128. Refer to `test/reference_vectors.py` for keys, inputs and generation order. Each model took 11 rising edges per core.

| Case | Expected and actual ciphertext | Expected and actual recovered plaintext | Status |
| --- | --- | --- | --- |
| 1 | `69c4e0d86a7b0430d8cdb78070b4c55a` | `00112233445566778899aabbccddeeff` | PASS |
| 2 | `3ad77bb40d7a3660a89ecaf32466ef97` | `6bc1bee22e409f96e93d7e117393172a` | PASS |
| 3 | `f5d3d58503b9699de785895a96fdbaaf` | `ae2d8a571e03ac9c9eb76fac45af8e51` | PASS |
| 4 | `66e94bd4ef8a2c3b884cfa59ca342b2e` | `00000000000000000000000000000000` | PASS |
| 5 | `bcbf217cb280cf30b2517052193ab979` | `ffffffffffffffffffffffffffffffff` | PASS |
| 6 | `0a90e5b74d2807a651f69ac0896a09f6` | `00112233445566778899aabbccddeeff` | PASS |
| 7 | `c56c80d30e1b07bc99ce30222b34393a` | `e112a6f022b874d9e0f8943c9f84d967` | PASS |
| 8 | `ee60f03a684a87907ee24760d2729caa` | `9ece5d07617c37fc284c7a27dafe9051` | PASS |
| 9 | `14cb707efceb8cabba122ef603de3736` | `1c6d0eab47476d937d9c8fb6adb56ae4` | PASS |
| 10 | `0ccfbda7ca0d18d667e2ff49f6ab9314` | `6d45bc1c6084910731cb7a4a2d0eb9c2` | PASS |
| 11 | `0d518fc1abd6dc7c7d063279d468bee6` | `8e5f89b733b2faa4e0c3ef706854c4e8` | PASS |
| 12 | `9a6980e4bd151357ef7d2c9ecc0d5858` | `460309ebd195245b2f3a27d7686f6d78` | PASS |
| 13 | `12d1d1ed0acd278a0165fb4beff9adc4` | `eeeb1b59a3dfd0694278acad1a1dd34e` | PASS |
| 14 | `f81f8d78ae642975ebba8f51b54efbc0` | `6e3ce190bdef9bd65534a8000b612c24` | PASS |
| 15 | `9f1679b2a1a23a0d25e37092aa867572` | `154c369356ccb075777b1f44239a0572` | PASS |
| 16 | `1e0d76016398c0f9125c7a3e2a3d616e` | `9ab0afbcff0bc1cd99e04f91ebdc5d6c` | PASS |
| 17 | `0b9c640bec0e8e7c3704ca2f030d3f8d` | `99b317678ddef5bce7cc1d24928bf773` | PASS |
| 18 | `633bad4d8654f8529ad7ec4226ac2b25` | `9cd61d46d2a2cbf8f4861e51395f477c` | PASS |
| 19 | `3d10286f0b34dba05813f07c0b2b5809` | `5ba39eef648b908d02c799695d254439` | PASS |
| 20 | `5824453b0ee920a9992aae202d875f1d` | `731b6bac18ae67055764767e56562bfc` | PASS |
| 21 | `2b738394085c5914efd06ef00faf9bfc` | `23990a42a60b220c7717b8a7003fb84a` | PASS |
| 22 | `f66be2593928e813cb3245f2e880f782` | `a89fee2fc5c25bda3d4f5dcabd92b9de` | PASS |
| 23 | `84a36d63b38bbf0c10251e1cae171b45` | `a3fc6827f4349fc1b016c91c85b93986` | PASS |
| 24 | `60619d6fe7929364fd71d8d828042bd5` | `7e2a65e489e5e13a12c515c10c5612a4` | PASS |
| 25 | `09c020af705dc2e7dae4690c018c314d` | `b80af110ca5e08d84991da07d02d2dc2` | PASS |
| 26 | `8852313b3a7adcaedd7ffdfab73c8692` | `01454637cc0f5b5d5e93632d070b3c01` | PASS |

## Tool and application checks

- Logisim Evolution 3.7.2 opened the generated main circuit in a graphical session. Automated tests used the same 3.7.2 simulator.
- GTKWave opened all three VCD and layout pairs. Its displayed-signal list included 8, 8 and 16 signals, respectively. Regenerating the files with Icarus produced identical traces apart from the VCD date headers.
- The Mirrorify frontend production build succeeded. `node test/aes_verification_ui.js` passed the FIPS-197 check, both Vite routes served HTML, and a DOM smoke test verified the expected displayed result on each route.
- Windows scripts were reviewed statically. A Windows machine is needed to verify their path discovery and launch behavior. See [Known limitations](KNOWN_LIMITATIONS.md).
