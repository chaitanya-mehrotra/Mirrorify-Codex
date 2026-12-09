# Known limitations

- The graphical circuit targets Logisim Evolution 3.7.2. Other versions may migrate its project format and have not been qualified.
- Both models process one 128-bit block with AES-128. They do not implement message padding, an authenticated cipher mode, secure key storage, or side-channel protections.
- Hold the key stable throughout a run. Prepare plaintext and ciphertext before the first edge. Assert reset to start another operation.
- Logisim runs two cores side by side using separate plaintext and ciphertext inputs. In the Verilog round-trip bench, the decryption input is physically connected to the encryption output.
- The all-in-one Logisim JAR and platform executables are external prerequisites. The Java verification command needs a JDK with source-file launching.
- Windows batch launchers were prepared for Command Prompt. The Windows execution environment was unavailable for runtime validation. The equivalent HDL and Logisim commands were exercised in Cloud Linux.
- No FPGA timing, area or power measurements are available. The trace times reflect testbench clocks.
