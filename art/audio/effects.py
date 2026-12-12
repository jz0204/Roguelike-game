"""Make the mono, gap-separated Web Audio effects bank and its exact cue sheet."""

import numpy as np
from acoustics import (
    F,
    ROOT,
    SR,
    TAU,
    bell,
    clock,
    fade,
    filtered,
    freq,
    panadd,
    pitched,
    rain,
    ramp,
    reverberate,
    sample,
    samples_at,
    volume,
    write,
)
import json
from collections import OrderedDict


class Effect:
    def __init__(self, seconds, seed):
        self.x = np.zeros(samples_at(seconds), dtype=F)
        self.rng = np.random.default_rng(seed)

    def mix(self, sound, gain=1, start=0):
        panadd(self.x, start, sound, gain)
        return self

    def foley(self, name, gain, pitch=0, start=0, d=1, reverse=False, lo=51, hi=12600):
        s = filtered(sample(name, pitch)[: samples_at(d)].mean(axis=1), lo, hi)
        s = fade(s, 0.001, min(d * 0.3, 0.19))
        return self.mix(s[::-1] if reverse else s, gain, start)

    def chime(self, notes, gain=0.6, factor=0.08, d=1.6, start=0):
        for i, n in enumerate(notes):
            self.mix(pitched("harp", n)[: samples_at(d)], gain, start + factor * i)
            self.mix(bell(d, freq(n + 12), True), gain * 0.4, start + factor * i + 0.005)
        return self

    def thump(self, d, f1, f2, w, gain, at=0):
        t = clock(d)
        phase = TAU * (t * f2 + (f1 - f2) * w * (1 - np.exp(-t / w)))
        y = (np.sin(phase) + 0.24 * np.sin(phase * 2 + 0.14) + 0.12 * np.sin(phase * 3)) * np.exp(
            -t * 5 / d
        )
        return self.mix((0.223 * y * ramp(t, 0.002, d * 0.17)).astype(F), gain, at)

    def gliss(self, d, a, b, gain, at=0, harmonic=2.021, mod=0.43, attack=0.008):
        t = clock(d)
        f = a * ((b / a) ** (t / d) ** 0.72)
        phase = TAU * np.cumsum(f) / SR
        y = np.sin(phase + mod * np.sin(phase * harmonic) * np.exp(-t * 7 / d)) * np.exp(-t * 3.14 / d)
        y += 0.247 * np.sin(phase * 1.007 - 0.45) * np.exp(-t * 4 / d)
        return self.mix((0.134 * y * ramp(t, attack, d * 0.18)).astype(F), gain, at)

    def air(self, d, lo, hi, gain, at=0, attack=0.02, fall=2.0, texture=0):
        t = clock(d)
        y = rain(t, lo, hi, self.rng)
        if texture:
            y *= 0.31 + 0.87 * abs(rain(t, 6, texture, self.rng))
        s = y * np.exp(-fall * np.maximum(0, t - attack) / d) * ramp(t, attack, d * 0.38)
        return self.mix((0.082 * s).astype(F), gain, at)

    def cascade(self, at, d, num, base, level):
        for j in range(num):
            start = at + self.rng.random() ** 1.23 * d
            n = self.rng.choice([0, 7, 10, 12, 15, 17, 24])
            f = freq(base + n) * self.rng.uniform(0.989, 1.011)
            self.gliss(0.196, f, f * 0.979, level, start, mod=1.1)
            self.air(0.039, 3100, 8172, 0.58 * level, start, 0.002, 3)
        return self

    def export(self, peak=0.158, wet=0.24, hall=1.8, tail=0.13):
        s = filtered(self.x, 48, 12560)
        if wet:
            s += reverberate(s, hall, wet)
        # Short busy sounds have a tighter crest limit than the full bell.
        s = fade(s, 0.0016, min(tail, len(s) / SR * 0.29))
        norm = peak / volume(s, 0.085)
        return (0.873 * np.tanh(s * norm / 0.873)).astype(F)


def bank():
    sounds = OrderedDict()
    rng = np.random.default_rng(3610)

    def new(d):
        return Effect(d, rng.integers(0, 256000))

    sounds["hover"] = (
        new(0.18)
        .foley("shimmer", 0.45, -2, d=0.14)
        .air(0.059, 700, 3521, 0.39, attack=0.003)
        .thump(0.069, 769, 372, 0.012, 0.58)
        .export(0.061, 0.12)
    )
    sounds["click"] = (
        new(0.39)
        .foley("rim", 0.48, -12, d=0.31)
        .foley("shimmer", 0.266, -11, 0.004)
        .thump(0.118, 387, 95, 0.01, 0.73)
        .chime([62], 0.66)
        .export(0.123)
    )
    sounds["page"] = (
        new(0.545)
        .air(0.251, 460, 5390, 1.06, 0.016, 0.066, 1.5, 35)
        .foley("scrape", 0.38, -8, d=0.27)
        .thump(0.17, 293, 98, 0.02, 0.41, 0.092)
        .export(0.108)
    )
    sounds["swap"] = (
        new(0.403)
        .air(0.21, 585, 4869, 0.96, attack=0.093)
        .foley("rim", 0.57, -7, 0.082)
        .gliss(0.2, 389, 615, 0.5, 0.06)
        .foley("shimmer", 0.32, -4, 0.101)
        .export(0.142)
    )
    sounds["coin"] = (
        new(0.335)
        .foley("shimmer", 0.67, 4, d=0.31)
        .gliss(0.149, 1193, 1174, 0.68)
        .gliss(0.193, 1760, 1748, 0.43, 0.039)
        .export(0.081, 0.143)
    )
    sounds["step"] = (
        new(0.253)
        .foley("taiko2", 0.38, 6, d=0.19, lo=103)
        .air(0.109, 548, 3469, 1.05, attack=0.012, texture=164)
        .air(0.147, 1407, 7168, 0.73, 0.04, 0.016, 3, 207)
        .foley("shimmer", 0.094, -8, 0.04, 0.21)
        .export(0.088, 0.165)
    )
    # Distinct spell signatures. They alternate in play at up to 10 casts/second.
    sounds["cast0"] = (
        new(0.278)
        .thump(0.088, 521, 127, 0.011, 1.25)
        .air(0.109, 2350, 7832, 1.13, attack=0.003)
        .gliss(0.138, 1521, 412, 0.68, mod=0.68)
        .air(0.147, 928, 6893, 0.62, 0.03, 0.025)
        .foley("shimmer", 0.27, -3, d=0.153)
        .export(0.104, 0.135)
    )
    sounds["cast1"] = (
        new(0.711)
        .thump(0.416, 293, 54, 0.016, 1.69)
        .foley("drum3", 0.82, 5, lo=71)
        .air(0.43, 143, 4712, 1.26, attack=0.044, texture=84)
        .air(0.342, 1370, 6757, 0.54, 0.069, 0.13)
        .gliss(0.281, 327, 85, 0.62, mod=1.63)
        .export(0.174, 0.207)
    )
    sounds["cast2"] = (
        new(0.489)
        .air(0.09, 1980, 11021, 1.42, attack=0.002, texture=588)
        .air(0.26, 323, 4891, 1.14, 0.004, 0.013, 4, 970)
        .gliss(0.143, 1120, 175, 0.65, mod=3.89)
        .thump(0.132, 246, 79, 0.03, 1.1)
        .foley("anvil", 0.23, -17, d=0.267)
        .gliss(0.183, 1481, 184, 0.261, 0.06, mod=7.81)
        .export(0.132, 0.24)
    )
    sounds["cast3"] = (
        new(0.564)
        .air(0.3, 676, 10139, 1.08, attack=0.044, texture=82)
        .foley("rim", 0.57, -7, 0.026)
        .thump(0.206, 347, 124, 0.015, 1.1)
        .cascade(0.001, 0.051, 7, 71, 0.22)
        .gliss(0.256, 249, 687, 0.303, mod=1.25)
        .export(0.143, 0.28)
    )
    sounds["cast4"] = (
        new(0.633)
        .air(0.373, 981, 6523, 1.14, attack=0.043)
        .gliss(0.277, 434, 764, 0.521, mod=0.72)
        .gliss(0.324, 678, 268, 0.47, 0.015, harmonic=1.5)
        .foley("scrape", 0.43, -9, d=0.4)
        .thump(0.22, 426, 98, 0.031, 0.85)
        .cascade(0.04, 0.2, 5, 69, 0.154)
        .export(0.127, 0.33)
    )
    sounds["cast5"] = (
        new(0.972)
        .gliss(0.724, 332, 47, 0.96, mod=2.23, attack=0.043)
        .thump(0.391, 185, 52, 0.052, 0.93)
        .air(0.584, 219, 1852, 1.26, attack=0.079, texture=42)
        .foley("gong", 0.61, -12, d=0.63)
        .gliss(0.52, 626, 131, 0.21, 0.02, harmonic=0.611, mod=2.87)
        .export(0.19, 0.412)
    )
    sounds["dash"] = (
        new(0.557)
        .air(0.289, 177, 3476, 1.57, attack=0.051)
        .air(0.36, 1273, 7738, 0.64, 0.057, 0.079)
        .thump(0.262, 392, 73, 0.031, 1.194)
        .foley("scrape", 0.411, -15, d=0.317, reverse=True)
        .gliss(0.239, 635, 197, 0.31, 0.01)
        .export(0.148, 0.317)
    )
    sounds["rush"] = (
        new(0.753)
        .air(0.525, 75, 1539, 1.34, attack=0.164, texture=54)
        .thump(0.372, 312, 57, 0.031, 1.42, 0.135)
        .foley("taiko", 0.63, -5, 0.15)
        .gliss(0.253, 298, 46, 0.69, 0.069, mod=3.11)
        .export(0.18)
    )
    sounds["hit"] = (
        new(0.207)
        .foley("taiko", 0.78, 10, d=0.15)
        .air(0.079, 1699, 7206, 0.79, attack=0.002, texture=182)
        .thump(0.098, 435, 163, 0.012, 0.93)
        .export(0.082, 0.13)
    )
    sounds["tick"] = (
        new(0.241)
        .foley("anvil", 0.41, -6, d=0.186)
        .air(0.057, 790, 3276, 0.46, attack=0.002)
        .export(0.064, 0.08)
    )
    sounds["kill"] = (
        new(0.53)
        .foley("drum2", 0.91, 8, d=0.406)
        .thump(0.193, 376, 66, 0.013, 1.24)
        .air(0.214, 423, 4459, 0.86, attack=0.018, texture=134)
        .air(0.318, 2590, 8767, 0.61, 0.015, 0.024, 1.71, 162)
        .foley("shimmer", 0.26, -19, d=0.399)
        .export(0.141, 0.233)
    )
    sounds["pot"] = (
        new(0.72)
        .foley("taiko", 0.66, 7, d=0.24)
        .foley("rim", 0.81, -8, 0.02, 0.37)
        .cascade(0.013, 0.314, 17, 67, 0.24)
        .air(0.314, 592, 6170, 1.16, 0.017, 0.014, 3.3, 152)
        .export(0.142, 0.18)
    )
    sounds["ouch"] = (
        new(0.784)
        .foley("rim", 0.94, -12, d=0.493)
        .foley("taiko2", 1.17, -7, 0.004)
        .thump(0.433, 296, 51, 0.029, 1.43)
        .foley("anvil", 0.44, -19, 0, 0.514)
        .air(0.447, 512, 4343, 1.1, 0.032, 0.083, 3.3, 89)
        .gliss(0.512, 237, 74, 0.93, mod=2.7)
        .export(0.206, 0.28)
    )
    sounds["shield"] = (
        new(0.68)
        .foley("rim", 1, -10, d=0.346)
        .foley("anvil", 0.52, -15, d=0.469)
        .thump(0.211, 235, 91, 0.017, 1.22)
        .air(0.249, 476, 6732, 1.26, attack=0.008, texture=427)
        .cascade(0.012, 0.1, 10, 68, 0.251)
        .gliss(0.326, 467, 192, 0.52, 0.014)
        .export(0.17, 0.28)
    )
    sounds["ward"] = (
        new(0.641)
        .chime([74, 81], 0.56, d=0.541)
        .air(0.247, 1729, 7829, 0.91, attack=0.099)
        .cascade(0.141, 0.158, 5, 74, 0.163)
        .export(0.092, 0.32)
    )
    sounds["heal"] = (
        new(1.083)
        .chime([65, 69, 77], 0.97, 0.074)
        .air(0.63, 786, 5798, 0.39, attack=0.216)
        .export(0.148, 0.346)
    )
    sounds["charge"] = (
        new(1.212)
        .mix(bell(1.12, freq(74), True), 0.73, 0.084)
        .air(0.41, 741, 7164, 0.42, attack=0.112)
        .chime([62, 69], 1.07, 0.093)
        .export(0.127, 0.381)
    )
    sounds["bell"] = (
        new(3.617)
        .mix(bell(3.52, freq(62)), 1.247)
        .mix(bell(3.57, freq(50)), 1.176, 0.011)
        .foley("anvil", 0.52, -12, d=0.58)
        .foley("drum3", 1.14, -4, d=1.31)
        .thump(0.68, 267, 48, 0.017, 1.61)
        .air(0.759, 124, 3760, 1.13, attack=0.054)
        .air(1.067, 491, 11659, 0.47, 0.05, 0.13)
        .cascade(0.087, 0.444, 15, 74, 0.115)
        .export(0.238, 0.48, 3.35, 0.53)
    )
    sounds["spawn"] = (
        new(0.726)
        .air(0.348, 126, 2381, 1.36, attack=0.164, texture=36)
        .gliss(0.3, 91, 247, 0.696, mod=2.48)
        .thump(0.249, 245, 76, 0.012, 1.13, 0.164)
        .foley("scrape", 0.58, -17, 0.04, 0.44)
        .export(0.118, 0.31)
    )
    sounds["hostile"] = (
        new(0.369)
        .air(0.21, 533, 4204, 0.87, attack=0.026, texture=177)
        .gliss(0.148, 327, 101, 0.644, harmonic=0.763, mod=3.13)
        .foley("tenor2", 0.52, 6, 0, 0.2)
        .export(0.103, 0.13)
    )
    sounds["warn"] = (
        new(0.542)
        .gliss(0.281, 243, 341, 0.89, harmonic=1.407, mod=0.56, attack=0.043)
        .foley("scrape", 0.437, -13, 0, 0.287, True)
        .export(0.083, 0.19)
    )
    sounds["warning"] = (
        new(0.612)
        .air(0.48, 423, 3146, 0.96, attack=0.252)
        .foley("anvil", 0.42, -14, d=0.42, reverse=True)
        .gliss(0.451, 343, 581, 0.63, mod=1.06, attack=0.127)
        .gliss(0.42, 538, 852, 0.37, 0.031, mod=0.39, attack=0.119)
        .export(0.119, 0.262)
    )
    sounds["beam"] = (
        new(0.762)
        .gliss(0.41, 844, 93, 0.75, mod=5.12)
        .air(0.401, 1291, 10268, 1.35, attack=0.015, texture=249)
        .air(0.457, 219, 2717, 1.41, attack=0.059, texture=218)
        .thump(0.295, 288, 83, 0.016, 1.43)
        .foley("scrape", 0.41, -9, d=0.485)
        .export(0.173, 0.283)
    )
    sounds["boom"] = (
        new(1.125)
        .foley("drum", 1.14, 5, d=0.935)
        .foley("taiko2", 0.97, -6, d=0.829)
        .thump(0.59, 223, 48, 0.029, 1.72)
        .air(0.543, 101, 2637, 1.31, attack=0.027, texture=82)
        .air(0.459, 1737, 10056, 0.72, attack=0.008, texture=42)
        .export(0.187, 0.28)
    )
    sounds["arc"] = (
        new(0.297)
        .air(0.14, 3280, 10564, 1.32, attack=0.005, texture=711)
        .air(0.152, 162, 4100, 0.71, attack=0.02, texture=510)
        .gliss(0.116, 1413, 93, 0.58, mod=7.14)
        .export(0.084, 0.2)
    )
    sounds["field"] = (
        new(0.784)
        .gliss(0.631, 181, 91, 1.1, mod=2.63, attack=0.093)
        .air(0.623, 130, 1723, 1.27, attack=0.182, texture=27)
        .foley("tam", 0.6, -17, 0.04, 0.52, True)
        .export(0.113, 0.28)
    )
    sounds["roar"] = (
        new(2.618)
        .foley("gong", 1.24, -13, d=2.227)
        .foley("drum", 1.43, 3, 0.042, 1.726)
        .mix(pitched("brass", 38)[: samples_at(1.535)], 0.87)
        .air(1.831, 67, 1386, 1.19, attack=0.247, texture=38)
        .gliss(1.394, 114, 46, 0.87, harmonic=1.112, mod=5.21, attack=0.136)
        .thump(0.71, 164, 49, 0.06, 1.68)
        .export(0.192, 0.378, 3.194, 0.554)
    )
    sounds["collapse"] = (
        new(3.31)
        .foley("drum", 1.286, 4, d=1.71)
        .foley("gong", 0.987, -7, d=2.74)
        .foley("crash", 0.49, -13, 0.079, 2.56)
        .thump(0.921, 248, 35, 0.061, 1.64)
        .air(1.684, 73, 3476, 1.52, attack=0.066, texture=129)
        .air(1.96, 518, 7616, 0.71, 0.096, 0.103, 2.49, 53)
        .cascade(0.111, 1.186, 20, 62, 0.15)
        .export(0.236, 0.435, 3.35, 0.58)
    )
    sounds["take"] = (
        new(1.754)
        .chime([50, 57, 65, 72, 76], 0.743, 0.059)
        .foley("tree", 0.21, -12, 0.048, 1.31)
        .foley("taiko2", 0.45, -3)
        .air(0.8, 439, 4539, 0.51, attack=0.191)
        .export(0.168, 0.51)
    )
    sounds["gate"] = (
        new(2.13)
        .foley("gong", 0.87, -7, d=1.75)
        .air(1.28, 117, 2953, 1.14, attack=0.23)
        .mix(bell(1.77, freq(50), True), 1.03, 0.063)
        .foley("drum2", 0.84, -3, 0.24, 1.04)
        .export(0.158, 0.46, 2.81, 0.41)
    )
    for key, chord, d, peak in [
        ("clear", [50, 57, 62, 65, 69, 74], 2.486, 0.154),
        ("miracle", [50, 57, 64, 69, 73, 76], 2.88, 0.197),
        ("defeat", [50, 45, 41, 40, 38], 4.3, 0.179),
        ("victory", [38, 45, 50, 57, 62, 66, 69, 76, 81], 5.82, 0.197),
    ]:
        win = key == "victory"
        defeat = key == "defeat"
        q = new(d).chime(chord, 0.86, 0.235 if defeat else 0.12 if win else 0.071, d * 0.792)
        q.mix(bell(d * 0.929, freq(38 if defeat else 50), True), 0.81 if defeat else 0.597)
        if win or defeat:
            for i, n in enumerate(([38, 45, 50, 53] if defeat else [38, 45, 50, 57, 62, 66, 69])):
                q.mix(
                    fade(pitched("soft" if n < 56 else "va", n)[: samples_at(d * 0.81)], 0.37, 1.54),
                    0.376 if defeat else 0.53,
                    0.095 * i,
                )
            q.foley("cym" if win else "tam", 0.426, -7 if win else -16, 0.33, d * 0.714)
        else:
            q.air(0.79, 353, 6317, 0.398, attack=0.236)
        sounds[key] = q.export(peak, 0.5, 3.45, d * 0.26)
    return sounds


def assemble():
    clips = bank()
    sheet = {}
    gap = np.zeros(samples_at(0.124), dtype=F)
    packed = [gap]
    offset = len(gap)
    for key, x in clips.items():
        sheet[key] = [round(offset / SR, 6), round(len(x) / SR, 6)]
        packed.extend([x, gap])
        offset += len(x) + len(gap)
    print("Rendering", len(clips), "cues /", round(offset / SR, 2), "seconds")
    write("effects", np.concatenate(packed), "160k")
    path = ROOT / "src/soundmap.js"
    data = ",\n".join("  " + k + ": " + json.dumps(v) for k, v in sheet.items())
    path.write_text(
        "// Generated by art/audio/effects.py. Start and length are in seconds.\nexport const sounds = {\n"
        + data
        + "\n};\n"
    )


if __name__ == "__main__":
    assemble()
