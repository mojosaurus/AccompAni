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

const rupaka = N.parseNotationLine("S  R  | S  R  G  M  ||", 0, 1);
assert.equal(rupaka.beats, 6);

const jhampa = N.parseNotationLine("S  R  G  S  R  S  R  | G  | M  ,  ||", 0, 1);
assert.equal(jhampa.beats, 10);
assert.equal(jhampa.angas.length, 3);

const dhruva = N.parseNotationLine("S  R  G  M  | G  R  | S  R  G  R  | S  R  G  M  ||", 0, 1);
assert.equal(dhruva.beats, 14);
assert.equal(dhruva.angas.length, 4);

const ata = N.parseNotationLine("S  R  G  ,  M  | P  ,  D  N  Ṡ  | N  D  | P  ,  ||", 0, 1);
assert.equal(ata.beats, 14);

const sankirna = N.parseNotationLine("S  R  G  M  P  D  N  Ṡ  ,  ||", 0, 1);
assert.equal(sankirna.beats, 9);

const chapu = N.parseNotationLine("S  R  G  | M  P  D  P  ||", 0, 1);
assert.equal(chapu.beats, 7);

const yati = N.parseNotationLine("S  R  G  ||", 0, 12);
assert.equal(yati.beats, 3);
assert.equal(yati.angas.length, 1);

const mixed = N.parseNotationLine("ṠN  DP  MG  RS  | .N.D  .P.D  | .NS  RG  ||", 0, 1);
assert.equal(mixed.beats, 8);
assert.equal(mixed.flatNotes[0].subdivisions, 2);
assert.equal(N.tokenizeGroup(".P.D.NS").map((n) => n.raw).join(" "), ".P .D .N S");
assert.equal(N.tokenizeGroup("DNṠṘ")[3].raw, "Ṙ");
assert.equal(N.tokenizeGroup("Ṗ")[0].base, "P");
assert.equal(N.tokenizeGroup("Ṗ")[0].oct, 1);
assert.equal(N.frequencyForSwara({ base: "P", oct: 1, swara: "Ṗ" }, ratios, 440), 1320);

const spanning = N.parseNotationLine("(S  R  ,  ,)  | (S  ,  | R  S)  ||", 0, 1);
assert.equal(spanning.beats, 8);
assert.equal(spanning.flatNotes.filter((n) => n.isSlurred).length, 8);
const midSlur = N.parseNotationLine("(S  R  G)  (M  | P  ,)  | (D  N)  ||", 0, 1);
assert.equal(midSlur.beats, 8);
assert.ok(midSlur.flatNotes[3].isSlurred);
assert.ok(midSlur.flatNotes[4].isSlurred);

console.log("notation tests passed");
