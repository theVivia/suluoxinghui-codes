/**
 * UEG Motion Language Runtime (JS / Canvas 1:1 实时预览引擎)
 * 与生成的 Minecraft 1.21.1 UegMotion.java / UegPrimitives.java 保持数学与像素完全一致。
 */

window.UegMotionRuntime = (() => {
  function clamp01(v) {
    return Math.max(0, Math.min(1, v));
  }

  function heartbeat(phase) {
    const p = phase - Math.floor(phase);
    if (p < 0.12) return 0.25 + 0.75 * (p / 0.12);
    if (p < 0.24) return 1.0 - 0.65 * ((p - 0.12) / 0.12);
    if (p < 0.36) return 0.35 + 0.65 * ((p - 0.24) / 0.12);
    if (p < 0.58) return 1.0 - 0.75 * ((p - 0.36) / 0.22);
    return 0.25;
  }

  function ease(curve, t) {
    const x = clamp01(t);
    switch (curve) {
      case "linear":
        return x;
      case "ease_out_cubic": {
        const inv = 1 - x;
        return 1 - inv * inv * inv;
      }
      case "quantized_step":
        return Math.floor(x * 8) / 8;
      case "heartbeat":
        return heartbeat(x);
      case "ease_out_expo":
      default:
        return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
    }
  }

  function hexToRgba(hex, alpha = 1) {
    const clean = (hex || "#29D3FF").replace("#", "");
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    return `rgba(${r},${g},${b},${alpha})`;
  }

  function drawCornerBrackets(ctx, x, y, w, h, len, color) {
    ctx.fillStyle = color;
    const x1 = x + w - 1;
    const y1 = y + h - 1;
    ctx.fillRect(x, y, len, 1);
    ctx.fillRect(x, y, 1, len);
    ctx.fillRect(x1 - len + 1, y, len, 1);
    ctx.fillRect(x1, y, 1, len);
    ctx.fillRect(x, y1, len, 1);
    ctx.fillRect(x, y1 - len + 1, 1, len);
    ctx.fillRect(x1 - len + 1, y1, len, 1);
    ctx.fillRect(x1, y1 - len + 1, 1, len);
  }

  // 3x5 极简工业等宽点阵字库（与 generator/texture_gen.py 完全一致）
  const FONT_3X5 = {
    A: ["010", "101", "111", "101", "101"],
    B: ["110", "101", "110", "101", "110"],
    C: ["011", "100", "100", "100", "011"],
    D: ["110", "101", "101", "101", "110"],
    E: ["111", "100", "110", "100", "111"],
    F: ["111", "100", "110", "100", "100"],
    G: ["011", "100", "101", "101", "011"],
    H: ["101", "101", "111", "101", "101"],
    I: ["111", "010", "010", "010", "111"],
    J: ["001", "001", "001", "101", "010"],
    K: ["101", "101", "110", "101", "101"],
    L: ["100", "100", "100", "100", "111"],
    M: ["101", "111", "111", "101", "101"],
    N: ["110", "101", "101", "101", "101"],
    O: ["010", "101", "101", "101", "010"],
    P: ["110", "101", "110", "100", "100"],
    Q: ["010", "101", "101", "111", "001"],
    R: ["110", "101", "110", "101", "101"],
    S: ["011", "100", "010", "001", "110"],
    T: ["111", "010", "010", "010", "010"],
    U: ["101", "101", "101", "101", "111"],
    V: ["101", "101", "101", "101", "010"],
    W: ["101", "101", "111", "111", "101"],
    X: ["101", "101", "010", "101", "101"],
    Y: ["101", "101", "010", "010", "010"],
    Z: ["111", "001", "010", "100", "111"],
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"],
    "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"],
    "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "110"],
    "-": ["000", "000", "111", "000", "000"],
    "/": ["001", "001", "010", "100", "100"],
    ".": ["000", "000", "000", "000", "010"],
    ":": ["000", "010", "000", "010", "000"],
    "+": ["000", "010", "111", "010", "000"],
    "=": ["000", "111", "000", "111", "000"],
    "%": ["101", "001", "010", "100", "101"],
    " ": ["000", "000", "000", "000", "000"],
    "_": ["000", "000", "000", "000", "111"],
  };

  function drawPixelText(ctx, text, x, y, w, align, color) {
    const str = String(text || "").toUpperCase();
    if (!str.length) return;
    const textW = str.length * 4 - 1;
    let cx = x;
    if (align === "center") {
      cx = Math.round(x + (w - textW) / 2);
    } else if (align === "right") {
      cx = x + w - textW;
    }
    const baseY = y + 1;
    ctx.fillStyle = color;
    for (let idx = 0; idx < str.length; idx++) {
      const glyph = FONT_3X5[str[idx]] || FONT_3X5[" "];
      for (let r = 0; r < 5; r++) {
        const row = glyph[r];
        for (let c = 0; c < 3; c++) {
          if (row[c] === "1") {
            ctx.fillRect(cx + c, baseY + r, 1, 1);
          }
        }
      }
      cx += 4;
    }
  }

  function compactNum(val) {
    const n = Math.round(Number(val) || 0);
    if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1).replace(/\.0$/, "")}M`;
    if (n >= 10_000) return `${(n / 1_000).toFixed(1).replace(/\.0$/, "")}K`;
    return String(n);
  }

  function formatTelemetry(template, sim) {
    const energyMax = sim.energy_max || 30000;
    const energyNow = Math.round((sim.energy || 0) * energyMax);
    const fluidMb = Math.round((sim.fluid || 0) * (sim.fluid_max || 8000));
    return String(template || "")
      .replace(/\{progress_pct\}/g, String(Math.round((sim.progress || 0) * 100)))
      .replace(/\{progress_2_pct\}/g, String(Math.round((sim.progress_2 || 0) * 100)))
      .replace(/\{energy_pct\}/g, String(Math.round((sim.energy || 0) * 100)))
      .replace(/\{energy_now\}/g, compactNum(energyNow))
      .replace(/\{energy_max\}/g, compactNum(energyMax))
      .replace(/\{fluid_mb\}/g, String(fluidMb))
      .replace(/\{burn_pct\}/g, String(Math.round((sim.burn || 0) * 100)))
      .replace(/\{power_rate\}/g, compactNum(sim.power_rate || 0))
      .replace(/\{altitude_y\}/g, String(Math.round(sim.altitude_y || 64)));
  }

  function getBoundRatio(bind, sim) {
    if (typeof bind === "string" && bind.startsWith("lane_")) {
      const idx = parseInt(bind.slice(5), 10) || 0;
      if (idx === 0) return clamp01(sim.progress || 0);
      if (idx === 1) return clamp01(sim.progress_2 || sim.progress || 0);
      const stagger = [0, 0.25, 0.5, 0.72, 0.16, 0.42, 0.65];
      return clamp01(((sim.progress || 0) + stagger[idx % stagger.length]) % 1);
    }
    switch (bind) {
      case "progress_2":
        return clamp01(sim.progress_2 || 0);
      case "energy":
        return clamp01(sim.energy || 0);
      case "fluid":
        return clamp01(sim.fluid || 0);
      case "burn":
        return clamp01(sim.burn || 0);
      case "altitude_y":
        return clamp01((sim.altitude_y || 64) / 320);
      case "progress":
      default:
        return clamp01(sim.progress || 0);
    }
  }

  function drawSegmentedEnergyBar(ctx, wg, ratio, pal, motion, nowMs) {
    const { x, y, w, h } = wg;
    const segH = 3;
    const gap = 1;
    const innerTop = y + 2;
    const innerBot = y + h - 2;
    const innerH = Math.max(1, innerBot - innerTop);
    const fillTop = innerBot - Math.round(innerH * ratio);
    const waveSpeed = motion.flow?.energy_wave_speed ?? 1.6;
    const wavePhase = (nowMs / 1000) * waveSpeed;

    let segIndex = 0;
    for (let sy = innerBot - segH; sy >= innerTop; sy -= segH + gap) {
      if (sy + segH <= fillTop) {
        segIndex++;
        continue;
      }
      const norm = 1 - (sy - innerTop) / innerH;
      const baseColor = norm < 0.25 ? pal.energy_low : norm < 0.78 ? pal.energy_mid : pal.energy_high;
      ctx.fillStyle = baseColor;
      ctx.fillRect(x + 2, sy, w - 4, segH);

      const wave = 0.5 + 0.5 * Math.sin(wavePhase * Math.PI * 2 - segIndex * 0.7);
      if (wave > 0.75 && ratio > 0.02) {
        ctx.fillStyle = "rgba(255,255,255,0.45)";
        ctx.fillRect(x + 2, sy, w - 4, 1);
      }
      segIndex++;
    }

    if (ratio > 0.01) {
      const cursorY = Math.max(innerTop, Math.min(innerBot - 1, fillTop));
      ctx.fillStyle = pal.accent_secondary;
      ctx.fillRect(x + 1, cursorY, w - 2, 1);
    }
  }

  function drawFluidTank(ctx, wg, ratio, pal, motion, nowMs) {
    if (ratio <= 0.005) return;
    const { x, y, w, h } = wg;
    const innerW = Math.max(1, w - 4);
    const innerH = Math.max(1, h - 4);
    const fillH = Math.max(2, Math.round(innerH * ratio));
    const baseBottom = y + h - 2;
    const surfaceY = baseBottom - fillH;

    ctx.fillStyle = hexToRgba(pal.fluid_primary, 0.78);
    ctx.fillRect(x + 2, surfaceY, innerW, fillH);

    const speed = motion.flow?.fluid_wave_speed ?? 2.2;
    const t = (nowMs / 1000) * speed * 4.0;
    ctx.fillStyle = pal.fluid_secondary;
    for (let dx = 0; dx < innerW; dx++) {
      const dy = Math.round(Math.sin(t + dx * 0.65));
      const py = Math.max(y + 2, Math.min(baseBottom - 1, surfaceY + dy));
      ctx.fillRect(x + 2 + dx, py, 1, 1);
    }
  }

  function drawProgressIndicator(ctx, wg, ratio, pal, motion, nowMs) {
    const { x, y, w, h } = wg;
    const style = wg.style || "chevron_arrow";
    const pulsePeriod = Math.max(100, motion.flow?.pulse_period_ms ?? 1100);
    const pulsePhase = (nowMs % pulsePeriod) / pulsePeriod;
    const stepMs = Math.max(40, motion.flow?.chevron_step_ms ?? 170);

    if (style === "vertical_flow") {
      const midX = x + Math.floor(w / 2);
      const innerH = Math.max(1, h - 2);
      const fillH = Math.round(innerH * ratio);
      if (fillH > 0) {
        ctx.fillStyle = pal.accent_primary;
        ctx.fillRect(midX - 2, y + 1, 4, fillH);
        const pulseY = y + 1 + Math.round(pulsePhase * Math.max(1, fillH - 1));
        ctx.fillStyle = pal.accent_secondary;
        ctx.fillRect(midX - 3, pulseY, 6, 1);
      }
      return;
    }

    const fillW = Math.round((w - 4) * ratio);
    const midY = y + Math.floor(h / 2);

    if (fillW > 0) {
      ctx.fillStyle = pal.accent_primary;
      ctx.fillRect(x + 2, y + h - 4, fillW, 2);
    }

    if (style === "crusher_jaws") {
      const bite = ratio > 0 ? 0.5 + 0.5 * Math.sin(pulsePhase * Math.PI * 4) : 0;
      const offset = Math.round(bite * 3);
      for (let tx = x + 6; tx < x + w - 8; tx += 8) {
        ctx.fillStyle = pal.accent_primary;
        ctx.fillRect(tx, y + 2 + offset, 4, 3);
        ctx.fillStyle = pal.accent_secondary;
        ctx.fillRect(tx + 3, y + h - 6 - offset, 4, 3);
      }
    } else if (style === "press_piston") {
      const stroke = Math.round(ratio * Math.max(1, Math.floor(h / 2) - 4));
      ctx.fillStyle = pal.accent_primary;
      ctx.fillRect(x + 4, y + 2, w - 8, 2 + stroke);
      ctx.fillStyle = pal.accent_secondary;
      ctx.fillRect(x + 4, y + h - 4 - stroke, w - 8, 2 + stroke);
    } else if (style === "gear_mesh") {
      const phase = Math.floor(nowMs / stepMs) % 4;
      for (let gx = x + 4 + phase; gx < x + w - 5; gx += 6) {
        ctx.fillStyle = pal.accent_primary;
        ctx.fillRect(gx, midY - 3, 3, 3);
        ctx.fillStyle = pal.accent_secondary;
        ctx.fillRect(gx + 2, midY + 1, 3, 2);
      }
    } else if (style === "coil_wind") {
      const turns = Math.max(3, Math.floor((w - 8) / 4));
      const activeTurns = Math.round(turns * ratio);
      const totalW = turns * 4 - 2;
      const startX = x + Math.max(3, Math.floor((w - totalW) / 2));
      for (let i = 0; i < turns; i++) {
        ctx.fillStyle = i < activeTurns ? pal.accent_primary : pal.border_dim;
        ctx.fillRect(startX + i * 4, y + 3, 2, h - 7);
      }
    } else if (style === "furnace_heat") {
      const bars = Math.max(4, Math.floor((w - 6) / 5));
      const lit = Math.round(bars * ratio);
      const totalW = bars * 5 - 2;
      const startX = x + Math.max(3, Math.floor((w - totalW) / 2));
      for (let i = 0; i < bars; i++) {
        ctx.fillStyle = i < lit ? (i > bars * 0.7 ? pal.energy_high : pal.accent_primary) : pal.border_dim;
        ctx.fillRect(startX + i * 5, y + 3, 3, h - 8);
      }
    } else if (style === "alloy_merge") {
      ctx.fillStyle = pal.accent_primary;
      ctx.fillRect(x + 2, midY - 1, fillW, 2);
      if (ratio > 0.01) {
        const px = x + 2 + Math.round(pulsePhase * Math.max(1, w - 8));
        ctx.fillStyle = pal.accent_secondary;
        ctx.fillRect(px, midY - 2, Math.min(5, x + w - 2 - px), 4);
      }
    } else {
      const count = Math.max(1, Math.floor((w - 6) / 6));
      const activeStep = Math.floor(nowMs / stepMs) % (count + 2);
      const totalW = count * 6 - 2;
      const startX = x + Math.max(3, Math.floor((w - totalW) / 2));
      for (let i = 0; i < count; i++) {
        const cx = startX + i * 6;
        const filled = i / count < ratio;
        const pulse = ratio > 0.01 && i === activeStep;
        ctx.fillStyle = pulse ? pal.accent_secondary : filled ? pal.accent_primary : pal.border_dim;
        ctx.fillRect(cx, midY - 3, 2, 2);
        ctx.fillRect(cx + 2, midY - 1, 2, 2);
        ctx.fillRect(cx, midY + 1, 2, 2);
      }
    }
  }

  function sampleOscilloscope(col, cycle, mode) {
    if (mode === "wind") {
      const phase = (cycle % 17) * 0.9;
      return (
        Math.sin(col * 0.16 + phase) * 0.55 +
        Math.sin(col * 0.37 - phase * 0.7) * 0.32 +
        Math.cos(col * 0.08 + phase * 1.3) * 0.13
      );
    }
    if (mode === "mechanical") {
      const p = (((col + ((cycle * 2) % 16)) % 16) + 16) % 16;
      const u = p / 16;
      if (u < 0.25) return 0.82;
      if (u < 0.42) return -0.38;
      if (u < 0.55) return 0.18;
      return 0;
    }
    const p = (((col + ((cycle * 3) % 22)) % 22) + 22) % 22;
    const u = p / 22;
    const gain = 0.86 + 0.14 * Math.sin(cycle * 1.7);
    let raw = 0;
    if (u < 0.26 || u > 0.7) raw = 0;
    else if (u < 0.34) raw = -0.24 * Math.sin(((u - 0.26) / 0.08) * Math.PI);
    else if (u < 0.45) raw = Math.sin(((u - 0.34) / 0.11) * Math.PI);
    else if (u < 0.55) raw = -0.62 * Math.sin(((u - 0.45) / 0.1) * Math.PI);
    else raw = 0.26 * Math.sin(((u - 0.55) / 0.15) * Math.PI);
    return raw * gain;
  }

  function drawWaveform(ctx, wg, ratio, pal, nowMs) {
    const { x, y, w, h } = wg;
    const innerW = w - 4;
    if (innerW <= 4) return;
    const midY = y + Math.floor(h / 2);
    const minY = y + 2;
    const maxY = y + h - 3;
    const maxAmp = Math.max(2, Math.floor(h / 2) - 3);
    const amp = Math.max(0.08, ratio) * maxAmp;
    const mode = wg.mode || "electric";

    const sweepPeriodMs = 1500;
    const cycle = Math.floor(nowMs / sweepPeriodMs);
    const headDx = Math.max(0, Math.min(innerW - 1, Math.floor(((nowMs % sweepPeriodMs) / sweepPeriodMs) * innerW)));
    const gapW = Math.max(3, Math.floor(innerW / 10));
    const traceSpan = Math.max(1, innerW - gapW);

    let hasPrev = false;
    let prevY = midY;
    let headY = midY;

    for (let i = 0; i < innerW; i++) {
      const age = (headDx - i + innerW) % innerW;
      if (age >= traceSpan) {
        hasPrev = false;
        continue;
      }
      const colCycle = i <= headDx ? cycle : cycle - 1;
      const sample = sampleOscilloscope(i, colCycle, mode);
      const py = Math.max(minY, Math.min(maxY, midY - Math.round(sample * amp)));
      if (i === headDx) headY = py;

      const decay = 1 - age / traceSpan;
      const alpha = 0.2 + 0.8 * decay * decay;
      ctx.fillStyle = hexToRgba(pal.accent_primary, alpha);

      const segTop = hasPrev && i !== headDx + 1 ? Math.min(prevY, py) : py;
      const segBot = hasPrev && i !== headDx + 1 ? Math.max(prevY, py) : py;
      ctx.fillRect(x + 2 + i, segTop, 1, segBot - segTop + 1);

      prevY = py;
      hasPrev = true;
    }

    const hx = x + 2 + headDx;
    ctx.fillStyle = hexToRgba(pal.accent_secondary, 0.16);
    ctx.fillRect(hx, minY, 1, maxY - minY + 1);
    const gx0 = Math.max(x + 2, hx - 1);
    const gy0 = Math.max(minY, headY - 1);
    const gx1 = Math.min(x + w - 2, hx + 2);
    const gy1 = Math.min(maxY + 1, headY + 2);
    ctx.fillStyle = hexToRgba(pal.accent_secondary, 0.55);
    ctx.fillRect(gx0, gy0, gx1 - gx0, gy1 - gy0);
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(hx, headY, 1, 1);
  }

  function drawStatusBeacon(ctx, wg, status, pal, motion, nowMs) {
    const { x, y, w, h } = wg;
    const colorMap = {
      active: pal.accent_primary,
      full: pal.status_ok,
      warning: pal.status_warn,
      alert: pal.status_alert,
      idle: pal.status_idle,
    };
    const col = colorMap[status] || pal.status_idle;
    const period =
      status === "alert" || status === "warning"
        ? motion.beacon?.alert_period_ms ?? 500
        : status === "active" || status === "full"
        ? motion.beacon?.active_period_ms ?? 1100
        : motion.beacon?.idle_period_ms ?? 2400;
    const phase = (nowMs % Math.max(100, period)) / Math.max(100, period);
    const intensity =
      status === "alert" ? heartbeat(phase) : 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(phase * Math.PI * 2));

    ctx.fillStyle = hexToRgba(col, intensity);
    ctx.fillRect(x + 2, y + 2, 5, Math.max(3, h - 4));
    ctx.fillStyle = `rgba(255,255,255,${intensity * 0.85})`;
    ctx.fillRect(x + 3, y + 3, 2, 2);
    ctx.fillStyle = hexToRgba(col, 0.35 + 0.5 * intensity);
    ctx.fillRect(x + 9, y + 3, Math.max(2, w - 11), Math.max(2, h - 6));
  }

  // 槽位物品模拟像素小图标（在工作台开启「模拟物品」时渲染，用于检查数字是否遮挡文字）
  const MOCK_ITEMS = {
    ore: { fill: "#7d8794", speck: "#e6a455", count: "27" },
    fuel: { fill: "#282c34", speck: "#ff7a1a", count: "32" },
    ingot: { fill: "#c9d4e0", speck: "#ffffff", count: "16" },
    output: { fill: "#72d8ff", speck: "#e6faff", count: "64" },
    catalyst: { fill: "#d93648", speck: "#ff8c9a", count: "8" },
    fluid: { fill: "#4ac8f5", speck: "#dcf8ff", count: "4" },
    input: { fill: "#9da9b8", speck: "#ffd166", count: "32" },
  };

  function drawMockItem(ctx, wg) {
    const style = MOCK_ITEMS[wg.role] || MOCK_ITEMS.input;
    const ix = wg.x + 3;
    const iy = wg.y + 3;
    ctx.fillStyle = style.fill;
    ctx.fillRect(ix + 1, iy + 2, 10, 8);
    ctx.fillRect(ix + 2, iy + 1, 8, 10);
    ctx.fillStyle = style.speck;
    ctx.fillRect(ix + 3, iy + 3, 2, 2);
    ctx.fillRect(ix + 7, iy + 5, 2, 2);
    // Stack count at bottom-right matching MC 16x16 slot layout
    const cnt = style.count;
    const tw = cnt.length * 4 - 1;
    drawPixelText(ctx, cnt, wg.x + 17 - tw + 1, wg.y + 11, tw, "left", "#000000");
    drawPixelText(ctx, cnt, wg.x + 17 - tw, wg.y + 10, tw, "left", "#ffffff");
  }

  function drawUegTooltipOverlay(ctx, wg, mousePx, mousePy, w, h, pal, sim) {
    let lines = [];
    if (wg.type === "energy_bar") {
      const enNow = Math.round((sim.energy || 0) * (sim.energy_max || 30000));
      lines = [
        "POWER CORE",
        `${enNow}/${sim.energy_max || 30000} E`,
        `RATE: ${Math.round(sim.power_rate || 0)} E/t`,
      ];
    } else if (wg.type === "fluid_tank") {
      const mb = Math.round((sim.fluid || 0) * (sim.fluid_max || 8000));
      lines = ["STEAM TANK", `${mb}/${sim.fluid_max || 8000} MB`];
    } else if (wg.type === "progress") {
      const pct = Math.round(getBoundRatio(wg.bind, sim) * 100);
      lines = ["PROCESS", `${wg.style || "CHEVRON"} ${pct}%`];
    } else if (wg.type === "status_beacon") {
      lines = ["UEG STATUS", `STATE: ${String(sim.status || "active").toUpperCase()}`];
    } else if (wg.type === "slot") {
      lines = [
        `SLOT #${wg.slot_index ?? 0} ${String(wg.role || "INPUT").toUpperCase()}`,
        `MC (${wg.x + 1},${wg.y + 1})`,
      ];
    } else {
      return;
    }

    const maxChars = Math.max(...lines.map((l) => l.length));
    const boxW = maxChars * 4 + 10;
    const boxH = lines.length * 7 + 6;
    let bx = mousePx + 6;
    let by = mousePy - boxH - 4;
    if (bx + boxW > w - 2) bx = Math.max(2, mousePx - boxW - 6);
    if (by < 2) by = Math.min(h - boxH - 2, mousePy + 8);

    ctx.fillStyle = hexToRgba(pal.bg_outer, 0.94);
    ctx.fillRect(bx, by, boxW, boxH);
    ctx.fillStyle = pal.accent_primary;
    ctx.fillRect(bx, by, 2, boxH);
    ctx.strokeStyle = pal.border_mid;
    ctx.lineWidth = 1;
    ctx.strokeRect(bx + 0.5, by + 0.5, boxW - 1, boxH - 1);
    drawCornerBrackets(ctx, bx, by, boxW, boxH, 3, pal.accent_secondary);

    lines.forEach((line, i) => {
      drawPixelText(ctx, line, bx + 5, by + 3 + i * 7, boxW - 8, "left", i === 0 ? pal.accent_secondary : pal.text_primary);
    });
  }

  function renderFrame({
    ctx,
    baseImage,
    blueprint,
    theme,
    sim,
    bootStartMs,
    nowMs,
    hoveredWidget,
    selectedId,
    showGrid,
    showBounds,
    showMockItems,
    showSlotCoords,
    snapGuides,
    mousePos,
    resizableSelected,
  }) {
    const w = blueprint.meta.width || 210;
    const h = blueprint.meta.height || 184;
    const pal = theme.palette;
    const motion = blueprint.motion || {};
    const boot = motion.boot || { mode: "scan_reveal", duration_ms: 280, easing: "ease_out_expo", bracket_lock_flash: true };

    ctx.clearRect(0, 0, w, h);

    const elapsed = Math.max(0, nowMs - bootStartMs);
    const booting = boot.mode !== "none" && (boot.duration_ms || 0) > 0 && elapsed < boot.duration_ms;
    const bootP = booting ? ease(boot.easing, elapsed / boot.duration_ms) : 1;

    // 1. Python-generated exact base PNG
    if (baseImage) {
      ctx.drawImage(baseImage, 0, 0);
    }

    // 2. Dynamic UEG widgets
    for (const wg of blueprint.widgets || []) {
      const ratio = getBoundRatio(wg.bind, sim);
      switch (wg.type) {
        case "energy_bar":
          drawSegmentedEnergyBar(ctx, wg, ratio, pal, motion, nowMs);
          break;
        case "fluid_tank":
          drawFluidTank(ctx, wg, ratio, pal, motion, nowMs);
          break;
        case "progress":
          drawProgressIndicator(ctx, wg, ratio, pal, motion, nowMs);
          break;
        case "waveform":
          drawWaveform(ctx, wg, ratio, pal, nowMs);
          break;
        case "status_beacon":
          drawStatusBeacon(ctx, wg, sim.status || "active", pal, motion, nowMs);
          break;
        case "telemetry_text": {
          const text = formatTelemetry(wg.format, sim);
          const toneColor =
            wg.tone === "accent"
              ? pal.accent_primary
              : wg.tone === "muted"
              ? pal.text_secondary
              : wg.tone === "warn"
              ? pal.status_warn
              : pal.text_primary;
          drawPixelText(ctx, text, wg.x, wg.y, wg.w, wg.align || "left", toneColor);
          break;
        }
        case "slot":
          if (showMockItems) {
            drawMockItem(ctx, wg);
          }
          if (showSlotCoords) {
            drawPixelText(ctx, `#${wg.slot_index ?? 0}`, wg.x + 1, wg.y + 1, 16, "left", "#ffd166");
          }
          break;
        default:
          break;
      }
    }

    // 3. Ambient scanline (bounded vertically 22..h-8, horizontally 6..w-6)
    if (motion.ambient?.scanline_enabled) {
      const speed = Number(motion.ambient.scanline_speed_px_s ?? 22);
      const alpha = Number(motion.ambient.scanline_alpha ?? 0.13);
      const bandTop = 22;
      const bandHeight = Math.max(1, h - 30);
      const scanY = Math.floor(((nowMs / 1000) * speed) % bandHeight);
      ctx.fillStyle = hexToRgba(pal.accent_primary, alpha);
      ctx.fillRect(6, bandTop + scanY, w - 12, 1);
    }

    // 4. Holographic scan-shutter boot overlay (matches UegMachineScreen.java 1:1)
    if (booting) {
      if (boot.mode === "scan_reveal") {
        const beamY = Math.round(h * bootP);
        const shutterTop = Math.max(2, Math.min(h - 2, beamY));
        if (shutterTop < h - 2) {
          ctx.fillStyle = hexToRgba(pal.bg_outer, 0.92);
          ctx.fillRect(2, shutterTop, w - 4, h - 2 - shutterTop);
        }
        const glowTop = Math.max(2, beamY - 5);
        if (beamY > glowTop) {
          ctx.fillStyle = hexToRgba(pal.accent_primary, 0.25);
          ctx.fillRect(4, glowTop, w - 8, beamY - glowTop);
        }
        const lineY = Math.max(2, beamY - 1);
        const lineEnd = Math.min(h - 2, beamY + 1);
        ctx.fillStyle = pal.accent_secondary;
        ctx.fillRect(4, lineY, w - 8, Math.max(1, lineEnd - lineY));
      } else if (boot.mode === "center_expand") {
        const midY = Math.floor(h / 2);
        const halfH = Math.max(2, Math.round((h / 2) * bootP));
        const topEdge = Math.max(2, midY - halfH);
        const botEdge = Math.min(h - 2, midY + halfH);
        const shutterCol = hexToRgba(pal.bg_outer, 0.92);
        if (topEdge > 2) {
          ctx.fillStyle = shutterCol;
          ctx.fillRect(2, 2, w - 4, topEdge - 2);
          ctx.fillStyle = pal.accent_secondary;
          ctx.fillRect(4, topEdge, w - 8, 1);
        }
        if (botEdge < h - 2) {
          ctx.fillStyle = shutterCol;
          ctx.fillRect(2, botEdge, w - 4, h - 2 - botEdge);
          ctx.fillStyle = pal.accent_secondary;
          ctx.fillRect(4, Math.max(topEdge, botEdge - 1), w - 8, 1);
        }
      } else if (boot.mode === "telemetry_lock") {
        const veilAlpha = Math.max(0, (1 - bootP) * 0.55);
        if (veilAlpha > 0.01) {
          ctx.fillStyle = hexToRgba(pal.bg_outer, veilAlpha);
          ctx.fillRect(2, 2, w - 4, h - 4);
        }
        const pad = Math.round((1 - bootP) * 12);
        drawCornerBrackets(ctx, -pad, -pad, w + pad * 2, h + pad * 2, 10, pal.accent_secondary);
      }
    } else if (boot.bracket_lock_flash && boot.mode !== "none") {
      const after = elapsed - (boot.duration_ms || 0);
      if (after >= 0 && after <= 180) {
        drawCornerBrackets(ctx, 0, 0, w, h, 8, hexToRgba(pal.accent_secondary, 1 - after / 180));
      }
    }

    // 5. Hover reticle (UEG interaction feedback)
    if (hoveredWidget && motion.hover?.reticle_enabled !== false) {
      const { x, y, w: ww, h: hh } = hoveredWidget;
      drawCornerBrackets(ctx, x - 1, y - 1, ww + 2, hh + 2, 4, pal.accent_secondary);
      ctx.fillStyle = hexToRgba(pal.accent_primary, 0.14);
      ctx.fillRect(x, y, ww, hh);
    }

    // 6. Editor overlays (grid, snap guides, bounds, selected widget highlight & resize handle)
    if (showGrid) {
      ctx.fillStyle = "rgba(120, 195, 255, 0.08)";
      for (let gx = 0; gx < w; gx += 10) ctx.fillRect(gx, 0, 1, h);
      for (let gy = 0; gy < h; gy += 10) ctx.fillRect(0, gy, w, 1);
    }

    if (snapGuides && snapGuides.length) {
      ctx.fillStyle = "rgba(255, 122, 26, 0.78)";
      for (const g of snapGuides) {
        if (g.axis === "x") ctx.fillRect(g.pos, 0, 1, h);
        else ctx.fillRect(0, g.pos, w, 1);
      }
    }

    if (showBounds) {
      for (const wg of blueprint.widgets || []) {
        const isSel = wg.id === selectedId;
        if (!isSel && wg.type !== "slot" && wg.type !== "energy_bar" && wg.type !== "fluid_tank" && wg.type !== "progress") {
          continue;
        }
        ctx.strokeStyle = isSel ? "#FF7A1A" : "rgba(41, 211, 255, 0.35)";
        ctx.lineWidth = 1;
        ctx.strokeRect(wg.x + 0.5, wg.y + 0.5, wg.w - 1, wg.h - 1);
      }
    }

    if (selectedId) {
      const sel = (blueprint.widgets || []).find((item) => item.id === selectedId);
      if (sel) {
        drawCornerBrackets(ctx, sel.x - 1, sel.y - 1, sel.w + 2, sel.h + 2, 4, "#FFB347");
        if (resizableSelected) {
          ctx.fillStyle = "#FFB347";
          ctx.fillRect(sel.x + sel.w - 3, sel.y + sel.h - 3, 4, 4);
        }
      }
    }

    // 7. Live UEG hover tooltip preview (matches UegPrimitives.drawUegTooltip in MC)
    if (!booting && hoveredWidget && mousePos && motion.hover?.tooltip_accent_bar !== false) {
      drawUegTooltipOverlay(ctx, hoveredWidget, mousePos.px, mousePos.py, w, h, pal, sim);
    }
  }

  return {
    renderFrame,
    formatTelemetry,
  };
})();
