import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

import com.cburch.logisim.Main;
import com.cburch.logisim.circuit.CircuitState;
import com.cburch.logisim.comp.Component;
import com.cburch.logisim.data.Value;
import com.cburch.logisim.file.Loader;
import com.cburch.logisim.file.LogisimFile;
import com.cburch.logisim.instance.StdAttr;
import com.cburch.logisim.proj.Project;
import com.cburch.logisim.std.wiring.Pin;

/** Drive and inspect the actual Logisim simulator without opening a Swing window. */
class VerifyCircuit {
    private final LogisimFile file;
    private final Project project;

    VerifyCircuit(File circuit) throws Exception {
        Main.headless = true;
        file = new Loader(null) {
            @Override public void showError(String message) { throw new IllegalStateException(message); }
        }.openLogisimFile(circuit);
        project = new Project(file);
    }

    private class Bench {
        final String name;
        final CircuitState state;
        final Map<String, Component> pins = new HashMap<>();

        Bench(String name) {
            this.name = name;
            var circuit = file.getCircuit(name);
            if (circuit == null) throw new AssertionError("Missing circuit " + name);
            state = new CircuitState(project, circuit);
            for (var component : circuit.getNonWires()) {
                if (component.getFactory() instanceof Pin) {
                    pins.put(component.getAttributeSet().getValue(StdAttr.LABEL), component);
                }
            }
        }

        void set(String pin, long value) {
            var component = pins.get(pin);
            if (component == null) throw new AssertionError(name + " has no pin " + pin);
            var width = component.getAttributeSet().getValue(StdAttr.WIDTH);
            Pin.FACTORY.setValue(state.getInstanceState(component), Value.createKnown(width, value));
            state.markComponentAsDirty(component);
        }

        void settle() {
            var propagator = state.getPropagator();
            propagator.propagate();
            if (propagator.isOscillating()) throw new AssertionError(name + " oscillates");
        }

        long get(String pin) {
            var component = pins.get(pin);
            if (component == null) throw new AssertionError(name + " has no pin " + pin);
            var value = Pin.FACTORY.getValue(state.getInstanceState(component));
            if (!value.isFullyDefined()) throw new AssertionError(name + "." + pin + " is " + value);
            return value.toLongValue();
        }

        void expect(String pin, long expected) {
            long actual = get(pin);
            if (actual != expected) {
                throw new AssertionError(String.format("%s.%s expected %x, got %x", name, pin, expected, actual));
            }
        }

        void setWords(String prefix, String hex) {
            for (int i = 0; i < 4; i++) set(prefix + i, Long.parseLong(hex.substring(i * 8, i * 8 + 8), 16));
        }

        String readWords(String prefix) {
            var result = new StringBuilder();
            for (int i = 0; i < 4; i++) result.append(String.format("%08x", get(prefix + i)));
            return result.toString();
        }

        void expectWords(String prefix, String expected) {
            var actual = readWords(prefix);
            if (!expected.equals(actual)) throw new AssertionError(name + "." + prefix + " expected " + expected + ", got " + actual);
        }

        void tick() {
            set("ManualClock", 1);
            settle();
            long encRound = get("EncRound");
            long decRound = get("DecRound");
            set("ManualClock", 0);
            settle();
            expect("EncRound", encRound);
            expect("DecRound", decRound);
        }
    }

    void xor() {
        var b = new Bench("AddRoundKey");
        b.setWords("A", "00112233445566778899aabbccddeeff");
        b.setWords("K", "000102030405060708090a0b0c0d0e0f");
        b.settle();
        b.expectWords("Y", "00102030405060708090a0b0c0d0e0f0");
        System.out.println("PASS AddRoundKey");
    }

    void boxes(Path tables) throws Exception {
        var rows = Files.readAllLines(tables);
        if (rows.size() != 256) throw new AssertionError("Expected 256 S-box reference rows");
        var forward = new Bench("SBox");
        var inverse = new Bench("InvSBox");
        for (int i = 0; i < rows.size(); i++) {
            var expected = rows.get(i).split(" ");
            forward.set("A", i);
            forward.settle();
            forward.expect("Y", Integer.parseInt(expected[0], 16));
            inverse.set("A", i);
            inverse.settle();
            inverse.expect("Y", Integer.parseInt(expected[1], 16));
        }
        System.out.println("PASS SBox and InvSBox, 512 entries");
    }

    void rows() {
        var forward = new Bench("ShiftRows");
        forward.setWords("A", "00112233445566778899aabbccddeeff");
        forward.settle();
        forward.expectWords("Y", "0055aaff4499ee3388dd2277cc1166bb");
        var inv = new Bench("InvShiftRows");
        inv.setWords("A", forward.readWords("Y"));
        inv.settle();
        inv.expectWords("Y", "00112233445566778899aabbccddeeff");
        System.out.println("PASS ShiftRows and InvShiftRows");
    }

    private static int fieldProduct(int a, int b) {
        int product = 0;
        for (int i = 0; i < 8; i++) if ((b & (1 << i)) != 0) product ^= a << i;
        for (int i = 14; i >= 8; i--) if ((product & (1 << i)) != 0) product ^= 0x11b << (i - 8);
        return product;
    }

    void mix() {
        for (int coefficient : new int[]{2, 3, 9, 11, 13, 14}) {
            var b = new Bench("MultiplyBy" + coefficient);
            for (int input = 0; input < 256; input++) {
                b.set("A", input);
                b.settle();
                b.expect("Y", fieldProduct(input, coefficient));
            }
        }
        for (String name : List.of("MixColumn", "InvMixColumn")) {
            var b = new Bench(name);
            var random = new Random(128);
            int[] row = name.startsWith("Inv") ? new int[]{14, 11, 13, 9} : new int[]{2, 3, 1, 1};
            for (int i = 0; i < 32; i++) {
                long input = i == 0 ? 0xd4bf5d30L : random.nextInt() & 0xffffffffL;
                long output = 0;
                for (int r = 0; r < 4; r++) {
                    int value = 0;
                    for (int c = 0; c < 4; c++) {
                        value ^= fieldProduct((int)(input >>> (24 - 8 * c)) & 0xff, row[(c - r + 4) % 4]);
                    }
                    output = (output << 8) | value;
                }
                b.set("A", input);
                b.settle();
                b.expect("Y", output);
            }
        }
        System.out.println("PASS 1536 field products and 64 MixColumn/InvMixColumn cases");
    }

    void keys() {
        var b = new Bench("KeyExpansion");
        var expected = List.of("000102030405060708090a0b0c0d0e0f",
            "d6aa74fdd2af72fadaa678f1d6ab76fe", "b692cf0b643dbdf1be9bc5006830b3fe",
            "b6ff744ed2c2c9bf6c590cbf0469bf41", "47f7f7bc95353e03f96c32bcfd058dfd",
            "3caaa3e8a99f9deb50f3af57adf622aa", "5e390f7df7a69296a7553dc10aa31f6b",
            "14f9701ae35fe28c440adf4d4ea9c026", "47438735a41c65b9e016baf4aebf7ad2",
            "549932d1f08557681093ed9cbe2c974e", "13111d7fe3944a17f307a78b4d2b30c5");
        b.setWords("K", expected.get(0));
        for (int i = 0; i < expected.size(); i++) {
            b.set("Index", i);
            b.settle();
            b.expectWords("Y", expected.get(i));
        }
        System.out.println("PASS 11 FIPS-197 round keys");
    }

    void full(Path path) throws Exception {
        var b = new Bench("CRYPTOCORE_Main");
        b.set("AutoClock", 0);
        b.set("ManualClock", 0);
        int passed = 0;
        for (String row : Files.readAllLines(path)) {
            var vector = row.split(" ");
            b.set("Reset", 1);
            b.setWords("Plaintext", vector[0]);
            b.setWords("Key", vector[1]);
            b.setWords("CipherIn", vector[2]);
            b.settle();
            expectReset(b);
            b.tick();
            expectReset(b);
            b.set("Reset", 0);
            b.settle();
            if (passed == 0) {
                b.tick();
                b.tick();
                b.expect("EncRound", 2);
                b.expect("DecRound", 2);
                b.set("Reset", 1);
                b.settle();
                expectReset(b);
                b.set("Reset", 0);
                b.settle();
            }
            for (int step = 1; step <= 11; step++) {
                b.tick();
                b.expect("EncRound", step);
                b.expect("DecRound", step);
                b.expect("EncDone", step == 11 ? 1 : 0);
                b.expect("DecDone", step == 11 ? 1 : 0);
            }
            for (int extra = 0; extra < 4; extra++) {
                b.expectWords("Ciphertext", vector[2]);
                b.expectWords("Recovered", vector[0]);
                b.expect("EncRound", 11);
                b.expect("DecRound", 11);
                b.expect("EncDone", 1);
                b.expect("DecDone", 1);
                b.tick();
            }
            System.out.printf("PASS Logisim %d ciphertext=%s recovered=%s (11 edges)%n",
                              ++passed, vector[2], vector[0]);
        }
        if (passed != 26) throw new AssertionError("Expected 26 vectors; got " + passed);
        autoClock(b);
        System.out.println("PASS 26 Logisim encryption/decryption cases, 0 failed");
    }

    private void autoClock(Bench b) {
        b.set("Reset", 1);
        b.set("AutoClock", 1);
        b.setWords("Plaintext", "00112233445566778899aabbccddeeff");
        b.setWords("Key", "000102030405060708090a0b0c0d0e0f");
        b.setWords("CipherIn", "69c4e0d86a7b0430d8cdb78070b4c55a");
        b.settle();
        expectReset(b);
        b.set("Reset", 0);
        b.settle();
        for (int halfCycle = 0; halfCycle < 24; halfCycle++) {
            b.state.getPropagator().toggleClocks();
            b.settle();
        }
        b.expect("EncRound", 11);
        b.expect("DecRound", 11);
        b.expect("EncDone", 1);
        b.expect("DecDone", 1);
        b.expectWords("Ciphertext", "69c4e0d86a7b0430d8cdb78070b4c55a");
        b.expectWords("Recovered", "00112233445566778899aabbccddeeff");
        System.out.println("PASS built-in clock FIPS-197 case");
    }

    private void expectReset(Bench b) {
        b.expect("EncRound", 0);
        b.expect("DecRound", 0);
        b.expect("EncDone", 0);
        b.expect("DecDone", 0);
        b.expectWords("Ciphertext", "0".repeat(32));
        b.expectWords("Recovered", "0".repeat(32));
    }

    public static void main(String[] args) {
        try {
            var verifier = new VerifyCircuit(new File(args[0]));
            verifier.xor();
            if (verifier.file.getCircuit("SBox") != null) verifier.boxes(Path.of(args[1]));
            if (verifier.file.getCircuit("ShiftRows") != null) verifier.rows();
            if (verifier.file.getCircuit("MixColumn") != null) verifier.mix();
            if (verifier.file.getCircuit("KeyExpansion") != null) verifier.keys();
            if (verifier.file.getCircuit("CRYPTOCORE_Main") != null) verifier.full(Path.of(args[2]));
        } catch (Exception | AssertionError error) {
            error.printStackTrace();
            System.exit(1);
        }
        System.exit(0);
    }
}
