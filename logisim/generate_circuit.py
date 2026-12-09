"""Generate the hierarchical Logisim Evolution 3.7.2 AES circuit."""

from pathlib import Path
import argparse
import xml.etree.ElementTree as ET


def attr(element, **values):
    for name, value in values.items():
        ET.SubElement(element, "a", name=name, val=str(value))


def loc(x, y):
    return f"({x},{y})"


class Project:
    def __init__(self):
        self.xml = ET.Element("project", source="3.7.2", version="1.0")
        for i, lib in enumerate(("Wiring", "Gates", "Plexers", "Arithmetic", "Memory", "I/O", "Base")):
            ET.SubElement(self.xml, "lib", name=str(i), desc="#" + lib)
        ET.SubElement(self.xml, "main", name="CRYPTOCORE_Main")
        toolbar = ET.SubElement(self.xml, "toolbar")
        for name in ("Poke Tool", "Edit Tool", "Text Tool"):
            ET.SubElement(toolbar, "tool", lib="6", name=name)
        self.blocks = {}

    def block(self, name, inputs, outputs, *, demo=False):
        block = Block(self, name, inputs, outputs, demo)
        self.blocks[name] = block
        return block

    def write(self, path, main="CRYPTOCORE_Main"):
        self.xml.find("main").set("name", main)
        ET.indent(self.xml)
        ET.ElementTree(self.xml).write(path, encoding="UTF-8", xml_declaration=True)


class Block:
    def __init__(self, project, name, inputs, outputs, demo):
        self.project = project
        self.inputs = inputs
        self.outputs = outputs
        self.xml = ET.SubElement(project.xml, "circuit", name=name)
        attr(self.xml, appearance="custom")
        self.index = 0
        self.columns = 2 if demo else 4
        height = 40 + 20 * max(len(inputs), len(outputs))
        appearance = ET.SubElement(self.xml, "appear")
        ET.SubElement(appearance, "rect", x="50", y="50", width="200", height=str(height),
                      fill="#eff5fa", stroke="#324b60", **{"stroke-width": "2"})
        ET.SubElement(appearance, "text", x="150", y="66", **{"text-anchor": "middle", "font-size": "13", "font-family": "SansSerif"}).text = name
        for is_output, pins in ((False, inputs), (True, outputs)):
            for i, (label, bits) in enumerate(pins):
                x, y = ((1120 if demo else 1950) if is_output else (210 if demo else 140)), 140 + i * 40
                px, py = (250 if is_output else 50), 80 + i * 20
                radius = 5 if is_output else 4
                ET.SubElement(appearance, "circ-port", pin=f"{x},{y}",
                              x=str(px - radius), y=str(py - radius),
                              width=str(2 * radius), height=str(2 * radius))
                ET.SubElement(appearance, "text", x=str(px + (-10 if is_output else 10)),
                              y=str(py + 4), **{"text-anchor": "end" if is_output else "start", "font-size": "11", "font-family": "SansSerif"}).text = label
                self.component(0, "Pin", x, y, width=bits, label=label, facing="west" if is_output else "east",
                               output=str(is_output).lower(), tristate="false", radix="16" if bits > 1 else "2")
                self.terminal(x, y, label, bits, right=not is_output)
        ET.SubElement(appearance, "circ-anchor", x="45", y="45", width="10", height="10", facing="east")

    def component(self, lib, name, x, y, **attributes):
        attrs = {"name": name, "loc": loc(x, y)}
        if lib is not None:
            attrs["lib"] = str(lib)
        element = ET.SubElement(self.xml, "comp", attrs)
        attr(element, **attributes)
        return element

    def terminal(self, x, y, label, bits, *, right=False, down=False):
        tx, ty = (x, y + 20) if down else (x + (20 if right else -20), y)
        ET.SubElement(self.xml, "wire", {"from": loc(x, y), "to": loc(tx, ty)})
        facing = "north" if down else "west" if right else "east"
        self.component(0, "Tunnel", tx, ty, label=label, width=bits, facing=facing,
                       labelfont="SansSerif plain 10")

    def slot(self):
        index = self.index
        self.index += 1
        return 350 + index % self.columns * 360, 160 + index // self.columns * 350

    def instance(self, name, inputs, outputs, *, position=None):
        block = self.project.blocks[name]
        x, y = position or self.slot()
        self.component(None, name, x, y)
        for i, ((_, bits), label) in enumerate(zip(block.inputs, inputs, strict=True)):
            self.terminal(x, y + 30 + i * 20, label, bits)
        for i, ((_, bits), label) in enumerate(zip(block.outputs, outputs, strict=True)):
            self.terminal(x + 200, y + 30 + i * 20, label, bits, right=True)

    def gate(self, kind, inputs, output, bits):
        x, y = self.slot()
        self.component(1, kind + " Gate", x, y, width=bits)
        offsets = {"XOR": [(-60, -20), (-60, 20)], "AND": [(-50, -20), (-50, 20)],
                   "OR": [(-50, -20), (-50, 20)], "NOT": [(-30, 0)]}
        for (dx, dy), label in zip(offsets[kind], inputs, strict=True):
            self.terminal(x + dx, y + dy, label, bits)
        self.terminal(x, y, output, bits, right=True)

    def constant(self, label, bits, value):
        x, y = self.slot()
        self.component(0, "Constant", x, y, width=bits, value=hex(value))
        self.terminal(x, y, label, bits, right=True)

    def split(self, whole, parts, widths):
        x, y = self.slot()
        bits = sum(widths)
        mapping = {}
        bit = 0
        for i, width in enumerate(widths):
            for _ in range(width):
                mapping[f"bit{bit}"] = i
                bit += 1
        self.component(0, "Splitter", x, y, incoming=bits, fanout=len(parts),
                       appear="center", spacing=2, **mapping)
        self.terminal(x, y, whole, bits)
        for i, (label, width) in enumerate(zip(parts, widths, strict=True)):
            self.terminal(x + 20, y + 20 * (i - len(parts) // 2), label, width, right=True)

    def rom(self, source, dest, address_bits, data):
        x, y = self.slot()
        rom = self.component(4, "ROM", x, y, addrWidth=address_bits, dataWidth=8, appearance="classic")
        contents = ET.SubElement(rom, "a", name="contents")
        contents.text = f"addr/data: {address_bits} 8\nv3.0 hex words plain\n" + "\n".join(
            " ".join(f"{v:02x}" for v in data[i:i + 16]) for i in range(0, len(data), 16)) + "\n"
        self.terminal(x, y + 10, source, address_bits)
        self.terminal(x + 240, y + 60, dest, 8, right=True)

    def mux(self, values, select, dest, bits, *, position=None):
        x, y = position or self.slot()
        select_width = (len(values) - 1).bit_length()
        self.component(2, "Multiplexer", x, y, width=bits, select=select_width, enable="false")
        for i, value in enumerate(values):
            dy = (20 * i - 10) if len(values) == 2 else 10 * (i - len(values) // 2)
            self.terminal(x - (30 if len(values) == 2 else 40), y + dy, value, bits)
        self.terminal(x - 20, y + len(values) // 2 * 10 + (10 if len(values) == 2 else 0),
                      select, select_width, down=True)
        self.terminal(x, y, dest, bits, right=True)

    def register(self, data, dest, bits, clock, reset, enable):
        x, y = self.slot()
        self.component(4, "Register", x, y, width=bits, appearance="classic", trigger="rising")
        self.terminal(x - 30, y, data, bits)
        self.terminal(x - 30, y + 10, enable, 1)
        self.terminal(x - 20, y + 20, clock, 1, down=True)
        self.terminal(x - 10, y + 20, reset, 1, down=True)
        self.terminal(x, y, dest, bits, right=True)


def ports(names, bits):
    return [(name, bits) for name in names]


def add_round_key(project):
    a, k, out = [[f"{prefix}{i}" for i in range(4)] for prefix in ("A", "K", "Y")]
    b = project.block("AddRoundKey", ports(a + k, 32), ports(out, 32))
    for left, right, dest in zip(a, k, out, strict=True):
        b.gate("XOR", [left, right], dest, 32)


def gf_multiply(a, b):
    """Compute ROM contents from the AES field polynomial."""
    product = 0
    while b:
        if b & 1:
            product ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11B
        b >>= 1
    return product


def sbox_tables():
    def rotate(value, count):
        return ((value << count) | (value >> (8 - count))) & 0xFF

    forward, inverse = [], [0] * 256
    for value in range(256):
        reciprocal = next((n for n in range(1, 256) if gf_multiply(value, n) == 1), 0)
        result = reciprocal ^ 0x63
        for count in range(1, 5):
            result ^= rotate(reciprocal, count)
        forward.append(result)
        inverse[result] = value
    return forward, inverse


def words(prefix):
    return [f"{prefix}{i}" for i in range(4)]


def substitution(project):
    for prefix, name, table in zip(("", "Inv"), ("SBox", "InvSBox"), sbox_tables(), strict=True):
        box = project.block(name, ports(["A"], 8), ports(["Y"], 8))
        box.rom("A", "Y", 8, table)
        word = project.block("SubWord" if not prefix else "InvSubWord",
                             ports(["A"], 32), ports(["Y"], 32))
        word.split("A", words("In"), [8] * 4)
        for source, dest in zip(words("In"), words("Out"), strict=True):
            word.instance(name, [source], [dest])
        word.split("Y", words("Out"), [8] * 4)
        block = project.block(prefix + "SubBytes", ports(words("A"), 32), ports(words("Y"), 32))
        for source, dest in zip(words("A"), words("Y"), strict=True):
            block.instance("SubWord" if not prefix else "InvSubWord", [source], [dest])


def row_shifts(project):
    for inverse in (False, True):
        name = "InvShiftRows" if inverse else "ShiftRows"
        b = project.block(name, ports(words("A"), 32), ports(words("Y"), 32))
        for column in range(4):
            b.split(f"A{column}", [f"C{column}_R{row}" for row in (3, 2, 1, 0)], [8] * 4)
        for column in range(4):
            step = -1 if inverse else 1
            b.split(f"Y{column}", [f"C{(column + step * row) % 4}_R{row}" for row in (3, 2, 1, 0)],
                    [8] * 4)


def mix_columns(project):
    b = project.block("MultiplyBy2", ports(["A"], 8), ports(["Y"], 8))
    b.split("A", ["Low7", "HighBit"], [7, 1])
    b.constant("ZeroBit", 1, 0)
    b.split("Shifted", ["ZeroBit", "Low7"], [1, 7])
    b.constant("ZeroByte", 8, 0)
    b.constant("Reduction", 8, 0x1B)
    b.mux(["ZeroByte", "Reduction"], "HighBit", "Mask", 8)
    b.gate("XOR", ["Shifted", "Mask"], "Y", 8)

    for coefficient in (3, 9, 11, 13, 14):
        b = project.block(f"MultiplyBy{coefficient}", ports(["A"], 8), ports(["Y"], 8))
        powers = ["A"]
        for power in range(1, coefficient.bit_length()):
            powers.append(f"Times{1 << power}")
            b.instance("MultiplyBy2", [powers[-2]], [powers[-1]])
        selected = [label for bit, label in enumerate(powers) if coefficient & (1 << bit)]
        for i, term in enumerate(selected[1:], start=1):
            b.gate("XOR", [selected[0] if i == 1 else f"Partial{i - 1}", term],
                   "Y" if i == len(selected) - 1 else f"Partial{i}", 8)

    for prefix, coefficients in (("", (2, 3, 1, 1)), ("Inv", (14, 11, 13, 9))):
        name = prefix + "MixColumn"
        b = project.block(name, ports(["A"], 32), ports(["Y"], 32))
        b.split("A", list(reversed(words("B"))), [8] * 4)
        products = {}
        for col in range(4):
            for value in sorted(set(coefficients) - {1}):
                label = f"B{col}Times{value}"
                b.instance(f"MultiplyBy{value}", [f"B{col}"], [label])
                products[col, value] = label
        for row in range(4):
            terms = [products.get((col, coefficients[(col - row) % 4]), f"B{col}") for col in range(4)]
            b.gate("XOR", terms[:2], f"Left{row}", 8)
            b.gate("XOR", terms[2:], f"Right{row}", 8)
            b.gate("XOR", [f"Left{row}", f"Right{row}"], f"Y{row}", 8)
        b.split("Y", list(reversed(words("Y"))), [8] * 4)
        b = project.block(name + "s", ports(words("A"), 32), ports(words("Y"), 32))
        for source, dest in zip(words("A"), words("Y"), strict=True):
            b.instance(name, [source], [dest])


def key_expansion(project):
    b = project.block("RotWord", ports(["A"], 32), ports(["Y"], 32))
    b.split("A", ["B3", "B2", "B1", "B0"], [8] * 4)
    b.split("Y", ["B0", "B3", "B2", "B1"], [8] * 4)
    b = project.block("RoundConstant", ports(["Round"], 4), ports(["Y"], 8))
    b.rom("Round", "Y", 4, [0, 1, 2, 4, 8, 16, 32, 64, 128, 27, 54, 0, 0, 0, 0, 0])
    b = project.block("KeyStep", ports(words("K"), 32) + ports(["Round"], 4), ports(words("Y"), 32))
    b.instance("RotWord", ["K3"], ["Rotated"])
    b.instance("SubWord", ["Rotated"], ["Substituted"])
    b.instance("RoundConstant", ["Round"], ["Rcon"])
    b.constant("Zero24", 24, 0)
    b.split("RconWord", ["Zero24", "Rcon"], [24, 8])
    b.gate("XOR", ["Substituted", "RconWord"], "G", 32)
    b.gate("XOR", ["K0", "G"], "Y0", 32)
    for i in range(1, 4):
        b.gate("XOR", [f"K{i}", f"Y{i - 1}"], f"Y{i}", 32)

    b = project.block("KeyExpansion", ports(words("K"), 32) + ports(["Index"], 4), ports(words("Y"), 32))
    schedule = [words("K")]
    for round_number in range(1, 11):
        b.constant(f"Round{round_number}", 4, round_number)
        next_key = words(f"K{round_number}_")
        b.instance("KeyStep", schedule[-1] + [f"Round{round_number}"], next_key)
        schedule.append(next_key)
    for i in range(4):
        b.mux([key[i] for key in schedule] + [schedule[-1][i]] * 5, "Index", f"Y{i}", 32)


def control(project):
    b = project.block("StateRegister", ports(words("D"), 32) + ports(["Clock", "Reset", "Enable"], 1),
                      ports(words("Q"), 32))
    for i in range(4):
        b.register(f"D{i}", f"Q{i}", 32, "Clock", "Reset", "Enable")

    b = project.block("RoundCounter", ports(["Clock", "Reset"], 1), ports(["Count"], 4))
    b.constant("Zero", 1, 0)
    b.constant("One", 1, 1)
    b.constant("ZeroWord", 4, 0)
    x, y = b.slot()
    b.component(4, "Counter", x, y, width=4, max="0xb", ongoal="stay",
                appearance="classic", trigger="rising")
    for dx, dy, label, bits in ((-30, -10, "Zero", 1), (-30, 0, "ZeroWord", 4),
                                 (-30, 10, "One", 1), (-20, -20, "One", 1)):
        b.terminal(x + dx, y + dy, label, bits)
    b.terminal(x - 20, y + 20, "Clock", 1, down=True)
    b.terminal(x - 10, y + 20, "Reset", 1, down=True)
    b.terminal(x, y, "Count", 4, right=True)

    for name in ("EncryptionControl", "DecryptionControl"):
        b = project.block(name, ports(["Count"], 4),
                          ports(["Initial", "Final", "Done", "Active"], 1) + ports(["KeyIndex"], 4))
        for label, number in (("Initial", 0), ("Final", 10), ("Done", 11)):
            b.constant(f"Value{number}", 4, number)
            x, y = b.slot()
            b.component(3, "Comparator", x, y, width=4)
            b.terminal(x - 40, y - 10, "Count", 4)
            b.terminal(x - 40, y + 10, f"Value{number}", 4)
            b.terminal(x, y, label, 1, right=True)
        b.gate("NOT", ["Done"], "Active", 1)
        b.constant("Zero", 4, 0)
        if name == "EncryptionControl":
            b.mux(["Count", "Zero"], "Done", "KeyIndex", 4)
        else:
            for step in range(1, 10):
                b.constant(f"Value{step}", 4, step)
            b.mux([f"Value{step}" for step in range(10, -1, -1)] + ["Zero"] * 5,
                  "Count", "KeyIndex", 4)


def select_words(b, before, after, select, dest):
    for a, c, y in zip(before, after, dest, strict=True):
        b.mux([a, c], select, y, 32)


def engine(project, inverse):
    name = "AES_Decryption" if inverse else "AES_Encryption"
    b = project.block(name, ports(words("Data") + words("Key"), 32) + ports(["Clock", "Reset"], 1),
                      ports(words("Result") + words("State") + words("RoundKey"), 32) +
                      ports(["Count"], 4) + ports(["Done"], 1))
    b.instance("RoundCounter", ["Clock", "Reset"], ["Count"])
    b.instance("DecryptionControl" if inverse else "EncryptionControl", ["Count"],
               ["Initial", "Final", "Done", "Active", "KeyIndex"])
    b.instance("KeyExpansion", words("Key") + ["KeyIndex"], words("RoundKey"))
    if inverse:
        b.instance("InvShiftRows", words("State"), words("Shifted"))
        b.instance("InvSubBytes", words("Shifted"), words("Substituted"))
        select_words(b, words("Substituted"), words("Data"), "Initial", words("Selected"))
        b.instance("AddRoundKey", words("Selected") + words("RoundKey"), words("Added"))
        b.instance("InvMixColumns", words("Added"), words("Mixed"))
        select_words(b, words("Mixed"), words("Added"), "Initial", words("Next"))
        final = words("Added")
    else:
        b.instance("SubBytes", words("State"), words("Substituted"))
        b.instance("ShiftRows", words("Substituted"), words("Shifted"))
        b.instance("MixColumns", words("Shifted"), words("Mixed"))
        select_words(b, words("Mixed"), words("Shifted"), "Final", words("RoundData"))
        select_words(b, words("RoundData"), words("Data"), "Initial", words("Selected"))
        b.instance("AddRoundKey", words("Selected") + words("RoundKey"), words("Next"))
        final = words("Next")
    b.gate("NOT", ["Final"], "NotFinal", 1)
    b.gate("AND", ["Active", "NotFinal"], "StateEnable", 1)
    b.instance("StateRegister", words("Next") + ["Clock", "Reset", "StateEnable"], words("State"))
    b.instance("StateRegister", final + ["Clock", "Reset", "Final"], words("Result"))


def main_circuit(project):
    b = project.block("CRYPTOCORE_Main", ports(words("Plaintext") + words("Key") + words("CipherIn"), 32) +
                      ports(["ManualClock", "Reset", "AutoClock"], 1),
                      ports(words("Ciphertext"), 32) + ports(["EncRound"], 4) + ports(["EncDone"], 1) +
                      ports(words("Recovered"), 32) + ports(["DecRound"], 4) + ports(["DecDone"], 1),
                      demo=True)
    b.component(0, "Clock", 390, 800)
    b.terminal(390, 800, "Oscillator", 1, right=True)
    b.mux(["ManualClock", "Oscillator"], "AutoClock", "CoreClock", 1, position=(540, 740))
    for name, input_name, output_name, prefix, y in (
        ("AES_Encryption", "Plaintext", "Ciphertext", "Enc", 180),
        ("AES_Decryption", "CipherIn", "Recovered", "Dec", 550),
    ):
        b.instance(name, words(input_name) + words("Key") + ["CoreClock", "Reset"],
                   words(output_name) + words(prefix + "State") + words(prefix + "Key") +
                   [prefix + "Round", prefix + "Done"], position=(680, y))
        b.component(5, "LED", 810, y + 330, facing="west")
        b.terminal(810, y + 330, prefix + "Done", 1)
        for i, signal in enumerate(words(prefix + "State") + words(prefix + "Key")):
            probe_y = y + i * 40
            b.component(0, "Probe", 1390, probe_y, label=signal + "Probe", radix="16",
                        facing="west")
            b.terminal(1390, probe_y, signal, 32)


def generate(path, stage):
    project = Project()
    add_round_key(project)
    if stage == "xor":
        sample = project.block("Sample", ports(["A", "K"], 32), ports(["Y"], 32))
        sample.constant("Zero", 32, 0)
        sample.instance("AddRoundKey", ["A", "Zero", "Zero", "Zero", "K", "Zero", "Zero", "Zero"],
                        ["Y", "Unused1", "Unused2", "Unused3"])
        project.write(path, "Sample")
        return
    substitution(project)
    if stage in ("rows", "mix", "keys", "complete"):
        row_shifts(project)
    if stage in ("mix", "keys", "complete"):
        mix_columns(project)
    if stage in ("keys", "complete"):
        key_expansion(project)
    if stage == "complete":
        control(project)
        engine(project, False)
        engine(project, True)
        main_circuit(project)
    project.write(path, "CRYPTOCORE_Main" if stage == "complete" else {
        "sbox": "SBox", "rows": "ShiftRows", "mix": "MixColumns", "keys": "KeyExpansion"
    }[stage])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=["xor", "sbox", "rows", "mix", "keys", "complete"], default="complete")
    parser.add_argument("output", nargs="?", type=Path, default=Path(__file__).with_name("CRYPTOCORE.circ"))
    args = parser.parse_args()
    generate(args.output, args.stage)
