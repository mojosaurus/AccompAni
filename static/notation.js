(function (root) {
    const TARA = { "Ṡ": "S", "Ṙ": "R", "Ġ": "G", "Ṁ": "M", "Ṗ": "P", "Ḋ": "D", "Ṅ": "N" };
    const BASE_FROM_TARA = TARA;

    function nfc(text) {
        return String(text || "").normalize("NFC");
    }

    function tokenizeGroup(group) {
        const cleaned = nfc(group).replace(/[()]/g, "");
        const out = [];
        for (let i = 0; i < cleaned.length; ) {
            if (cleaned[i] === ",") {
                out.push({ raw: ",", swara: ",", isKarvai: true, oct: 0, base: "" });
                i += 1;
                continue;
            }
            let oct = 0;
            let raw = "";
            if (cleaned[i] === ".") {
                oct = -1;
                raw += ".";
                i += 1;
            }
            const ch = cleaned[i++];
            raw += ch;
            let base = ch;
            if (BASE_FROM_TARA[ch]) {
                base = BASE_FROM_TARA[ch];
                oct = 1;
            }
            if (cleaned[i] === "₂" || cleaned[i] === "2") {
                raw += cleaned[i++];
                base = base + "2";
            }
            out.push({ raw: raw, swara: raw, isKarvai: false, oct: oct, base: base });
        }
        return out;
    }

    function parseNotationLine(rawLine, lineIdx, totalLines) {
        const isDoubleBar = rawLine.endsWith("||");
        const cleanLine = rawLine.replace(/\|\|$/, "").replace(/\|$/, "").trim();
        const angaStrings = cleanLine.split("|");

        let inSlur = false;
        let currentStrokeId = -1;
        let flatIndex = 0;
        let aksharaIndex = 0;

        const angas = [];
        const flatNotes = [];
        const strokeGroups = [];

        for (const angaStr of angaStrings) {
            const rawTokens = angaStr.trim().split(/\s+/).filter(Boolean);
            const parsedAngaTokens = [];

            for (const tok of rawTokens) {
                const startsSlur = tok.startsWith("(");
                const endsSlur = tok.endsWith(")");
                const groupNotes = tokenizeGroup(tok);
                const subdivisions = Math.max(1, groupNotes.length);

                groupNotes.forEach((parsed, subIdx) => {
                    const isKarvai = parsed.isKarvai;
                    let startsNewStroke = false;
                    if (startsSlur && subIdx === 0) {
                        inSlur = true;
                        startsNewStroke = true;
                    } else if (inSlur) {
                        startsNewStroke = false;
                    } else if (isKarvai && currentStrokeId >= 0) {
                        startsNewStroke = false;
                    } else if (subIdx > 0) {
                        startsNewStroke = false;
                    } else {
                        startsNewStroke = true;
                    }

                    if (startsNewStroke) {
                        currentStrokeId += 1;
                        strokeGroups.push({
                            strokeId: currentStrokeId,
                            startIdx: flatIndex,
                            endIdx: flatIndex,
                            durationBeats: 1 / subdivisions,
                            isSlurred: inSlur,
                            bowDir: currentStrokeId % 2 === 0 ? "\u2293" : "\u2228",
                        });
                    } else if (strokeGroups.length) {
                        const activeGroup = strokeGroups[strokeGroups.length - 1];
                        activeGroup.endIdx = flatIndex;
                        activeGroup.durationBeats = (flatIndex - activeGroup.startIdx + 1) / subdivisions;
                        if (inSlur) activeGroup.isSlurred = true;
                    }

                    const activeGroup = strokeGroups[strokeGroups.length - 1];
                    const noteObj = {
                        swara: parsed.swara,
                        raw: parsed.raw,
                        base: parsed.base,
                        oct: parsed.oct,
                        flatIndex: flatIndex,
                        aksharaIndex: aksharaIndex,
                        subdivisions: subdivisions,
                        strokeId: currentStrokeId,
                        startsStroke: startsNewStroke,
                        isSlurred: activeGroup ? activeGroup.isSlurred : false,
                        isKarvai: isKarvai,
                        bowDir: activeGroup ? activeGroup.bowDir : "\u2293",
                    };
                    parsedAngaTokens.push(noteObj);
                    flatNotes.push(noteObj);
                    flatIndex += 1;
                });

                aksharaIndex += 1;
                if (endsSlur) inSlur = false;
            }
            angas.push(parsedAngaTokens);
        }

        return {
            lineNumber: lineIdx + 1,
            direction: lineIdx < Math.ceil(totalLines / 2) ? "Asc" : "Desc",
            angas: angas,
            flatNotes: flatNotes,
            strokeGroups: strokeGroups,
            beats: aksharaIndex,
            closingBar: isDoubleBar ? "||" : "|",
        };
    }

    function frequencyForSwara(noteObj, ratios, baseFreq) {
        if (!noteObj || noteObj.isKarvai || noteObj.swara === ",") return null;
        const key = noteObj.base === "N2" ? "N2" : noteObj.base;
        const ratio = ratios[key] || ratios[noteObj.swara];
        if (!ratio) return null;
        const oct = typeof noteObj.oct === "number" ? noteObj.oct : 0;
        return baseFreq * ratio * Math.pow(2, oct);
    }

    const api = {
        tokenizeGroup: tokenizeGroup,
        parseNotationLine: parseNotationLine,
        frequencyForSwara: frequencyForSwara,
    };
    root.AccompAniNotation = api;
    if (typeof globalThis !== "undefined") globalThis.AccompAniNotation = api;
})(typeof window !== "undefined" ? window : globalThis);
