const modal = document.getElementById("inspector");
    const imgEl = document.getElementById("inspector-img");
    const titleEl = document.getElementById("inspector-title");
    const zoomReadout = document.getElementById("zoom-readout");
    const toggleBtn = document.getElementById("toggle-mode");
    const openRaw = document.getElementById("open-raw");

    let zoom = 1;
    let currentSrc = "";
    let altSrc = "";
    let altLabel = "SWITCH";

    function applyZoom() {
      imgEl.style.transform = `scale(${zoom})`;
      zoomReadout.textContent = `${Math.round(zoom * 100)}%`;
    }

    function openInspector(src, title, nextAltSrc, nextAltLabel) {
      currentSrc = src;
      altSrc = nextAltSrc || "";
      altLabel = nextAltLabel || "SWITCH";
      zoom = 1;
      imgEl.src = currentSrc;
      titleEl.textContent = title;
      openRaw.href = currentSrc;
      toggleBtn.textContent = altLabel;
      toggleBtn.style.display = altSrc ? "inline-block" : "none";
      applyZoom();
      modal.classList.add("open");
    }

    function closeInspector() {
      modal.classList.remove("open");
      imgEl.src = "";
    }

    document.querySelectorAll("[data-inspect]").forEach((el) => {
      el.addEventListener("click", () => {
        openInspector(el.src, el.dataset.title, el.dataset.altSrc, el.dataset.altLabel);
      });
    });

    document.querySelectorAll("[data-trigger]").forEach((btn) => {
      btn.addEventListener("click", () => {
        openInspector(btn.dataset.trigger, btn.dataset.title, btn.dataset.altSrc, btn.dataset.altLabel);
      });
    });

    document.getElementById("zoom-in").addEventListener("click", () => {
      zoom = Math.min(3, +(zoom + 0.25).toFixed(2));
      applyZoom();
    });

    document.getElementById("zoom-out").addEventListener("click", () => {
      zoom = Math.max(0.5, +(zoom - 0.25).toFixed(2));
      applyZoom();
    });

    document.getElementById("zoom-reset").addEventListener("click", () => {
      zoom = 1;
      applyZoom();
    });

    toggleBtn.addEventListener("click", () => {
      if (!altSrc) return;
      const prev = currentSrc;
      currentSrc = altSrc;
      altSrc = prev;
      imgEl.src = currentSrc;
      openRaw.href = currentSrc;
      toggleBtn.textContent = currentSrc.includes("animation") ? "VIEW BLUEPRINT" : "VIEW MOTION";
    });

    document.getElementById("close-modal").addEventListener("click", closeInspector);
    document.getElementById("modal-stage").addEventListener("click", (e) => {
      if (e.target.id === "modal-stage") closeInspector();
    });
    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && modal.classList.contains("open")) closeInspector();
    });
    // --- Synchronized Web Audio Engine (Zero Dependencies) ---
    const TELEMETRY = [
      { phase: "DAWN",      el: 8.0,  bpm: 58,  load: 0.18 },
      { phase: "WARMUP",    el: 22.0, bpm: 82,  load: 0.36 },
      { phase: "ASCENT",    el: 44.5, bpm: 118, load: 0.65 },
      { phase: "PEAK",      el: 68.0, bpm: 158, load: 0.94 },
      { phase: "ZENITH",    el: 78.5, bpm: 164, load: 0.98 },
      { phase: "ENDURANCE", el: 58.0, bpm: 134, load: 0.76 },
      { phase: "DRIFT",     el: 32.0, bpm: 96,  load: 0.44 },
      { phase: "DUSK",      el: 10.0, bpm: 62,  load: 0.20 }
    ];
    const CYCLE_MS = 10000;
    const audioBtn = document.getElementById("audio-toggle");
    const modalAudioBtn = document.getElementById("modal-audio-toggle");
    const volSlider = document.getElementById("volume-slider");
    let currentVolume = parseFloat(volSlider.value);

    function setAudioLabels(text, isActive) {
      audioBtn.textContent = text;
      modalAudioBtn.textContent = text;
      audioBtn.classList.toggle("active", isActive);
      modalAudioBtn.classList.toggle("active", isActive);
    }

    let audioCtx = null;
    let masterGain = null;
    let droneOsc = null;
    let filterNode = null;
    let audioOn = false;
    let rafId = null;
    let startTime = 0;
    let nextBeatTime = 0;

    function triggerHeartbeat(bpm, load) {
      if (!audioCtx || !audioOn) return;
      const now = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(68 + load * 26, now);
      osc.frequency.exponentialRampToValueAtTime(34, now + 0.14);

      const peak = 0.08 + load * 0.14;
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(peak, now + 0.015);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.18);

      osc.connect(gain);
      gain.connect(masterGain);
      osc.start(now);
      osc.stop(now + 0.2);
    }

    function updateAudioLoop(ts) {
      if (!audioOn) return;
      const elapsed = (ts - startTime) % CYCLE_MS;
      const progress = elapsed / CYCLE_MS;
      const scaled = progress * TELEMETRY.length;
      const idx = Math.floor(scaled) % TELEMETRY.length;
      const nextIdx = (idx + 1) % TELEMETRY.length;
      const frac = scaled - Math.floor(scaled);

      const cur = TELEMETRY[idx];
      const nxt = TELEMETRY[nextIdx];
      const el = cur.el + (nxt.el - cur.el) * frac;
      const bpm = cur.bpm + (nxt.bpm - cur.bpm) * frac;
      const load = cur.load + (nxt.load - cur.load) * frac;

      // Solar elevation -> drone frequency (110 Hz to 240 Hz)
      const now = audioCtx.currentTime;
      const freq = 110 + (el / 80) * 130;
      droneOsc.frequency.setTargetAtTime(freq, now, 0.08);
      filterNode.frequency.setTargetAtTime(220 + load * 900, now, 0.08);

      // BPM -> rhythmic pulse
      const beatIntervalMs = 60000 / bpm;
      if (ts >= nextBeatTime) {
        triggerHeartbeat(bpm, load);
        nextBeatTime = ts + beatIntervalMs;
      }

      setAudioLabels(`AUDIO: ${cur.phase}`, true);
      rafId = requestAnimationFrame(updateAudioLoop);
    }

    function startAudio() {
      if (!audioCtx) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        audioCtx = new AudioContext();
        masterGain = audioCtx.createGain();
        masterGain.gain.value = 0.25;

        filterNode = audioCtx.createBiquadFilter();
        filterNode.type = "lowpass";
        filterNode.frequency.value = 320;
        filterNode.Q.value = 3.5;

        droneOsc = audioCtx.createOscillator();
        droneOsc.type = "triangle";
        droneOsc.frequency.value = 110;

        droneOsc.connect(filterNode);
        filterNode.connect(masterGain);
        masterGain.connect(audioCtx.destination);
        droneOsc.start();
      }
      if (audioCtx.state === "suspended") audioCtx.resume();
      masterGain.gain.setTargetAtTime(currentVolume, audioCtx.currentTime, 0.08);
      audioOn = true;
      setAudioLabels("AUDIO: ON", true);
      startTime = performance.now();
      nextBeatTime = startTime;
      rafId = requestAnimationFrame(updateAudioLoop);
    }

    function stopAudio() {
      audioOn = false;
      if (rafId) cancelAnimationFrame(rafId);
      if (masterGain && audioCtx) {
        masterGain.gain.setTargetAtTime(0.0001, audioCtx.currentTime, 0.08);
      }
      setAudioLabels("AUDIO: OFF", false);
    }

    function toggleAudio() {
      if (audioOn) stopAudio();
      else startAudio();
    }

    audioBtn.addEventListener("click", toggleAudio);
    modalAudioBtn.addEventListener("click", toggleAudio);
    volSlider.addEventListener("input", () => {
      currentVolume = parseFloat(volSlider.value);
      if (audioOn && masterGain && audioCtx) {
        masterGain.gain.setTargetAtTime(currentVolume, audioCtx.currentTime, 0.04);
      }
    });
    // --- Project 02: Pipeline-to-Motion Data-Pulse Engine ---
    const p2AudioBtn = document.getElementById("p2-audio-toggle");
    const P2_STAGES = [
      { stage: "INGEST",    freq: 440, delayMs: 0 },
      { stage: "TRANSFORM", freq: 523.25, delayMs: 450 },
      { stage: "VALIDATE",  freq: 659.25, delayMs: 900 },
      { stage: "RENDER",    freq: 783.99, delayMs: 1350 },
      { stage: "PUBLISH",   freq: 987.77, delayMs: 1850 }
    ];
    const P2_CYCLE_MS = 2600;
    let p2AudioOn = false;
    let p2TimerId = null;

    function ensureAudioContext() {
      if (!audioCtx) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        audioCtx = new AudioContext();
        masterGain = audioCtx.createGain();
        masterGain.gain.value = currentVolume;

        filterNode = audioCtx.createBiquadFilter();
        filterNode.type = "lowpass";
        filterNode.frequency.value = 320;
        filterNode.Q.value = 3.5;

        droneOsc = audioCtx.createOscillator();
        droneOsc.type = "triangle";
        droneOsc.frequency.value = 110;

        droneOsc.connect(filterNode);
        filterNode.connect(masterGain);
        masterGain.connect(audioCtx.destination);
        droneOsc.start();
        // Mute drone initially if only P2 pulse is running
        if (!audioOn) filterNode.frequency.value = 0;
      }
      if (audioCtx.state === "suspended") audioCtx.resume();
    }

    function playDataBlip(freq) {
      if (!audioCtx || !p2AudioOn) return;
      const now = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();

      osc.type = "sine";
      osc.frequency.setValueAtTime(freq, now);
      osc.frequency.exponentialRampToValueAtTime(freq * 1.12, now + 0.045);

      const peak = Math.max(0.02, currentVolume * 0.45);
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.linearRampToValueAtTime(peak, now + 0.008);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.09);

      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.1);
    }

    function runP2Cycle() {
      if (!p2AudioOn) return;
      P2_STAGES.forEach((s) => {
        setTimeout(() => {
          if (!p2AudioOn) return;
          playDataBlip(s.freq);
          p2AudioBtn.textContent = `PULSE: ${s.stage}`;
        }, s.delayMs);
      });
    }

    function startP2Audio() {
      ensureAudioContext();
      p2AudioOn = true;
      p2AudioBtn.classList.add("active");
      runP2Cycle();
      p2TimerId = setInterval(runP2Cycle, P2_CYCLE_MS);
    }

    function stopP2Audio() {
      p2AudioOn = false;
      if (p2TimerId) clearInterval(p2TimerId);
      p2AudioBtn.classList.remove("active");
      p2AudioBtn.textContent = "PULSE: OFF";
    }

    if (p2AudioBtn) {
      p2AudioBtn.addEventListener("click", () => {
        if (p2AudioOn) stopP2Audio();
        else startP2Audio();
      });
    }
    // --- Unified Inspector Modal Audio Sync (Project 01 <-> Project 02) ---
    let activeModalProject = "helio"; // "helio" | "pipeline"

    function detectProjectFromSrc(src) {
      if (src && src.includes("pipeline-to-motion")) return "pipeline";
      return "helio";
    }

    function syncModalAudioButton() {
      const mBtn = document.getElementById("modal-audio-toggle");
      if (!mBtn) return;
      if (activeModalProject === "pipeline") {
        mBtn.classList.toggle("active", p2AudioOn);
        mBtn.textContent = p2AudioOn
          ? (p2AudioBtn ? p2AudioBtn.textContent : "PULSE: ON")
          : "PULSE: OFF";
      } else {
        mBtn.classList.toggle("active", audioOn);
        mBtn.textContent = audioOn
          ? (audioBtn ? audioBtn.textContent : "AUDIO: ON")
          : "AUDIO: OFF";
      }
    }

    // Hook into modal image changes so opening or switching SVGs updates the target engine
    const modalImgEl = document.getElementById("modal-img");
    if (modalImgEl) {
      const srcObserver = new MutationObserver(() => {
        activeModalProject = detectProjectFromSrc(modalImgEl.getAttribute("src") || "");
        syncModalAudioButton();
      });
      srcObserver.observe(modalImgEl, { attributes: true, attributeFilter: ["src"] });
    }

    // Replace modal audio button click handler so it routes to the active project engine
    const oldModalAudioBtn = document.getElementById("modal-audio-toggle");
    if (oldModalAudioBtn) {
      const newModalAudioBtn = oldModalAudioBtn.cloneNode(true);
      oldModalAudioBtn.parentNode.replaceChild(newModalAudioBtn, oldModalAudioBtn);

      newModalAudioBtn.addEventListener("click", () => {
        if (activeModalProject === "pipeline") {
          if (typeof audioOn !== "undefined" && audioOn && typeof stopAudio === "function") {
            stopAudio();
          }
          if (p2AudioOn) stopP2Audio();
          else startP2Audio();
        } else {
          if (p2AudioOn) stopP2Audio();
          if (typeof audioOn !== "undefined" && audioOn) {
            if (typeof stopAudio === "function") stopAudio();
          } else {
            if (typeof startAudio === "function") startAudio();
          }
        }
        syncModalAudioButton();
      });
    }

    // Keep modal button label in sync while Project 02 cycles through stages
    const origRunP2Cycle = runP2Cycle;
    runP2Cycle = function () {
      if (!p2AudioOn) return;
      P2_STAGES.forEach((s) => {
        setTimeout(() => {
          if (!p2AudioOn) return;
          playDataBlip(s.freq);
          if (p2AudioBtn) p2AudioBtn.textContent = `PULSE: ${s.stage}`;
          if (activeModalProject === "pipeline") syncModalAudioButton();
        }, s.delayMs);
      });
    };

// --- JAKO Vault Achromatic Theme Switcher ---
(function initAchromaticToggle() {
  const trigger = document.getElementById("acromatic-toggle-trigger");
  if (!trigger) return;

  trigger.addEventListener("click", (e) => {
    e.stopPropagation();
    const htmlNode = document.documentElement;
    const currentTheme = htmlNode.getAttribute("data-theme") || "dark";
    const nextTheme = currentTheme === "dark" ? "white" : "dark";
    htmlNode.setAttribute("data-theme", nextTheme);
    if (navigator.vibrate) navigator.vibrate([20, 10]);
  });
})();
