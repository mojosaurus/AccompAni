import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

const src = fs.readFileSync(new URL("../static/notation.js", import.meta.url), "utf8");
const context = { window: {}, globalThis: {} };
context.globalThis = context;
vm.createContext(context);
vm.runInContext(src, context);
const N = context.window.AccompAniNotation || context.AccompAniNotation;

const second = N.parseNotationLine("SR  GM  PD  NṠ  | ṠN  DP  | MG  RS  ||", 0, 2);
assert.equal(second.beats, 8);
assert.equal(second.flatNotes.length, 16);
assert.equal(second.flatNotes[0].subdivisions, 2);

const third = N.parseNotationLine("SRGM  PDNṠ  ṠNDP  MGRS  | SRGM  PDNṠ  | ṠNDP  MGRS  ||", 0, 1);
assert.equal(third.beats, 8);
assert.equal(third.flatNotes.length, 32);

const mandra = N.tokenizeGroup(".P");
assert.equal(mandra[0].oct, -1);
assert.equal(mandra[0].base, "P");

const n2 = N.tokenizeGroup("N₂");
assert.equal(n2[0].base, "N2");

const ratios = { S: 1, R: 9 / 8, G: 5 / 4, M: 4 / 3, P: 3 / 2, D: 5 / 3, N: 15 / 8, N2: 9 / 5 };
assert.equal(N.frequencyForSwara({ base: "S", oct: -1, swara: ".S" }, ratios, 440), 220);
assert.equal(N.frequencyForSwara({ base: "S", oct: 1, swara: "Ṡ" }, ratios, 440), 880);
assert.equal(N.frequencyForSwara({ base: "N2", oct: 0, swara: "N₂" }, ratios, 300), 540);
assert.equal(N.frequencyForSwara({ base: "D", oct: 0, swara: "D" }, ratios, 300), 500);
assert.equal(N.frequencyForSwara({ base: "N", oct: -1, swara: ".N" }, ratios, 440), 412.5);

const rupaka = N.parseNotationLine("S  R  | S  R  G  M  ||", 0, 1);
assert.equal(rupaka.beats, 6);

const twoCycles = N.parseNotationLine("S  R  G  M  | P  D  N  Ṡ  ||", 0, 1);
assert.equal(twoCycles.beats, 8);
assert.equal(twoCycles.angas.length, 2);

const dhruva = N.parseNotationLine("S  R  G  M  | G  R  | S  R  G  R  | S  R  G  M  ||", 0, 1);
assert.equal(dhruva.beats, 14);

console.log("notation tests passed");
