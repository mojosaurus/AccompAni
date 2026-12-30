(() => {
    // Switch iOS Safari audio session from "ambient" (muted by ringer switch) to "playback"
    function enablePlaybackAudioSession() {
        try {
            if (typeof navigator !== "undefined" && navigator.audioSession) {
                navigator.audioSession.type = "playback";
            }
        } catch (_) { }
    }
    enablePlaybackAudioSession();

    // Valid 100-sample silent PCM WAV data URI to open the iOS Media audio route on tap
    const SILENT_WAV_DATA_URI =
        "data:audio/wav;base64,UklGRuwAAABXQVZFZm10IBAAAAABAAEAIlYAAESsAAACABAAZGF0YcgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==";

    const LEVEL_TILES = [
        { levelNum: 0, title: "Open Strings & Bow Basics", desc: "Karvai, four-string crossing, and first-position placement.", tileClass: "tile-teal" },
        { levelNum: 1, title: "Sarali Varisai", desc: "The 14 standard Sarali Varisai in Mayamalavagowla.", tileClass: "tile-cobalt" },
        { levelNum: 2, title: "Janta Varisai", desc: "Doubled-note sphuritam drills, including karvai variants.", tileClass: "tile-emerald" },
        { levelNum: 3, title: "Sthayi Extensions", desc: "Mandra and melsthayi work on Sa–Pa–Sa–Pa.", tileClass: "tile-purple" },
        { levelNum: 4, title: "Dhatu Varisai", desc: "Skips, zigzags, and string-crossing pivots.", tileClass: "tile-orange" },
        { levelNum: 5, title: "Sapta Tala Alankarams", desc: "Eka, Rupaka, Triputa, and Matya alankarams.", tileClass: "tile-teal" },
        { levelNum: 6, title: "Janya Ragas", desc: "Mohanam, Hamsadhwani, Malahari, and Bilahari.", tileClass: "tile-cobalt" },
        { levelNum: 7, title: "Gamaka & Phrasing", desc: "Jaru, kampita, and slurred sanchara.", tileClass: "tile-emerald" },
        { levelNum: 8, title: "Speed Building", desc: "Tri-kala ladders and agility drills.", tileClass: "tile-purple" },
        { levelNum: 9, title: "Supplementary Practice", desc: "Earlier generated motifs, ceilings, bowing, and skip drills.", tileClass: "tile-orange", tag: "SUPPLEMENTARY" },
    ];

    // 12 Chromatic Shrutis (C4..B4 for swaras; Tambura drones one octave lower C3..B3)
    const SHRUTI_NOTES = [
        { name: "C", freq4: 261.63 },
        { name: "C#", freq4: 277.18 },
        { name: "D", freq4: 293.66 },
        { name: "D#", freq4: 311.13 },
        { name: "E", freq4: 329.63 }, // Default (3 Katta)
        { name: "F", freq4: 349.23 },
        { name: "F#", freq4: 369.99 },
        { name: "G", freq4: 392.00 },
        { name: "G#", freq4: 415.30 },
        { name: "A", freq4: 440.00 },
        { name: "A#", freq4: 466.16 },
        { name: "B", freq4: 493.88 },
    ];

    const DOWN_BOW = "\u2293";
    const UP_BOW = "\u2228";

    const RAGA_CONFIG = {
        mayamalavagowla: {
            name: "Mayamalavagowla",
            ratios: { S: 1.0, R: 16 / 15, G: 5 / 4, M: 4 / 3, P: 3 / 2, D: 8 / 5, N: 15 / 8 },
        },
        shankarabharanam: {
            name: "Shankarabharanam",
            ratios: { S: 1.0, R: 9 / 8, G: 5 / 4, M: 4 / 3, P: 3 / 2, D: 5 / 3, N: 15 / 8 },
        },
        mohanam: {
            name: "Mohanam",
            ratios: { S: 1.0, R: 9 / 8, G: 5 / 4, P: 3 / 2, D: 5 / 3 },
        },
        hamsadhwani: {
            name: "Hamsadhwani",
            ratios: { S: 1.0, R: 9 / 8, G: 5 / 4, P: 3 / 2, N: 15 / 8 },
        },
        malahari: {
            name: "Malahari",
            ratios: { S: 1.0, R: 16 / 15, G: 5 / 4, M: 4 / 3, P: 3 / 2, D: 8 / 5 },
        },
        bilahari: {
            name: "Bilahari",
            ratios: { S: 1.0, R: 9 / 8, G: 5 / 4, M: 4 / 3, P: 3 / 2, D: 5 / 3, N: 15 / 8, N2: 9 / 5 },
        },
    };

    const COUNTDOWN_SECONDS = 5;
    const LOOP_RESET_GAP_MS = 1000;

    function siteAssetUrl(relativePath) {
        const path = window.location.pathname || "/";
        let base = path;
        if (path.endsWith(".html")) {
            base = path.replace(/[^/]+$/, "");
        } else if (!path.endsWith("/")) {
            base = path + "/";
        }
        return base + relativePath.replace(/^\//, "");
    }

    const state = {
        currentView: "home",
        previousView: "home",
        selectedLevel: "sarali",
        selectedRagam: "mayamalavagowla",
        homeRagaId: "",
        selectedModule: null,
        modules: [],
        catalog: null,
        catalogExercises: [],
        filters: { level: "", raga: "", focus: "", speed: "" },

        exercises: [],
        currentExerciseIdx: 0,
        lineIdx: 0,
        beatIdx: 0,
        isPlaying: false,
        isCountingDown: false,
        speedSec: 1.0,
        orderMode: "serial",
        autoAdvance: false,
        playalongMode: "single",
        masterLevelNum: null,
        randomPlayedIds: [],

        // Swara Audio State
        audioEnabled: true,
        swaraVolume: 75,
        swaraMasterGain: null,

        // Tambura State (Defaults: Shruti E, Pa, Volume 50)
        shrutiIndex: 4,
        baseFreq: 329.63,
        tamburaEnabled: true,
        tamburaRunning: false,
        tamburaDroneNote: "Pa",
        tamburaVolume: 50,
        tamburaStep: 0,
        tamburaTimerId: null,
        tamburaMasterGain: null,
        tamburaBed: null,

        // Timers & Web Audio Handles
        timerId: null,
        gapTimerId: null,
        countdownTimerId: null,
        scrollRafId: null,
        playbackAnchorTime: 0,
        stepCounter: 0,
        audioCtx: null,
        audioUnlocked: false,
        silentHtmlAudio: null,
        activeVoice: null,
        lastSustainedFreq: null,
    };

    // DOM References
    const appHeader = document.getElementById("appHeader");
    const spaViewport = document.getElementById("spaViewport");
    const backBtn = document.getElementById("backBtn");
    const homeBrandBtn = document.getElementById("homeBrandBtn");
    const aboutNavBtn = document.getElementById("aboutNavBtn");
    const breadcrumbNav = document.getElementById("breadcrumbNav");
    const modulesKicker = document.getElementById("modulesKicker");
    const modulesGrid = document.getElementById("modulesGrid");
    const readmeContent = document.getElementById("readmeContent");
    const levelGrid = document.getElementById("levelGrid");
    const catalogList = document.getElementById("catalogList");
    const catalogCount = document.getElementById("catalogCount");
    const catalogMasterBar = document.getElementById("catalogMasterBar");
    const openMasterListBtn = document.getElementById("openMasterListBtn");
    const catalogMasterHint = document.getElementById("catalogMasterHint");
    const filterLevel = document.getElementById("filterLevel");
    const filterRaga = document.getElementById("filterRaga");
    const filterFocus = document.getElementById("filterFocus");
    const filterSpeed = document.getElementById("filterSpeed");
    const methodList = document.getElementById("methodList");
    const ragaGrid = document.getElementById("ragaGrid");
    const exGuidance = document.getElementById("exGuidance");
    const openCatalogBtn = document.getElementById("openCatalogBtn");
    const openMethodBtn = document.getElementById("openMethodBtn");
    const openRagaBtn = document.getElementById("openRagaBtn");

    const playalongSidebar = document.getElementById("playalongSidebar");
    const mobilePlayBtn = document.getElementById("mobilePlayBtn");
    const toggleControlsBtn = document.getElementById("toggleControlsBtn");

    const exerciseSelect = document.getElementById("exerciseSelect");
    const prevBtn = document.getElementById("prevBtn");
    const nextBtn = document.getElementById("nextBtn");
    const speedGroup = document.getElementById("speedGroup");
    const orderGroup = document.getElementById("orderGroup");
    const autoAdvanceCheckbox = document.getElementById("autoAdvanceCheckbox");
    const mobileAutoAdvanceCheckbox = document.getElementById("mobileAutoAdvanceCheckbox");
    const audioToggleBtn = document.getElementById("audioToggleBtn");
    const swaraVolSlider = document.getElementById("swaraVolSlider");
    const swaraVolValue = document.getElementById("swaraVolValue");
    const playPauseBtn = document.getElementById("playPauseBtn");
    const restartBtn = document.getElementById("restartBtn");

    const tamburaToggleBtn = document.getElementById("tamburaToggleBtn");
    const shrutiSlider = document.getElementById("shrutiSlider");
    const shrutiValue = document.getElementById("shrutiValue");
    const tamburaVolSlider = document.getElementById("tamburaVolSlider");
    const tamburaVolValue = document.getElementById("tamburaVolValue");
    const tamburaRadios = document.querySelectorAll('input[name="tamburaNote"]');

    const exTitle = document.getElementById("exTitle");
    const exMotifBadge = document.getElementById("exMotifBadge");
    const exPatternBadge = document.getElementById("exPatternBadge");
    const exDescription = document.getElementById("exDescription");
    const lineProgress = document.getElementById("lineProgress");
    const beatProgress = document.getElementById("beatProgress");
    const exerciseProgress = document.getElementById("exerciseProgress");
    const exerciseProgressPill = document.getElementById("exerciseProgressPill");
    const playalongView = document.getElementById("view-playalong");
    const stageContainer = document.getElementById("stageContainer");
    const notationTrack = document.getElementById("notationTrack");

    const countdownOverlay = document.getElementById("countdownOverlay");
    const countdownNumber = document.getElementById("countdownNumber");
    const countdownSub = document.getElementById("countdownSub");

    function syncPlayButtons(label, modeClass) {
        [playPauseBtn, mobilePlayBtn].forEach((btn) => {
            if (!btn) return;
            btn.textContent = label;
            btn.classList.remove("playing", "counting");
            if (modeClass) btn.classList.add(modeClass);
        });
    }

    // ==========================================================================
    // 1. METRO SINGLE-PAGE ROUTER (Moves Header into Right Panel on Playalong)
    // ==========================================================================
    function navigateTo(viewName) {
        if (state.currentView === "playalong" && viewName !== "playalong") {
            stopAll();
        }

        if (viewName !== "about") {
            state.previousView = state.currentView;
        }

        if (viewName !== "playalong" && playalongSidebar) {
            playalongSidebar.classList.remove("controls-open");
            if (toggleControlsBtn) toggleControlsBtn.setAttribute("aria-expanded", "false");
        }

        if (appHeader) {
            if (viewName === "playalong" && playalongSidebar) {
                playalongSidebar.prepend(appHeader);
                appHeader.classList.add("in-sidebar");
            } else if (spaViewport && appHeader.parentElement !== document.body) {
                document.body.insertBefore(appHeader, spaViewport);
                appHeader.classList.remove("in-sidebar");
            }
        }

        const targetId = "view-" + viewName;
        const views = document.querySelectorAll(".metro-view");
        views.forEach((v) => {
            if (v.id === targetId) {
                v.classList.remove("exit-left");
                v.classList.add("active-view");
            } else {
                if (v.classList.contains("active-view")) {
                    v.classList.add("exit-left");
                }
                v.classList.remove("active-view");
            }
        });

        state.currentView = viewName;
        if (playalongView) playalongView.classList.toggle("master-mode", viewName === "playalong" && state.playalongMode === "master");
        if (aboutNavBtn) aboutNavBtn.classList.toggle("active", viewName === "about");
        if (backBtn) backBtn.classList.toggle("hidden", viewName === "home" && !state.homeRagaId);
        renderBreadcrumbs();

        if (viewName === "playalong") {
            window.setTimeout(drawAllBowingOverlays, 260);
        }
    }

    function handleBackNavigation() {
        if (state.currentView === "about") {
            navigateTo(state.previousView || "home");
        } else if (state.currentView === "playalong") {
            navigateTo("catalog");
        } else if (state.currentView === "home" && state.homeRagaId) {
            state.homeRagaId = "";
            renderLevelTiles();
            renderBreadcrumbs();
            if (backBtn) backBtn.classList.add("hidden");
        } else if (state.currentView !== "home") {
            navigateTo("home");
        }
    }

    function renderBreadcrumbs() {
        if (!breadcrumbNav) return;
        const items = [{ label: "Home", view: "home" }];
        if (state.currentView === "about") {
            items.push({ label: "About", view: null });
        } else if (state.currentView === "home" && state.homeRagaId) {
            const raga = ((state.catalog && state.catalog.ragas) || []).find((r) => r.id === state.homeRagaId);
            items.push({ label: raga ? raga.name : state.homeRagaId, view: null });
        } else if (state.currentView === "catalog") {
            items.push({ label: "Catalog", view: null });
        } else if (state.currentView === "method") {
            items.push({ label: "Speed Method", view: null });
        } else if (state.currentView === "ragas") {
            items.push({ label: "Raga Reference", view: null });
        } else if (state.currentView === "playalong") {
            items.push({ label: "Catalog", view: "catalog" });
            if (state.playalongMode === "master" && state.selectedModule) {
                items.push({ label: state.selectedModule.title + " Master List", view: null });
            } else if (state.selectedModule) {
                items.push({ label: state.selectedModule.title, view: null });
            }
        }

        breadcrumbNav.innerHTML = "";
        items.forEach((item, idx) => {
            if (idx > 0) {
                const sep = document.createElement("span");
                sep.className = "crumb-sep";
                sep.textContent = "/";
                breadcrumbNav.appendChild(sep);
            }
            if (item.view && idx < items.length - 1) {
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "crumb-item";
                btn.textContent = item.label;
                btn.addEventListener("click", () => navigateTo(item.view));
                breadcrumbNav.appendChild(btn);
            } else {
                const span = document.createElement("span");
                span.className = "crumb-current";
                span.textContent = item.label;
                breadcrumbNav.appendChild(span);
            }
        });
    }

    // ==========================================================================
    // 2. MANIFEST & README LOADER
    // ==========================================================================
    function ragaById(ragaId) {
        return ((state.catalog && state.catalog.ragas) || []).find((raga) => raga.id === ragaId) || null;
    }

    function levelMetaForRaga(ragaId, levelNum) {
        const fallback = LEVEL_TILES.find((level) => level.levelNum === levelNum) || {
            levelNum: levelNum,
            title: "Level " + levelNum,
            desc: "",
            tileClass: "tile-cobalt",
        };
        const raga = ragaById(ragaId);
        const override = ((raga && raga.levels) || []).find((level) => Number(level.levelNum) === Number(levelNum));
        if (!override) return fallback;
        return {
            levelNum: levelNum,
            title: override.title || fallback.title,
            desc: override.description || fallback.desc,
            tileClass: fallback.tileClass,
        };
    }

    function appendHomeTile(tileClass, tag, title, desc, footer, onClick, masterCount, onMaster) {
        const tile = document.createElement("button");
        tile.type = "button";
        tile.className = "metro-tile " + tileClass;
        tile.innerHTML =
            '<div class="tile-top"><span class="tile-tag">' + tag +
            '</span><span class="tile-arrow">→</span></div>' +
            '<div class="tile-body"><h2>' + title + "</h2><p class=\"tile-desc\">" + desc +
            "</p></div><div class=\"tile-footer\">" + footer + "</div>";
        tile.addEventListener("click", onClick);
        if (!onMaster) {
            levelGrid.appendChild(tile);
            return;
        }
        const wrap = document.createElement("div");
        wrap.className = "level-tile-wrap";
        const masterBtn = document.createElement("button");
        masterBtn.type = "button";
        masterBtn.className = "tile-master-btn " + tileClass;
        masterBtn.textContent = "Master list · Play all " + masterCount + " exercises";
        masterBtn.addEventListener("click", onMaster);
        wrap.appendChild(tile);
        wrap.appendChild(masterBtn);
        levelGrid.appendChild(wrap);
    }

    function renderLevelTiles() {
        if (!levelGrid) return;
        levelGrid.innerHTML = "";
        const homeHeading = document.getElementById("homeHeading");
        const homeLead = document.getElementById("homeLead");
        const tileClasses = ["tile-teal", "tile-cobalt", "tile-emerald", "tile-purple", "tile-orange"];

        if (!state.homeRagaId) {
            if (homeHeading) homeHeading.textContent = "Choose a Raga";
            if (homeLead) {
                homeLead.textContent = "Pick a raga to see its full graded progression. Empty levels stay hidden.";
            }
            const ragas = (state.catalog && state.catalog.ragas) || [];
            ragas.forEach((raga, idx) => {
                const count = state.catalogExercises.filter((ex) => !ex.supplementary && ex.ragaId === raga.id).length;
                appendHomeTile(
                    tileClasses[idx % tileClasses.length],
                    "RAGA",
                    raga.name,
                    raga.classification || "",
                    count + " Exercises →",
                    () => {
                        state.homeRagaId = raga.id;
                        renderLevelTiles();
                        renderBreadcrumbs();
                        if (backBtn) backBtn.classList.remove("hidden");
                    }
                );
            });
            const supplementary = LEVEL_TILES.find((level) => level.levelNum === 9);
            if (supplementary) {
                const count = state.catalogExercises.filter((ex) => Number(ex.levelNum) === 9).length;
                appendHomeTile(
                    supplementary.tileClass,
                    supplementary.tag || "SUPPLEMENTARY",
                    supplementary.title,
                    supplementary.desc,
                    count + " Exercises →",
                    () => {
                        state.filters.level = "9";
                        state.filters.raga = "";
                        if (filterLevel) filterLevel.value = "9";
                        if (filterRaga) filterRaga.value = "";
                        renderCatalog();
                        navigateTo("catalog");
                    },
                    count,
                    () => {
                        state.filters.raga = "";
                        if (filterRaga) filterRaga.value = "";
                        launchLevelMasterList(9);
                    }
                );
            }
            return;
        }

        const raga = ragaById(state.homeRagaId);
        if (homeHeading) homeHeading.textContent = (raga ? raga.name : state.homeRagaId) + " Progression";
        if (homeLead) homeLead.textContent = "Levels with no exercises for this raga are hidden.";
        const present = [];
        state.catalogExercises.forEach((ex) => {
            if (ex.supplementary || ex.ragaId !== state.homeRagaId) return;
            if (present.indexOf(Number(ex.levelNum)) === -1) present.push(Number(ex.levelNum));
        });
        present.sort((a, b) => a - b);
        present.forEach((levelNum) => {
            const level = levelMetaForRaga(state.homeRagaId, levelNum);
            const count = state.catalogExercises.filter((ex) =>
                !ex.supplementary && ex.ragaId === state.homeRagaId && Number(ex.levelNum) === levelNum
            ).length;
            appendHomeTile(
                level.tileClass,
                "LEVEL " + String(levelNum).padStart(2, "0"),
                level.title,
                level.desc,
                count + " Exercises →",
                () => {
                    state.filters.level = String(levelNum);
                    state.filters.raga = state.homeRagaId;
                    if (filterLevel) filterLevel.value = state.filters.level;
                    if (filterRaga) filterRaga.value = state.filters.raga;
                    renderCatalog();
                    navigateTo("catalog");
                },
                count,
                () => {
                    state.filters.level = String(levelNum);
                    state.filters.raga = state.homeRagaId;
                    if (filterLevel) filterLevel.value = state.filters.level;
                    if (filterRaga) filterRaga.value = state.filters.raga;
                    launchLevelMasterList(levelNum);
                }
            );
        });
    }

    function fillFilterOptions() {
        if (filterLevel) {
            filterLevel.innerHTML = '<option value="">All levels</option>' +
                LEVEL_TILES.map((l) => '<option value="' + l.levelNum + '">' + (l.levelNum === 9 ? "Supplementary Practice" : ("Level " + l.levelNum + " · " + l.title)) + "</option>").join("");
        }
        if (filterRaga) {
            const ragas = (state.catalog && state.catalog.ragas) || [];
            filterRaga.innerHTML = '<option value="">All ragas</option>' +
                ragas.map((r) => '<option value="' + r.id + '">' + r.name + "</option>").join("");
        }
    }

    function filteredCatalog() {
        return state.catalogExercises.filter((ex) => {
            if (state.filters.level !== "" && String(ex.levelNum) !== String(state.filters.level)) return false;
            if (state.filters.raga && ex.ragaId !== state.filters.raga) return false;
            if (state.filters.focus && ex.focus !== state.filters.focus) return false;
            if (state.filters.speed === "speed" && !ex.isSpeed) return false;
            if (state.filters.speed === "regular" && ex.isSpeed) return false;
            return true;
        });
    }

    function currentRagaFilter() {
        return state.filters.raga || "";
    }

    function levelTitle(levelNum) {
        const ragaId = currentRagaFilter();
        if (ragaId && Number(levelNum) !== 9) {
            return levelMetaForRaga(ragaId, Number(levelNum)).title;
        }
        const tile = LEVEL_TILES.find((level) => Number(level.levelNum) === Number(levelNum));
        return tile ? tile.title : ("Level " + levelNum);
    }

    function exercisesForLevel(levelNum) {
        const ragaId = currentRagaFilter();
        return state.catalogExercises.filter((ex) => {
            if (Number(ex.levelNum) !== Number(levelNum)) return false;
            if (ragaId && ex.ragaId !== ragaId) return false;
            return true;
        });
    }

    function openLevelCatalog(levelNum) {
        state.filters.level = String(levelNum);
        if (state.homeRagaId && Number(levelNum) !== 9) state.filters.raga = state.homeRagaId;
        if (filterLevel) filterLevel.value = state.filters.level;
        if (filterRaga) filterRaga.value = state.filters.raga;
        renderCatalog();
        navigateTo("catalog");
    }

    function renderCatalog() {
        if (!catalogList) return;
        const rows = filteredCatalog();
        const levelSelected = state.filters.level !== "";
        if (catalogMasterBar) catalogMasterBar.classList.toggle("hidden", !levelSelected);
        if (catalogMasterHint && levelSelected) {
            const levelCount = exercisesForLevel(state.filters.level).length;
            const raga = currentRagaFilter() ? ragaById(currentRagaFilter()) : null;
            catalogMasterHint.textContent =
                "Open one page with the notation of all " + levelCount + " exercises in " +
                (Number(state.filters.level) === 9 ? "Supplementary Practice" : levelTitle(state.filters.level)) +
                (raga ? " for " + raga.name : "") +
                ", then play them in order.";
        }
        if (catalogCount) catalogCount.textContent = rows.length + " exercise" + (rows.length === 1 ? "" : "s");
        catalogList.innerHTML = "";
        rows.forEach((ex) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "catalog-item";
            const raga = RAGA_CONFIG[ex.ragaId] ? RAGA_CONFIG[ex.ragaId].name : ex.ragaId;
            btn.innerHTML =
                "<strong>" + ex.title + "</strong>" +
                '<span class="catalog-meta">' + (ex.supplementary ? "Supplementary" : ("Level " + ex.levelNum)) + " · " + raga + " · " + ex.focus +
                (ex.isSpeed ? " · Speed drill" : "") +
                (ex.origin ? " · " + ex.origin : "") +
                (ex.source ? " · " + ex.source : "") +
                (ex.supplementary ? " · Supplementary" : "") + "</span>";
            btn.addEventListener("click", () => launchCatalogPlayalong(rows, ex.id));
            catalogList.appendChild(btn);
        });
    }

    function renderMethod() {
        if (!methodList) return;
        const steps = (state.catalog && state.catalog.speedBuildingMethod) || [];
        methodList.innerHTML = steps.map((step) => "<li>" + step + "</li>").join("");
    }

    function renderRagas() {
        if (!ragaGrid) return;
        const ragas = (state.catalog && state.catalog.ragas) || [];
        ragaGrid.innerHTML = ragas.map((r) =>
            '<article class="raga-card"><h2>' + r.name + "</h2><p>" + r.classification +
            "</p><p><strong>Arohanam:</strong> " + r.arohanam +
            "</p><p><strong>Avarohanam:</strong> " + r.avarohanam +
            "</p><p>" + r.violinFingeringSummary + "</p></article>"
        ).join("");
    }

    async function initApp() {
        renderBreadcrumbs();
        try {
            const res = await fetch(siteAssetUrl("output/catalog.json") + "?v=" + Date.now());
            if (res.ok) {
                state.catalog = await res.json();
                state.catalogExercises = state.catalog.exercises || [];
                state.modules = state.catalog.modules || [];
            }
        } catch (err) {
            console.warn("Could not load catalog:", err);
        }
        fillFilterOptions();
        renderLevelTiles();
        renderCatalog();
        renderMethod();
        renderRagas();
        loadReadmeMarkdown();
    }

    function renderModuleTiles(modules) {
        if (!modulesGrid) return;
        modulesGrid.innerHTML = "";
        modules.forEach((mod) => {
            const tile = document.createElement("button");
            tile.type = "button";
            tile.className = "metro-tile " + (mod.tileClass || "tile-cobalt");

            tile.innerHTML =
                '<div class="tile-top">' +
                '<span class="tile-tag">MODULE ' + mod.number + "</span>" +
                '<span class="tile-arrow">\u2192</span>' +
                "</div>" +
                '<div class="tile-body">' +
                "<h2>" + mod.title + "</h2>" +
                '<p class="tile-italic">' + mod.carnatic_name + "</p>" +
                '<p class="tile-desc">' + mod.description + "</p>" +
                "</div>" +
                '<div class="tile-footer">' + mod.exercise_count + " Exercises \u00B7 Launch Playalong \u2192</div>";

            tile.addEventListener("click", () => {
                unlockAudioSync();
                state.selectedModule = mod;
                launchPlayalong(mod, state.selectedRagam);
            });

            modulesGrid.appendChild(tile);
        });
    }

    async function loadReadmeMarkdown() {
        if (!readmeContent) return;
        try {
            const res = await fetch(siteAssetUrl("README.md") + "?v=" + Date.now());
            const md = await res.text();
            readmeContent.innerHTML = renderSimpleMarkdown(md);
        } catch (_) {
            readmeContent.innerHTML = "<h1>Project AccompAni</h1><p>README.md could not be loaded.</p>";
        }
    }

    function renderSimpleMarkdown(md) {
        const lines = md.split(/\r?\n/);
        let html = "";
        let inCode = false;
        let inList = false;

        const inlineFormat = (txt) =>
            txt
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;")
                .replace(/\x60([^\x60]+)\x60/g, "<code>$1</code>")
                .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
                .replace(/\*([^*]+)\*/g, "<em>$1</em>");

        for (const raw of lines) {
            if (raw.trim().startsWith("\x60\x60\x60")) {
                if (inList) {
                    html += "</ul>";
                    inList = false;
                }
                if (!inCode) {
                    html += "<pre><code>";
                    inCode = true;
                } else {
                    html += "</code></pre>";
                    inCode = false;
                }
                continue;
            }
            if (inCode) {
                html += raw.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "\n";
                continue;
            }

            const line = raw.trim();
            if (!line) {
                if (inList) {
                    html += "</ul>";
                    inList = false;
                }
                continue;
            }

            if (line.startsWith("# ")) {
                html += "<h1>" + inlineFormat(line.slice(2)) + "</h1>";
            } else if (line.startsWith("## ")) {
                html += "<h2>" + inlineFormat(line.slice(3)) + "</h2>";
            } else if (line.startsWith("- ") || /^\d+\.\s/.test(line)) {
                if (!inList) {
                    html += "<ul>";
                    inList = true;
                }
                const content = line.replace(/^(- |\d+\.\s)/, "");
                html += "<li>" + inlineFormat(content) + "</li>";
            } else {
                if (inList) {
                    html += "</ul>";
                    inList = false;
                }
                html += "<p>" + inlineFormat(line) + "</p>";
            }
        }
        if (inList) html += "</ul>";
        return html;
    }

    // ==========================================================================
    // 3. SYNCHRONOUS iOS SAFARI & CHROME AUDIO UNLOCK + SYNTHESIZER ENGINE
    // ==========================================================================
    function getSwaraGainLevel() {
        if (!state.audioEnabled) return 0.0001;
        return (state.swaraVolume / 100) * 0.65;
    }

    function getTamburaGainLevel() {
        if (!state.tamburaEnabled) return 0.0001;
        return (state.tamburaVolume / 100) * 0.38;
    }

    /**
     * MUST run synchronously inside a direct user interaction (touchend / click / keydown)
     * so iOS Safari unlocks Web Audio and switches to the Media playback channel.
     */
    function unlockAudioSync() {
        enablePlaybackAudioSession();

        // 1. Play a tiny silent HTML5 <audio> clip to force iOS onto the Media audio channel
        //    (bypasses the physical iPhone Ringer/Silent switch even on older iOS versions)
        try {
            if (!state.silentHtmlAudio) {
                const a = document.createElement("audio");
                a.setAttribute("playsinline", "");
                a.playsInline = true;
                a.preload = "auto";
                a.src = SILENT_WAV_DATA_URI;
                state.silentHtmlAudio = a;
            }
            const p = state.silentHtmlAudio.play();
            if (p && typeof p.catch === "function") {
                p.catch(() => { });
            }
        } catch (_) { }

        // 2. Synchronously create or resume AudioContext
        if (!state.audioCtx) {
            const AudioCtx = window.AudioContext || window.webkitAudioContext;
            if (!AudioCtx) return null;
            state.audioCtx = new AudioCtx();
        }

        if (!state.swaraMasterGain && state.audioCtx) {
            state.swaraMasterGain = state.audioCtx.createGain();
            state.swaraMasterGain.gain.setValueAtTime(getSwaraGainLevel(), state.audioCtx.currentTime);
            state.swaraMasterGain.connect(state.audioCtx.destination);
        }

        if (state.audioCtx.state === "suspended") {
            try {
                state.audioCtx.resume();
            } catch (_) { }
        }

        // 3. Synchronously fire a 1-sample silent Web Audio buffer inside the gesture stack
        if (!state.audioUnlocked && state.audioCtx) {
            try {
                const buffer = state.audioCtx.createBuffer(1, 1, 22050);
                const source = state.audioCtx.createBufferSource();
                source.buffer = buffer;
                source.connect(state.audioCtx.destination);
                source.start(0);
                if (state.audioCtx.state === "running") {
                    state.audioUnlocked = true;
                }
            } catch (_) { }
        }

        return state.audioCtx;
    }

    function getSwaraOutputNode() {
        return state.swaraMasterGain || state.audioCtx.destination;
    }

    function getTamburaFrequencies() {
        const s3 = state.baseFreq / 2;
        const fifthOrFourth = state.tamburaDroneNote === "Pa" ? s3 * 0.75 : s3 * (2 / 3);
        const kharajSa = s3 * 0.5;
        return {
            s3: s3,
            fifthOrFourth: fifthOrFourth,
            kharajSa: kharajSa,
        };
    }

    function startContinuousTamburaBed() {
        if (!state.audioCtx || !state.tamburaMasterGain || state.tamburaBed) return;

        const ctx = state.audioCtx;
        const now = ctx.currentTime;
        const freqs = getTamburaFrequencies();

        const bedGain = ctx.createGain();
        bedGain.gain.setValueAtTime(0.0001, now);
        bedGain.gain.linearRampToValueAtTime(0.55, now + 0.5);

        const jawariFilter = ctx.createBiquadFilter();
        jawariFilter.type = "bandpass";
        jawariFilter.frequency.setValueAtTime(freqs.s3 * 3.8, now);
        jawariFilter.Q.setValueAtTime(1.8, now);

        const jawariMix = ctx.createGain();
        jawariMix.gain.setValueAtTime(0.38, now);

        const lfo = ctx.createOscillator();
        const lfoGain = ctx.createGain();
        lfo.type = "sine";
        lfo.frequency.setValueAtTime(0.22, now);
        lfoGain.gain.setValueAtTime(freqs.s3 * 0.45, now);
        lfo.connect(lfoGain);
        lfoGain.connect(jawariFilter.frequency);

        const createVoice = (freq, detuneCents, voiceLevel) => {
            const oscTri = ctx.createOscillator();
            const oscSaw = ctx.createOscillator();
            const vGain = ctx.createGain();

            oscTri.type = "triangle";
            oscTri.frequency.setValueAtTime(freq, now);
            oscTri.detune.setValueAtTime(detuneCents, now);

            oscSaw.type = "sawtooth";
            oscSaw.frequency.setValueAtTime(freq, now);
            oscSaw.detune.setValueAtTime(detuneCents, now);

            vGain.gain.setValueAtTime(voiceLevel, now);

            oscTri.connect(vGain);
            vGain.connect(bedGain);
            oscSaw.connect(jawariFilter);

            oscTri.start(now);
            oscSaw.start(now);
            return { oscTri: oscTri, oscSaw: oscSaw };
        };

        const vPaMa = createVoice(freqs.fifthOrFourth, 0, 0.24);
        const vSa1 = createVoice(freqs.s3, -1.6, 0.22);
        const vSa2 = createVoice(freqs.s3, 1.9, 0.22);
        const vBass = createVoice(freqs.kharajSa, 0, 0.30);

        jawariFilter.connect(jawariMix);
        jawariMix.connect(bedGain);
        bedGain.connect(state.tamburaMasterGain);
        lfo.start(now);

        state.tamburaBed = {
            bedGain: bedGain,
            jawariFilter: jawariFilter,
            lfo: lfo,
            lfoGain: lfoGain,
            vPaMa: vPaMa,
            vSa1: vSa1,
            vSa2: vSa2,
            vBass: vBass,
        };
    }

    function updateContinuousTamburaPitch() {
        if (!state.tamburaBed || !state.audioCtx) return;
        const now = state.audioCtx.currentTime;
        const freqs = getTamburaFrequencies();
        const b = state.tamburaBed;

        b.vPaMa.oscTri.frequency.setTargetAtTime(freqs.fifthOrFourth, now, 0.04);
        b.vPaMa.oscSaw.frequency.setTargetAtTime(freqs.fifthOrFourth, now, 0.04);

        b.vSa1.oscTri.frequency.setTargetAtTime(freqs.s3, now, 0.04);
        b.vSa1.oscSaw.frequency.setTargetAtTime(freqs.s3, now, 0.04);

        b.vSa2.oscTri.frequency.setTargetAtTime(freqs.s3, now, 0.04);
        b.vSa2.oscSaw.frequency.setTargetAtTime(freqs.s3, now, 0.04);

        b.vBass.oscTri.frequency.setTargetAtTime(freqs.kharajSa, now, 0.04);
        b.vBass.oscSaw.frequency.setTargetAtTime(freqs.kharajSa, now, 0.04);

        b.jawariFilter.frequency.setTargetAtTime(freqs.s3 * 3.8, now, 0.04);
        b.lfoGain.gain.setTargetAtTime(freqs.s3 * 0.45, now, 0.04);
    }

    function stopContinuousTamburaBed() {
        if (!state.tamburaBed || !state.audioCtx) return;
        const b = state.tamburaBed;
        state.tamburaBed = null;

        const now = state.audioCtx.currentTime;
        try {
            b.bedGain.gain.cancelScheduledValues(now);
            b.bedGain.gain.setTargetAtTime(0.0001, now, 0.08);
            window.setTimeout(() => {
                try {
                    b.lfo.stop();
                    [b.vPaMa, b.vSa1, b.vSa2, b.vBass].forEach((v) => {
                        v.oscTri.stop();
                        v.oscSaw.stop();
                    });
                    b.bedGain.disconnect();
                } catch (_) { }
            }, 320);
        } catch (_) { }
    }

    function swellTamburaString(stringIdx) {
        if (!state.tamburaRunning || !state.tamburaEnabled || !state.audioCtx || !state.tamburaMasterGain) {
            return;
        }

        const ctx = state.audioCtx;
        const now = ctx.currentTime;
        const freqs = getTamburaFrequencies();

        let freq = freqs.s3;
        let detuneCents = 0;
        let stringGainScale = 0.85;

        if (stringIdx === 0) {
            freq = freqs.fifthOrFourth;
            stringGainScale = 0.9;
        } else if (stringIdx === 1) {
            freq = freqs.s3;
            detuneCents = -1.4;
            stringGainScale = 0.85;
        } else if (stringIdx === 2) {
            freq = freqs.s3;
            detuneCents = 1.7;
            stringGainScale = 0.85;
        } else {
            freq = freqs.kharajSa;
            stringGainScale = 1.05;
        }

        const swellAttack = 0.55;
        const ringDuration = 4.8;

        const oscFund = ctx.createOscillator();
        const oscHarm = ctx.createOscillator();
        const jawariFilter = ctx.createBiquadFilter();
        const stringGain = ctx.createGain();
        const harmGain = ctx.createGain();

        oscFund.type = "triangle";
        oscFund.frequency.setValueAtTime(freq, now);
        oscFund.detune.setValueAtTime(detuneCents, now);

        oscHarm.type = "sawtooth";
        oscHarm.frequency.setValueAtTime(freq, now);
        oscHarm.detune.setValueAtTime(detuneCents, now);

        jawariFilter.type = "bandpass";
        jawariFilter.frequency.setValueAtTime(freq * 4.0, now);
        jawariFilter.Q.setValueAtTime(2.0, now);

        harmGain.gain.setValueAtTime(0.38, now);

        stringGain.gain.setValueAtTime(0.0001, now);
        stringGain.gain.linearRampToValueAtTime(0.24 * stringGainScale, now + swellAttack);
        stringGain.gain.exponentialRampToValueAtTime(0.0001, now + ringDuration);

        oscFund.connect(stringGain);
        oscHarm.connect(jawariFilter);
        jawariFilter.connect(harmGain);
        harmGain.connect(stringGain);
        stringGain.connect(state.tamburaMasterGain);

        oscFund.start(now);
        oscHarm.start(now);
        oscFund.stop(now + ringDuration + 0.05);
        oscHarm.stop(now + ringDuration + 0.05);
    }

    function startTambura() {
        if (!state.tamburaEnabled) return;
        const ctx = unlockAudioSync();
        if (!ctx) return;

        if (!state.tamburaMasterGain) {
            state.tamburaMasterGain = ctx.createGain();
            state.tamburaMasterGain.gain.setValueAtTime(getTamburaGainLevel(), ctx.currentTime);
            state.tamburaMasterGain.connect(ctx.destination);
        }

        startContinuousTamburaBed();

        if (state.tamburaRunning) return;
        state.tamburaRunning = true;
        state.tamburaStep = 0;

        function cycleStrings() {
            if (!state.tamburaRunning) return;
            swellTamburaString(state.tamburaStep % 4);
            state.tamburaStep += 1;
            state.tamburaTimerId = window.setTimeout(cycleStrings, 1100);
        }

        cycleStrings();
    }

    function stopTambura() {
        state.tamburaRunning = false;
        if (state.tamburaTimerId !== null) {
            clearTimeout(state.tamburaTimerId);
            state.tamburaTimerId = null;
        }
        stopContinuousTamburaBed();
        if (state.tamburaMasterGain && state.audioCtx) {
            const now = state.audioCtx.currentTime;
            state.tamburaMasterGain.gain.cancelScheduledValues(now);
            state.tamburaMasterGain.gain.setTargetAtTime(0.0001, now, 0.08);
            const oldGain = state.tamburaMasterGain;
            state.tamburaMasterGain = null;
            window.setTimeout(() => {
                try {
                    oldGain.disconnect();
                } catch (_) { }
            }, 320);
        }
    }

    function stopActiveVoice() {
        if (!state.activeVoice || !state.audioCtx) return;
        try {
            const now = state.audioCtx.currentTime;
            const { gain, osc1, osc2 } = state.activeVoice;
            gain.gain.cancelScheduledValues(now);
            gain.gain.setValueAtTime(Math.max(0.0001, gain.gain.value), now);
            gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.015);
            osc1.stop(now + 0.02);
            osc2.stop(now + 0.02);
        } catch (_) { }
        state.activeVoice = null;
    }

    function playCountdownTick(secondsLeft) {
        if (!state.audioEnabled) return;
        const ctx = unlockAudioSync();
        if (!ctx) return;

        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();

        osc.type = "sine";
        osc.frequency.setValueAtTime(secondsLeft === 1 ? 1050 : 750, now);
        gain.gain.setValueAtTime(0.18, now);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.07);

        osc.connect(gain);
        gain.connect(getSwaraOutputNode());
        osc.start(now);
        osc.stop(now + 0.08);
    }

    function playSwaraAndBeat(avartanam, lineIdx, noteObj, beatIndex, beatDurationSec) {
        if (!state.audioEnabled || state.swaraVolume <= 0) {
            stopActiveVoice();
            return;
        }
        const ctx = unlockAudioSync();
        if (!ctx) return;

        const now = ctx.currentTime;
        const ratios = (RAGA_CONFIG[state.selectedRagam] || RAGA_CONFIG.mayamalavagowla).ratios;
        const normalized = noteObj.swara.normalize("NFC");
        const strokeGroup = avartanam.strokeGroups[noteObj.strokeId];
        const noteDurationSec = beatDurationSec / Math.max(1, noteObj.subdivisions || 1);

        let freq = null;
        if (normalized === "," || noteObj.isKarvai) {
            freq = state.lastSustainedFreq;
        } else if (window.AccompAniNotation) {
            freq = window.AccompAniNotation.frequencyForSwara(noteObj, ratios, state.baseFreq);
            if (freq) state.lastSustainedFreq = freq;
        } else if (ratios[normalized]) {
            freq = state.baseFreq * ratios[normalized];
            state.lastSustainedFreq = freq;
        }

        const isContinuingSameStroke = Boolean(
            state.activeVoice &&
            state.activeVoice.lineIdx === lineIdx &&
            state.activeVoice.strokeId === noteObj.strokeId &&
            now < state.activeVoice.endTime - 0.01
        );

        if (freq) {
            if (isContinuingSameStroke) {
                if (normalized !== ",") {
                    const { osc1, osc2, filter } = state.activeVoice;
                    osc1.frequency.setTargetAtTime(freq, now, 0.016);
                    osc2.frequency.setTargetAtTime(freq, now, 0.016);
                    filter.frequency.setTargetAtTime(freq * 5.0, now, 0.016);
                }
            } else {
                stopActiveVoice();

                const remainingNotesInStroke = strokeGroup
                    ? Math.max(1, strokeGroup.endIdx - beatIndex + 1)
                    : 1;
                const totalStrokeSec = remainingNotesInStroke * noteDurationSec;

                const attack = Math.min(0.022, noteDurationSec * 0.12);
                const release = Math.min(0.02, noteDurationSec * 0.12);
                const sustainEnd = Math.max(now + attack, now + totalStrokeSec - release);
                const stopAt = now + totalStrokeSec + 0.015;

                const osc1 = ctx.createOscillator();
                const osc2 = ctx.createOscillator();
                const osc2Gain = ctx.createGain();
                const filter = ctx.createBiquadFilter();
                const gain = ctx.createGain();

                osc1.type = "triangle";
                osc1.frequency.setValueAtTime(freq, now);

                osc2.type = "sawtooth";
                osc2.frequency.setValueAtTime(freq, now);
                osc2Gain.gain.setValueAtTime(0.28, now);

                filter.type = "lowpass";
                filter.frequency.setValueAtTime(freq * 5.0, now);

                gain.gain.setValueAtTime(0.0001, now);
                gain.gain.linearRampToValueAtTime(0.48, now + attack);
                gain.gain.setValueAtTime(0.48, sustainEnd);
                gain.gain.exponentialRampToValueAtTime(0.0001, stopAt);

                osc1.connect(filter);
                osc2.connect(osc2Gain);
                osc2Gain.connect(filter);
                filter.connect(gain);
                gain.connect(getSwaraOutputNode());

                osc1.start(now);
                osc2.start(now);
                osc1.stop(stopAt + 0.01);
                osc2.stop(stopAt + 0.01);

                state.activeVoice = {
                    lineIdx: lineIdx,
                    strokeId: noteObj.strokeId,
                    osc1: osc1,
                    osc2: osc2,
                    filter: filter,
                    gain: gain,
                    endTime: stopAt,
                };
            }
        } else {
            stopActiveVoice();
        }

        const clickOsc = ctx.createOscillator();
        const clickGain = ctx.createGain();
        let clickFreq = 660;
        let clickVol = 0.042;

        if (beatIndex === 0) {
            clickFreq = 1140;
            clickVol = 0.105;
        }

        clickOsc.type = "sine";
        clickOsc.frequency.setValueAtTime(clickFreq, now);
        clickGain.gain.setValueAtTime(clickVol, now);
        clickGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.04);

        clickOsc.connect(clickGain);
        clickGain.connect(getSwaraOutputNode());
        clickOsc.start(now);
        clickOsc.stop(now + 0.045);
    }

    // ==========================================================================
    // 4. NOTATION & SLUR BRACKET PARSER + SVG BOWING RENDERER
    // ==========================================================================
    function parseNotationLine(rawLine, lineIdx, totalLines) {
        if (window.AccompAniNotation) {
            return window.AccompAniNotation.parseNotationLine(rawLine, lineIdx, totalLines);
        }
        throw new Error("Notation parser is not loaded");
    }

    function parseExercisesFromMarkdown(mdText) {
        const sections = mdText.split(/^##\s+/m).slice(1);
        const parsed = [];

        for (const section of sections) {
            const lines = section.split(/\r?\n/);
            const heading = (lines[0] || "").trim();
            if (heading === "Practice Parameters") continue;

            let motifSwaras = "";
            let carnaticTerm = "";
            let patternType = "";
            let focus = "";

            for (const line of lines) {
                const trimmed = line.trim();
                if (trimmed.startsWith("- **Motif Swaras:**")) {
                    motifSwaras = trimmed.replace("- **Motif Swaras:**", "").trim();
                } else if (trimmed.startsWith("- **Carnatic Classification:**")) {
                    carnaticTerm = trimmed.replace("- **Carnatic Classification:**", "").trim();
                } else if (trimmed.startsWith("- **Pattern Type:**")) {
                    patternType = trimmed.replace("- **Pattern Type:**", "").trim();
                } else if (trimmed.startsWith("- **Practice Focus:**")) {
                    focus = trimmed.replace("- **Practice Focus:**", "").trim();
                }
            }

            const codeMatch = section.match(/\x60\x60\x60(?:text)?\s*\n([\s\S]*?)\x60\x60\x60/);
            if (!codeMatch) continue;

            const rawNotationLines = codeMatch[1]
                .split(/\r?\n/)
                .map((l) => l.trim())
                .filter(Boolean);

            const avartanams = rawNotationLines.map((rawLine, idx) =>
                parseNotationLine(rawLine, idx, rawNotationLines.length)
            );

            parsed.push({
                title: heading,
                motifSwaras: motifSwaras,
                carnaticTerm: carnaticTerm,
                patternType: patternType,
                focus: focus,
                avartanams: avartanams,
            });
        }

        return parsed;
    }

    function catalogExerciseToPlayable(ex) {
        const notation = ex.notation || [];
        return {
            id: ex.id,
            title: ex.title,
            levelNum: ex.levelNum,
            ragaId: ex.ragaId,
            motifSwaras: ex.motifSwaras || ex.focus,
            carnaticTerm: ex.carnaticTerm || ("Level " + ex.levelNum),
            patternType: ex.isSpeed ? "Speed drill" : ex.focus,
            focus: ex.focus,
            isSpeed: Boolean(ex.isSpeed),
            kala: ex.kala,
            tala: ex.tala,
            violinGuidance: ex.violinGuidance || {},
            supplementary: Boolean(ex.supplementary),
            beatsPerCycle: ex.beatsPerCycle,
            variableLineBeats: ex.variableLineBeats || null,
            origin: ex.origin || "",
            source: ex.source || "",
            avartanams: notation.map((rawLine, idx) => parseNotationLine(rawLine, idx, notation.length)),
        };
    }

    function fillExerciseSelect() {
        if (!exerciseSelect) return;
        exerciseSelect.innerHTML = "";
        state.exercises.forEach((ex, idx) => {
            const opt = document.createElement("option");
            opt.value = String(idx);
            opt.textContent = ex.title;
            exerciseSelect.appendChild(opt);
        });
    }

    function resetRandomPlayed() {
        state.randomPlayedIds = [];
    }

    function launchCatalogPlayalong(exerciseList, startId) {
        stopAll();
        state.playalongMode = "single";
        state.masterLevelNum = null;
        resetRandomPlayed();
        const playable = exerciseList.map(catalogExerciseToPlayable);
        state.exercises = playable;
        const startIdx = Math.max(0, playable.findIndex((ex) => ex.id === startId));
        const first = playable[startIdx] || playable[0];
        state.selectedRagam = first ? first.ragaId : "mayamalavagowla";
        state.selectedModule = { title: first ? first.title : "Exercise" };
        fillExerciseSelect();
        navigateTo("playalong");
        selectExercise(startIdx, false);
    }

    function launchLevelMasterList(levelNum, startId) {
        const list = exercisesForLevel(levelNum);
        if (!list.length) return;
        stopAll();
        state.playalongMode = "master";
        state.masterLevelNum = Number(levelNum);
        resetRandomPlayed();
        state.filters.level = String(levelNum);
        if (state.homeRagaId && Number(levelNum) !== 9 && !state.filters.raga) {
            state.filters.raga = state.homeRagaId;
        }
        if (filterLevel) filterLevel.value = state.filters.level;
        if (filterRaga) filterRaga.value = state.filters.raga;
        const playable = list.map(catalogExerciseToPlayable);
        state.exercises = playable;
        const startIdx = startId ? Math.max(0, playable.findIndex((ex) => ex.id === startId)) : 0;
        const first = playable[startIdx] || playable[0];
        state.selectedRagam = first ? first.ragaId : "mayamalavagowla";
        state.selectedModule = { title: levelTitle(levelNum), levelNum: Number(levelNum) };
        fillExerciseSelect();
        renderCatalog();
        navigateTo("playalong");
        renderMasterNotationStage();
        selectExercise(startIdx, false);
    }

    async function launchPlayalong(moduleObj, ragamKey) {
        const list = state.catalogExercises.filter((ex) => {
            if (moduleObj && moduleObj.levelNum !== undefined && Number(ex.levelNum) !== Number(moduleObj.levelNum)) return false;
            if (ragamKey && ex.ragaId !== ragamKey && !ex.supplementary) return false;
            return true;
        });
        launchCatalogPlayalong(list.length ? list : state.catalogExercises, (list[0] || state.catalogExercises[0] || {}).id);
    }

    // ==========================================================================
    // 5. PLAYALONG RENDERING & SVG SLUR ARC ENGINE
    // ==========================================================================
    function updateExerciseChrome(ex) {
        state.selectedRagam = ex.ragaId || state.selectedRagam;
        if (exTitle) exTitle.textContent = ex.title;
        if (exMotifBadge) exMotifBadge.textContent = (ex.focus || "Both") + (ex.isSpeed ? " · Speed drill" : "");
        if (exPatternBadge) exPatternBadge.textContent = (ex.tala || "") + (ex.kala ? " · " + ex.kala : "");
        if (exDescription) {
            const raga = RAGA_CONFIG[ex.ragaId] ? RAGA_CONFIG[ex.ragaId].name : ex.ragaId;
            exDescription.textContent = raga + (ex.supplementary ? " · Supplementary practice" : "") +
                (ex.origin ? " · " + ex.origin : "") +
                (ex.source ? " · " + ex.source : "");
        }
        if (exGuidance) {
            const g = ex.violinGuidance || {};
            exGuidance.innerHTML =
                "<p><strong>Focus:</strong> " + (ex.focus || "Both") +
                (ex.isSpeed ? " · Speed drill" : "") + "</p>" +
                (ex.origin ? "<p><strong>Origin:</strong> " + ex.origin + "</p>" : "") +
                (ex.source ? "<p><strong>Source:</strong> " + ex.source + "</p>" : "") +
                "<p><strong>Strings &amp; Fingers:</strong> " + (g.stringsAndFingers || "") + "</p>" +
                "<p><strong>Bow Direction:</strong> " + (g.bowDirection || "") + "</p>" +
                "<p><strong>Bow Region:</strong> " + (g.bowRegion || "") + "</p>" +
                "<p><strong>Articulation:</strong> " + (g.articulation || "") + "</p>";
        }
        if (exerciseProgress) {
            exerciseProgress.textContent = (state.currentExerciseIdx + 1) + " / " + state.exercises.length;
        }
        if (exerciseProgressPill) {
            exerciseProgressPill.classList.toggle("hidden", state.playalongMode !== "master");
        }
    }

    function loadExerciseIntoView(index, noteActive, scrollIntoView) {
        if (state.exercises.length === 0) return;
        const bounded = ((index % state.exercises.length) + state.exercises.length) % state.exercises.length;
        state.currentExerciseIdx = bounded;
        state.lineIdx = 0;
        state.beatIdx = 0;
        state.lastSustainedFreq = null;
        if (exerciseSelect) exerciseSelect.value = String(bounded);

        const ex = state.exercises[bounded];
        updateExerciseChrome(ex);

        if (state.playalongMode !== "master") {
            renderNotationStage(ex);
        }
        updateHighlight(scrollIntoView, noteActive);
    }

    function selectExercise(index, keepPlaying) {
        loadExerciseIntoView(index, true, true);
        if (keepPlaying) {
            beginImmediatePlayback();
        }
    }

    function jumpToNote(exIdx, lIdx, noteObj, av) {
        unlockAudioSync();
        if (state.gapTimerId !== null) {
            clearTimeout(state.gapTimerId);
            state.gapTimerId = null;
        }
        if (state.scrollRafId !== null) {
            cancelAnimationFrame(state.scrollRafId);
            state.scrollRafId = null;
        }
        stopActiveVoice();
        if (exIdx !== state.currentExerciseIdx) {
            state.currentExerciseIdx = exIdx;
            state.lastSustainedFreq = null;
            if (exerciseSelect) exerciseSelect.value = String(exIdx);
            updateExerciseChrome(state.exercises[exIdx]);
        }
        state.lineIdx = lIdx;
        state.beatIdx = noteObj.flatIndex;
        updateHighlight(true, true);
        playSwaraAndBeat(av, lIdx, noteObj, noteObj.flatIndex, state.speedSec);
        state.playbackElapsedMs = 0;
        if (state.isPlaying) {
            beginImmediatePlayback();
        }
    }

    function appendAvartanamRow(container, av, lIdx, exIdx) {
        const rowEl = document.createElement("div");
        rowEl.className = "avartanam-row" + (av.flatNotes.length > 12 ? " dense-line" : "");
        rowEl.dataset.line = String(lIdx);
        rowEl.dataset.exIdx = String(exIdx);

        const metaEl = document.createElement("div");
        metaEl.className = "row-meta";
        const lineNumStr = String(av.lineNumber).padStart(2, "0");
        const dirClass = av.direction === "Asc" ? "dir-asc" : "dir-desc";
        metaEl.innerHTML =
            '<span class="row-num">#' + lineNumStr + "</span>" +
            '<span class="dir-tag ' + dirClass + '">' + av.direction + "</span>";

        const cellsEl = document.createElement("div");
        cellsEl.className = "notation-cells";

        av.angas.forEach((angaNotes, aIdx) => {
            const angaSpan = document.createElement("span");
            angaSpan.className = "anga-group";

            let beatWrap = null;
            let lastAkshara = -1;
            angaNotes.forEach((noteObj) => {
                if (noteObj.aksharaIndex !== lastAkshara) {
                    beatWrap = document.createElement("span");
                    beatWrap.className = "beat-group" + ((noteObj.subdivisions || 1) > 1 ? " compact-beat" : "");
                    angaSpan.appendChild(beatWrap);
                    lastAkshara = noteObj.aksharaIndex;
                }
                const noteSpan = document.createElement("span");
                noteSpan.className = "swara-token";
                noteSpan.textContent = noteObj.swara;
                noteSpan.dataset.flatIdx = String(noteObj.flatIndex);
                noteSpan.dataset.exIdx = String(exIdx);

                noteSpan.addEventListener("click", () => {
                    jumpToNote(exIdx, lIdx, noteObj, av);
                });

                beatWrap.appendChild(noteSpan);
            });

            cellsEl.appendChild(angaSpan);

            const barSpan = document.createElement("span");
            barSpan.className = "bar-sep";
            barSpan.textContent = aIdx < av.angas.length - 1 ? "|" : av.closingBar;
            cellsEl.appendChild(barSpan);
        });

        rowEl.appendChild(metaEl);
        rowEl.appendChild(cellsEl);
        container.appendChild(rowEl);
    }

    function renderNotationStage(exercise) {
        if (!notationTrack) return;
        notationTrack.innerHTML = "";
        exercise.avartanams.forEach((av, lIdx) => {
            appendAvartanamRow(notationTrack, av, lIdx, state.currentExerciseIdx);
        });
        requestAnimationFrame(drawAllBowingOverlays);
    }

    function renderMasterNotationStage() {
        if (!notationTrack) return;
        notationTrack.innerHTML = "";
        state.exercises.forEach((exercise, exIdx) => {
            const section = document.createElement("section");
            section.className = "master-exercise";
            section.dataset.exIdx = String(exIdx);

            const titleBtn = document.createElement("button");
            titleBtn.type = "button";
            titleBtn.className = "master-exercise-title";
            const raga = RAGA_CONFIG[exercise.ragaId] ? RAGA_CONFIG[exercise.ragaId].name : exercise.ragaId;
            titleBtn.innerHTML =
                exercise.title +
                '<span class="master-exercise-meta">' + raga + " · " + (exercise.tala || "") +
                (exercise.kala ? " · " + exercise.kala + " speed" : "") + "</span>";
            titleBtn.addEventListener("click", () => {
                unlockAudioSync();
                const wasPlaying = state.isPlaying || state.isCountingDown;
                stopAll();
                resetRandomPlayed();
                selectExercise(exIdx, false);
                if (wasPlaying) startWithCountdown();
            });
            section.appendChild(titleBtn);

            exercise.avartanams.forEach((av, lIdx) => {
                appendAvartanamRow(section, av, lIdx, exIdx);
            });
            section.querySelectorAll(".avartanam-row").forEach((rowEl) => {
                rowEl.classList.add("needs-overlay-refresh");
            });
            notationTrack.appendChild(section);
        });
        requestAnimationFrame(drawAllBowingOverlays);
    }

    function drawAllBowingOverlays() {
        if (!notationTrack || state.exercises.length === 0) return;

        const isMobile = window.innerWidth <= 767;
        const rows = notationTrack.querySelectorAll(".avartanam-row");

        rows.forEach((rowEl) => {
            const exIdx = Number(rowEl.dataset.exIdx);
            const lIdx = Number(rowEl.dataset.line);
            if (state.playalongMode === "master" && exIdx !== state.currentExerciseIdx && !rowEl.classList.contains("needs-overlay-refresh")) {
                return;
            }
            rowEl.classList.remove("needs-overlay-refresh");
            const ex = state.exercises[exIdx] || state.exercises[state.currentExerciseIdx];
            const av = ex && ex.avartanams[lIdx];
            if (!av) return;

            const cellsContainer = rowEl.querySelector(".notation-cells");
            if (!cellsContainer) return;

            const existingSvg = cellsContainer.querySelector(".bowing-svg");
            if (existingSvg) existingSvg.remove();

            const containerRect = cellsContainer.getBoundingClientRect();
            if (containerRect.width === 0) return;

            const isActiveLine = rowEl.classList.contains("active-line");
            let svgHeight = isActiveLine ? 48 : 34;
            let arcBaseY = isActiveLine ? 38 : 26;
            let arcLift = isActiveLine ? 13 : 9;
            let bowY = isActiveLine ? 18 : 13;

            if (isMobile) {
                svgHeight = isActiveLine ? 36 : 26;
                arcBaseY = isActiveLine ? 29 : 20;
                arcLift = isActiveLine ? 9 : 6;
                bowY = isActiveLine ? 13 : 10;
            }

            const svgNS = "http://www.w3.org/2000/svg";
            const svg = document.createElementNS(svgNS, "svg");
            svg.setAttribute("class", "bowing-svg");
            svg.style.top = "0";
            svg.style.height = containerRect.height + "px";
            svg.setAttribute("viewBox", "0 0 " + containerRect.width + " " + containerRect.height);

            av.strokeGroups.forEach((grp) => {
                const startEl = cellsContainer.querySelector('.swara-token[data-flat-idx="' + grp.startIdx + '"]');
                const endEl = cellsContainer.querySelector('.swara-token[data-flat-idx="' + grp.endIdx + '"]');
                if (!startEl || !endEl) return;

                const startRect = startEl.getBoundingClientRect();
                const endRect = endEl.getBoundingClientRect();
                const startCenterX = startRect.left - containerRect.left + startRect.width / 2;
                const markY = Math.max(12, startRect.top - containerRect.top - 6);
                const slurY = Math.max(16, startRect.top - containerRect.top - 2);

                const bowText = document.createElementNS(svgNS, "text");
                bowText.setAttribute("class", "bow-symbol");
                bowText.setAttribute("x", String(startCenterX));
                bowText.setAttribute("y", String(markY));
                bowText.textContent = grp.bowDir;
                svg.appendChild(bowText);

                if (grp.isSlurred && grp.endIdx > grp.startIdx) {
                    const x1 = startRect.left - containerRect.left + startRect.width * 0.25;
                    const x2 = endRect.left - containerRect.left + endRect.width * 0.75;
                    const midX = (x1 + x2) / 2;
                    const ctrlY = slurY - arcLift * 2;

                    const path = document.createElementNS(svgNS, "path");
                    path.setAttribute("class", "slur-arc");
                    path.setAttribute(
                        "d",
                        "M " + x1.toFixed(1) + " " + slurY + " Q " + midX.toFixed(1) + " " + ctrlY.toFixed(1) + " " + x2.toFixed(1) + " " + slurY
                    );
                    svg.appendChild(path);
                }
            });

            cellsContainer.appendChild(svg);
        });
    }

    function refreshAllBowingOverlays() {
        if (notationTrack) {
            notationTrack.querySelectorAll(".avartanam-row").forEach((rowEl) => {
                rowEl.classList.add("needs-overlay-refresh");
            });
        }
        drawAllBowingOverlays();
    }

    window.addEventListener("resize", () => {
        if (state.currentView === "playalong") {
            refreshAllBowingOverlays();
        }
    });

    if (typeof ResizeObserver !== "undefined" && notationTrack) {
        const ro = new ResizeObserver(() => {
            if (state.currentView === "playalong") {
                refreshAllBowingOverlays();
            }
        });
        ro.observe(notationTrack);
    }

    function updateHighlight(scrollIntoView, noteActive) {
        const ex = state.exercises[state.currentExerciseIdx];
        if (!ex || !notationTrack) return;

        const totalLines = ex.avartanams.length;
        const activeAv = ex.avartanams[state.lineIdx];
        const currentNote = activeAv && activeAv.flatNotes[state.beatIdx];
        const totalBeats = activeAv ? (activeAv.beats || activeAv.flatNotes.length) : 8;
        const shownBeat = currentNote ? (currentNote.aksharaIndex + 1) : (state.beatIdx + 1);

        if (lineProgress) lineProgress.textContent = "Line " + (state.lineIdx + 1) + " / " + totalLines;
        if (beatProgress) {
            beatProgress.textContent = noteActive
                ? "Beat " + shownBeat + " / " + totalBeats
                : "Pause (1 s)";
        }
        if (exerciseProgress) {
            exerciseProgress.textContent = (state.currentExerciseIdx + 1) + " / " + state.exercises.length;
        }

        if (state.playalongMode === "master") {
            notationTrack.querySelectorAll(".master-exercise").forEach((section) => {
                section.classList.toggle("active-exercise", Number(section.dataset.exIdx) === state.currentExerciseIdx);
            });
        }

        let lineChanged = false;
        const rows = notationTrack.querySelectorAll(".avartanam-row");
        rows.forEach((row) => {
            const rowExIdx = Number(row.dataset.exIdx);
            const rowLineIdx = Number(row.dataset.line);
            const wasActive = row.classList.contains("active-line");
            const isLineActive = rowExIdx === state.currentExerciseIdx && rowLineIdx === state.lineIdx;
            if (wasActive !== isLineActive) {
                lineChanged = true;
                if (wasActive) row.classList.add("needs-overlay-refresh");
            }

            row.classList.toggle("active-line", isLineActive);

            const tokens = row.querySelectorAll(".swara-token");
            tokens.forEach((tok, bIdx) => {
                tok.classList.toggle("active-note", Boolean(noteActive) && isLineActive && bIdx === state.beatIdx);
            });

            if (isLineActive && scrollIntoView) {
                if (state.playalongMode !== "master" && rowLineIdx === 0 && stageContainer) {
                    stageContainer.scrollTop = 0;
                } else {
                    scrollStageToElement(row, "center");
                }
            }
        });

        if (lineChanged) {
            drawAllBowingOverlays();
            window.setTimeout(drawAllBowingOverlays, 235);
        }
    }

    function scrollStageToElement(el, block) {
        if (!stageContainer || !el) return;
        const stageRect = stageContainer.getBoundingClientRect();
        const elRect = el.getBoundingClientRect();
        const current = stageContainer.scrollTop;
        let next = current + (elRect.top - stageRect.top);
        if (block === "center") {
            next -= (stageContainer.clientHeight / 2) - (elRect.height / 2);
        }
        stageContainer.scrollTo({
            top: Math.max(0, next),
            behavior: state.speedSec >= 0.5 ? "smooth" : "auto",
        });
    }

    function scrollTargetForGap() {
        if (state.playalongMode === "master" && notationTrack) {
            const section = notationTrack.querySelector('.master-exercise[data-ex-idx="' + state.currentExerciseIdx + '"]');
            if (section) return section;
        }
        return stageContainer;
    }

    function scrollToTopThenPauseOneSecond(onReadyToPlay) {
        if (!stageContainer) {
            scheduleOneSecondGap(performance.now(), onReadyToPlay);
            return;
        }

        const gapTarget = scrollTargetForGap();
        if (state.playalongMode === "master" && gapTarget && gapTarget !== stageContainer) {
            scrollStageToElement(gapTarget, "start");
            scheduleOneSecondGap(performance.now(), onReadyToPlay);
            return;
        }

        const startScroll = stageContainer.scrollTop;
        if (startScroll <= 1) {
            stageContainer.scrollTop = 0;
            scheduleOneSecondGap(performance.now(), onReadyToPlay);
            return;
        }

        const scrollDurationMs = 350;
        const scrollStartTime = performance.now();

        function animateScroll(now) {
            if (!state.isPlaying) return;
            const elapsed = now - scrollStartTime;
            const progress = Math.min(1, elapsed / scrollDurationMs);
            const eased = 1 - Math.pow(1 - progress, 3);
            stageContainer.scrollTop = startScroll * (1 - eased);

            if (progress < 1) {
                state.scrollRafId = window.requestAnimationFrame(animateScroll);
            } else {
                stageContainer.scrollTop = 0;
                state.scrollRafId = null;
                scheduleOneSecondGap(performance.now(), onReadyToPlay);
            }
        }

        state.scrollRafId = window.requestAnimationFrame(animateScroll);
    }

    // ==========================================================================
    // 6. 5-SECOND COUNTDOWN + CONTINUOUS DRIFT-FREE PLAYBACK ENGINE
    // ==========================================================================
    function getNextExerciseIndex() {
        const total = state.exercises.length;
        if (total <= 1) return 0;

        if (state.orderMode === "random") {
            let nextIdx = state.currentExerciseIdx;
            while (nextIdx === state.currentExerciseIdx) {
                nextIdx = Math.floor(Math.random() * total);
            }
            return nextIdx;
        }

        return (state.currentExerciseIdx + 1) % total;
    }

    function getAutoAdvanceNextIndex() {
        const total = state.exercises.length;
        if (total <= 1) return null;

        if (state.playalongMode === "master") {
            return (state.currentExerciseIdx + 1) % total;
        }

        if (state.orderMode === "random") {
            const current = state.exercises[state.currentExerciseIdx];
            if (current && state.randomPlayedIds.indexOf(current.id) === -1) {
                state.randomPlayedIds.push(current.id);
            }
            const remaining = [];
            state.exercises.forEach((ex, idx) => {
                if (state.randomPlayedIds.indexOf(ex.id) === -1) remaining.push(idx);
            });
            if (!remaining.length) return null;
            return remaining[Math.floor(Math.random() * remaining.length)];
        }

        if (state.currentExerciseIdx >= total - 1) return null;
        return state.currentExerciseIdx + 1;
    }

    function finishCurrentExercise() {
        stopActiveVoice();

        const shouldAdvance = state.playalongMode === "master" || state.autoAdvance;
        if (!shouldAdvance) {
            state.lineIdx = 0;
            state.beatIdx = 0;
            updateHighlight(false, false);
            scrollToTopThenPauseOneSecond(() => {
                beginImmediatePlayback();
            });
            return;
        }

        const nextExIdx = getAutoAdvanceNextIndex();
        if (nextExIdx === null) {
            stopAll();
            state.lineIdx = 0;
            state.beatIdx = 0;
            updateHighlight(true, false);
            return;
        }

        loadExerciseIntoView(nextExIdx, false, false);
        scrollToTopThenPauseOneSecond(() => {
            beginImmediatePlayback();
        });
    }

    function startWithCountdown() {
        if (state.exercises.length === 0) return;
        stopAll();
        if (state.randomPlayedIds.length >= state.exercises.length) {
            resetRandomPlayed();
        }
        unlockAudioSync();

        if (state.tamburaEnabled && !state.tamburaRunning) {
            startTambura();
        }

        updateHighlight(true, true);

        state.isCountingDown = true;
        const countdownStart = performance.now();
        let remaining = COUNTDOWN_SECONDS;

        if (countdownOverlay) countdownOverlay.classList.remove("hidden");
        if (countdownNumber) countdownNumber.textContent = String(remaining);
        if (countdownSub) {
            const current = state.exercises[state.currentExerciseIdx];
            countdownSub.textContent =
                (current ? current.title + " · " : "") +
                "Starting at Line " + (state.lineIdx + 1) + ", Beat " + (state.beatIdx + 1) + " (Pace: " + state.speedSec + " s)";
        }
        syncPlayButtons("\u23F8 Cancel (" + remaining + "s)", "counting");
        playCountdownTick(remaining);

        function tickCountdown() {
            if (!state.isCountingDown) return;
            remaining -= 1;

            if (remaining > 0) {
                if (countdownNumber) countdownNumber.textContent = String(remaining);
                syncPlayButtons("\u23F8 Cancel (" + remaining + "s)", "counting");
                playCountdownTick(remaining);

                const elapsedCount = COUNTDOWN_SECONDS - remaining;
                const nextTickTime = countdownStart + elapsedCount * 1000;
                const delay = Math.max(0, nextTickTime - performance.now());
                state.countdownTimerId = window.setTimeout(tickCountdown, delay);
            } else {
                state.isCountingDown = false;
                state.countdownTimerId = null;
                if (countdownOverlay) countdownOverlay.classList.add("hidden");
                beginImmediatePlayback();
            }
        }

        const firstDelay = Math.max(0, countdownStart + 1000 - performance.now());
        state.countdownTimerId = window.setTimeout(tickCountdown, firstDelay);
    }

    function beginImmediatePlayback() {
        if (state.exercises.length === 0) return;
        if (state.timerId !== null) {
            clearTimeout(state.timerId);
            state.timerId = null;
        }
        if (state.gapTimerId !== null) {
            clearTimeout(state.gapTimerId);
            state.gapTimerId = null;
        }
        if (state.scrollRafId !== null) {
            cancelAnimationFrame(state.scrollRafId);
            state.scrollRafId = null;
        }

        unlockAudioSync();
        state.isPlaying = true;
        state.playbackAnchorTime = performance.now();
        state.stepCounter = 0;
        state.playbackElapsedMs = 0;

        syncPlayButtons("\u23F8 Pause", "playing");
        runScheduledStep();
    }

    function scheduleOneSecondGap(gapStartMs, onDone) {
        const gapEndMs = gapStartMs + LOOP_RESET_GAP_MS;
        const waitMs = Math.max(0, gapEndMs - performance.now());

        state.gapTimerId = window.setTimeout(() => {
            state.gapTimerId = null;
            if (!state.isPlaying) return;
            if (typeof onDone === "function") {
                onDone();
            } else {
                state.playbackAnchorTime = performance.now();
                state.stepCounter = 0;
                state.playbackElapsedMs = 0;
                runScheduledStep();
            }
        }, waitMs);
    }

    function runScheduledStep() {
        if (!state.isPlaying) return;
        const ex = state.exercises[state.currentExerciseIdx];
        if (!ex) return;

        const av = ex.avartanams[state.lineIdx];
        const noteObj = av.flatNotes[state.beatIdx];

        updateHighlight(true, true);
        playSwaraAndBeat(av, state.lineIdx, noteObj, state.beatIdx, state.speedSec);

        const noteDurationSec = state.speedSec / Math.max(1, noteObj.subdivisions || 1);
        state.stepCounter += 1;
        state.playbackElapsedMs = (state.playbackElapsedMs || 0) + noteDurationSec * 1000;
        const beatEndMs = state.playbackAnchorTime + state.playbackElapsedMs;
        const delayMs = Math.max(0, beatEndMs - performance.now());

        state.timerId = window.setTimeout(() => {
            state.timerId = null;
            if (!state.isPlaying) return;

            const nextBeat = state.beatIdx + 1;
            if (nextBeat < av.flatNotes.length) {
                state.beatIdx = nextBeat;
                runScheduledStep();
                return;
            }

            const nextLine = state.lineIdx + 1;
            if (nextLine < ex.avartanams.length) {
                state.lineIdx = nextLine;
                state.beatIdx = 0;
                runScheduledStep();
                return;
            }

            finishCurrentExercise();
        }, delayMs);
    }

    function stopAll() {
        state.isPlaying = false;
        state.isCountingDown = false;

        if (state.timerId !== null) {
            clearTimeout(state.timerId);
            state.timerId = null;
        }
        if (state.gapTimerId !== null) {
            clearTimeout(state.gapTimerId);
            state.gapTimerId = null;
        }
        if (state.countdownTimerId !== null) {
            clearTimeout(state.countdownTimerId);
            state.countdownTimerId = null;
        }
        if (state.scrollRafId !== null) {
            cancelAnimationFrame(state.scrollRafId);
            state.scrollRafId = null;
        }

        stopActiveVoice();
        if (countdownOverlay) countdownOverlay.classList.add("hidden");
        syncPlayButtons("\u25B6 Play", null);
    }

    // ==========================================================================
    // 7. EVENT LISTENERS
    // ==========================================================================
    if (backBtn) backBtn.addEventListener("click", handleBackNavigation);
    if (homeBrandBtn) homeBrandBtn.addEventListener("click", () => {
        state.homeRagaId = "";
        renderLevelTiles();
        navigateTo("home");
    });
    if (aboutNavBtn) {
        aboutNavBtn.addEventListener("click", () => {
            if (state.currentView === "about") {
                handleBackNavigation();
            } else {
                navigateTo("about");
            }
        });
    }

    if (toggleControlsBtn && playalongSidebar) {
        toggleControlsBtn.addEventListener("click", () => {
            const isOpen = playalongSidebar.classList.toggle("controls-open");
            toggleControlsBtn.setAttribute("aria-expanded", String(isOpen));
            window.setTimeout(drawAllBowingOverlays, 50);
        });
    }

    if (openCatalogBtn) openCatalogBtn.addEventListener("click", () => { renderCatalog(); navigateTo("catalog"); });
    if (openMasterListBtn) {
        openMasterListBtn.addEventListener("click", () => {
            if (state.filters.level === "") return;
            launchLevelMasterList(state.filters.level);
        });
    }
    if (openMethodBtn) openMethodBtn.addEventListener("click", () => navigateTo("method"));
    if (openRagaBtn) openRagaBtn.addEventListener("click", () => navigateTo("ragas"));

    function syncFiltersFromUI() {
        state.filters.level = filterLevel ? filterLevel.value : "";
        state.filters.raga = filterRaga ? filterRaga.value : "";
        state.filters.focus = filterFocus ? filterFocus.value : "";
        state.filters.speed = filterSpeed ? filterSpeed.value : "";
        renderCatalog();
    }
    [filterLevel, filterRaga, filterFocus, filterSpeed].forEach((el) => {
        if (el) el.addEventListener("change", syncFiltersFromUI);
    });

    // Swara Audio Toggle & Volume Slider
    function syncSwaraAudioUI() {
        if (audioToggleBtn) {
            const active = state.audioEnabled && state.swaraVolume > 0;
            audioToggleBtn.textContent = active ? "\uD83D\uDD0A Swaras ON" : "\uD83D\uDD07 Swaras OFF";
            audioToggleBtn.classList.toggle("active", active);
        }
        if (swaraVolValue) {
            swaraVolValue.textContent = String(state.swaraVolume);
        }
        if (state.swaraMasterGain && state.audioCtx) {
            state.swaraMasterGain.gain.setTargetAtTime(
                getSwaraGainLevel(),
                state.audioCtx.currentTime,
                0.03
            );
        }
    }

    if (audioToggleBtn) {
        audioToggleBtn.addEventListener("click", () => {
            unlockAudioSync();
            state.audioEnabled = !state.audioEnabled;
            if (state.audioEnabled && state.swaraVolume === 0) {
                state.swaraVolume = 75;
                if (swaraVolSlider) swaraVolSlider.value = "75";
            }
            if (!state.audioEnabled) stopActiveVoice();
            syncSwaraAudioUI();
        });
    }

    if (swaraVolSlider) {
        swaraVolSlider.addEventListener("input", (e) => {
            unlockAudioSync();
            state.swaraVolume = Number(e.target.value);
            if (state.swaraVolume > 0 && !state.audioEnabled) {
                state.audioEnabled = true;
            } else if (state.swaraVolume === 0) {
                stopActiveVoice();
            }
            syncSwaraAudioUI();
        });
    }

    // Tambura Controls
    if (tamburaToggleBtn) {
        tamburaToggleBtn.addEventListener("click", () => {
            unlockAudioSync();
            state.tamburaEnabled = !state.tamburaEnabled;
            tamburaToggleBtn.textContent = state.tamburaEnabled ? "Tambura ON" : "Tambura OFF";
            tamburaToggleBtn.classList.toggle("active", state.tamburaEnabled);
            state.tamburaEnabled ? startTambura() : stopTambura();
        });
    }

    if (shrutiSlider) {
        shrutiSlider.addEventListener("input", (e) => {
            unlockAudioSync();
            const idx = Number(e.target.value);
            const entry = SHRUTI_NOTES[idx];
            if (!entry) return;
            state.shrutiIndex = idx;
            state.baseFreq = entry.freq4;
            if (shrutiValue) shrutiValue.textContent = entry.name;

            updateContinuousTamburaPitch();
            if (state.tamburaEnabled && !state.tamburaRunning) {
                startTambura();
            }
        });
    }

    tamburaRadios.forEach((radio) => {
        radio.addEventListener("change", (e) => {
            if (e.target.checked) {
                unlockAudioSync();
                state.tamburaDroneNote = e.target.value;
                updateContinuousTamburaPitch();
                if (state.tamburaEnabled && !state.tamburaRunning) {
                    startTambura();
                }
            }
        });
    });

    if (tamburaVolSlider) {
        tamburaVolSlider.addEventListener("input", (e) => {
            const ctx = unlockAudioSync();
            state.tamburaVolume = Number(e.target.value);
            if (tamburaVolValue) tamburaVolValue.textContent = String(state.tamburaVolume);
            if (state.tamburaMasterGain && ctx) {
                state.tamburaMasterGain.gain.setTargetAtTime(
                    getTamburaGainLevel(),
                    ctx.currentTime,
                    0.04
                );
            }
            if (state.tamburaEnabled && !state.tamburaRunning && state.tamburaVolume > 0) {
                startTambura();
            }
        });
    }

    // Unlock iOS Safari audio synchronously on valid user activation events (touchend / click / keydown)
    function bootTamburaOnFirstGesture() {
        const ctx = unlockAudioSync();
        if (ctx && ctx.state === "running") {
            if (state.tamburaEnabled && !state.tamburaRunning) {
                startTambura();
            }
            document.removeEventListener("touchend", bootTamburaOnFirstGesture);
            document.removeEventListener("click", bootTamburaOnFirstGesture);
            document.removeEventListener("keydown", bootTamburaOnFirstGesture);
        }
    }
    document.addEventListener("touchend", bootTamburaOnFirstGesture);
    document.addEventListener("click", bootTamburaOnFirstGesture);
    document.addEventListener("keydown", bootTamburaOnFirstGesture);

    if (exerciseSelect) {
        exerciseSelect.addEventListener("change", (e) => {
            unlockAudioSync();
            const wasPlaying = state.isPlaying;
            stopAll();
            resetRandomPlayed();
            selectExercise(Number(e.target.value), false);
            if (wasPlaying) startWithCountdown();
        });
    }

    if (prevBtn) {
        prevBtn.addEventListener("click", () => {
            unlockAudioSync();
            const wasPlaying = state.isPlaying;
            stopAll();
            resetRandomPlayed();
            selectExercise(state.currentExerciseIdx - 1, false);
            if (wasPlaying) startWithCountdown();
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener("click", () => {
            unlockAudioSync();
            const wasPlaying = state.isPlaying;
            const targetIdx =
                state.playalongMode !== "master" && state.orderMode === "random"
                    ? getNextExerciseIndex()
                    : state.currentExerciseIdx + 1;
            stopAll();
            resetRandomPlayed();
            selectExercise(targetIdx, false);
            if (wasPlaying) startWithCountdown();
        });
    }

    if (speedGroup) {
        speedGroup.addEventListener("click", (e) => {
            const btn = e.target.closest(".seg-btn");
            if (!btn) return;
            unlockAudioSync();
            speedGroup.querySelectorAll(".seg-btn").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            state.speedSec = Number(btn.dataset.speed);
            stopActiveVoice();

            if (state.isCountingDown) {
                if (countdownSub) {
                    countdownSub.textContent =
                        "Starting at Line " + (state.lineIdx + 1) + ", Beat " + (state.beatIdx + 1) + " (Pace: " + state.speedSec + " s)";
                }
            } else if (state.isPlaying && state.gapTimerId === null && state.scrollRafId === null) {
                beginImmediatePlayback();
            }
        });
    }

    if (orderGroup) {
        orderGroup.addEventListener("click", (e) => {
            const btn = e.target.closest(".seg-btn");
            if (!btn) return;
            orderGroup.querySelectorAll(".seg-btn").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            state.orderMode = btn.dataset.order;
            resetRandomPlayed();
        });
    }

    function syncAutoAdvanceUI() {
        if (autoAdvanceCheckbox) autoAdvanceCheckbox.checked = state.autoAdvance;
        if (mobileAutoAdvanceCheckbox) mobileAutoAdvanceCheckbox.checked = state.autoAdvance;
    }

    function setAutoAdvance(enabled) {
        state.autoAdvance = Boolean(enabled);
        syncAutoAdvanceUI();
    }

    if (autoAdvanceCheckbox) {
        autoAdvanceCheckbox.addEventListener("change", (e) => {
            setAutoAdvance(e.target.checked);
        });
    }
    if (mobileAutoAdvanceCheckbox) {
        mobileAutoAdvanceCheckbox.addEventListener("change", (e) => {
            setAutoAdvance(e.target.checked);
        });
    }
    syncAutoAdvanceUI();

    function handlePlayPauseToggle() {
        unlockAudioSync();
        if (state.isPlaying || state.isCountingDown) {
            stopAll();
        } else {
            startWithCountdown();
        }
    }

    if (playPauseBtn) playPauseBtn.addEventListener("click", handlePlayPauseToggle);
    if (mobilePlayBtn) mobilePlayBtn.addEventListener("click", handlePlayPauseToggle);

    if (restartBtn) {
        restartBtn.addEventListener("click", () => {
            unlockAudioSync();
            const wasActive = state.isPlaying || state.isCountingDown;
            stopAll();
            state.lineIdx = 0;
            state.beatIdx = 0;
            updateHighlight(true, true);
            if (wasActive) startWithCountdown();
        });
    }

    document.addEventListener("keydown", (e) => {
        if (state.currentView !== "playalong") return;
        if (e.target.tagName === "SELECT" || e.target.tagName === "INPUT") return;
        if (e.code === "Space") {
            e.preventDefault();
            handlePlayPauseToggle();
        } else if (e.code === "ArrowRight") {
            if (nextBtn) nextBtn.click();
        } else if (e.code === "ArrowLeft") {
            if (prevBtn) prevBtn.click();
        }
    });

    // Boot
    initApp();
})();