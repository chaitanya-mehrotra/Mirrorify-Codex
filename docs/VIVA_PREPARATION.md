# Viva preparation

1. **What does AES-128 mean?** AES with a 128-bit key. All AES variants process 128-bit blocks.
2. **Is AES symmetric?** Yes. Encryption and decryption use the same secret key.
3. **How many rounds does AES-128 use?** Ten, with an initial AddRoundKey before round 1.
4. **Why are there eleven round keys?** The initial XOR uses K0 and each of the ten rounds uses another key.
5. **What is the state?** The 16 data bytes arranged in a four-row, four-column matrix.
6. **How is the state laid out?** Consecutive bytes fill one column from top to bottom before the next.
7. **What does AddRoundKey do?** It XORs the state with the selected 128-bit round key.
8. **Why does the same XOR undo itself?** For any bit, XOR with the same key bit twice restores the original bit.
9. **What is the XOR output when inputs match?** Zero. It is one when they differ.
10. **What does SubBytes do?** It substitutes each input byte with the corresponding S-box entry.
11. **Why does AES need an S-box?** It introduces nonlinearity into the transformation.
12. **How many ROM entries are in each S-box?** 256, indexed by all possible 8-bit inputs.
13. **How is InvSubBytes related to SubBytes?** For every byte, applying one after the other restores that byte.
14. **What is ROM?** Read-only memory. The S-box ROM outputs the value stored at its input address.
15. **Does the S-box ROM require a clock?** No. In this circuit its output follows the current input address.
16. **What does ShiftRows do?** It rotates row 0 by zero bytes, row 1 by one, row 2 by two, and row 3 by three to the left.
17. **How is ShiftRows implemented in Logisim?** Splitters expose the bytes and wiring reconnects them in the new order.
18. **What does MixColumns do?** It combines the four bytes in each column using the AES field matrix.
19. **Why use a finite field?** Byte addition and multiplication stay within 256 values, and nonzero elements have multiplicative inverses.
20. **How does AES add field elements?** By bitwise XOR.
21. **How does the circuit multiply by two?** Shift left, then XOR with `1B` if the original top bit was one.
22. **How does it multiply by three?** XOR the input with its product by two.
23. **Does round 10 use MixColumns?** No. The final forward round uses SubBytes, ShiftRows and AddRoundKey.
24. **Which key is used first during decryption?** K10, because the initial inverse step undoes the last encryption XOR.
25. **What are the inverse middle-round operations?** InvShiftRows, InvSubBytes, AddRoundKey and InvMixColumns, in that order.
26. **What is key expansion?** Computing the eleven round keys from the supplied 128-bit key.
27. **What are RotWord and SubWord?** RotWord rotates a four-byte word by one byte. SubWord substitutes each byte.
28. **What is Rcon?** An eight-bit round constant applied to the most significant byte of the schedule update word.
29. **Does changing the key require replacing a ROM?** No. The ROMs hold fixed substitution and round-constant tables. Gates compute the actual keys from the current input.
30. **What makes a circuit combinational?** Its output depends on current inputs without stored state.
31. **What makes a circuit sequential?** Its behavior depends on stored state as well as current inputs.
32. **What does a flip-flop store?** One bit. Banks of flip-flops store the wider registers.
33. **What does a register enable do?** It controls whether the register captures data on the clock edge or retains its previous value.
34. **What does a multiplexer do?** It selects one of several inputs using a selector value.
35. **What does a comparator do here?** It detects count values for initial processing, the final round and completion.
36. **Why stop the counter at 11?** One edge handles the initial XOR and ten edges handle the numbered rounds.
37. **When can the output be read?** After the eleventh rising edge, when Done goes high.
38. **Why is the state register different from the result register?** State stores the intermediate feedback value. The result register captures the final output separately.
39. **What is an asynchronous reset?** A reset that clears state independently of a clock edge.
40. **How do you run another operation?** Assert reset, set the inputs and key, release reset, then apply the next rising edge.
41. **Why hold the key until Done?** The combinational schedule follows the current key, and later rounds still use it.
42. **Why use nonblocking assignments in the RTL?** They schedule clocked register updates together after evaluating the right-hand sides from the previous state.
43. **What does Icarus Verilog do?** `iverilog` compiles the RTL and testbench. `vvp` runs the compiled simulation.
44. **What does GTKWave do?** It displays timestamped signal changes from a simulator-generated VCD file.
45. **What does Logisim Evolution do?** It simulates the graphical circuit from digital components and wire connections.
46. **Why use OpenSSL in the tests?** It gives an independent expected result so a matching bug in encryption and decryption cannot pass solely by round-tripping.
47. **Why display four words in Logisim?** Version 3.7.2 permits individual buses up to 64 bits. Four 32-bit words also map neatly to AES columns.
48. **How do you identify a failing round in a trace?** Find the incorrect state transition at a rising edge and inspect its count, key and preceding state.
