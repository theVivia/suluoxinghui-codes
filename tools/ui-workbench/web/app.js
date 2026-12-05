(() => {
  const RESIZABLE_TYPES = new Set([
    "panel",
    "energy_bar",
    "fluid_tank",
    "progress",
    "waveform",
    "hazard_strip",
    "divider_band",
    "telemetry_text",
  ]);

  const state = {
    themes: {},
    bootModes: {},
    easingCurves: {},
    archetypes: [],
    blueprints: [],
    current: null,
    selectedWidgetId: null,
    hoveredWidget: null,
    mousePos: null,
    baseImage: null,
    zoom: 3,
    showGrid: true,
    showBounds: true,
    snap2px: true,
    showMockItems: true,
    showSlotCoords: false,
    bootStartMs: performance.now(),
    simAutoLoop: true,
    activeCodeTab: "motion_dsl",
    codeCache: {},
    lintIssues: [],
    snapGuides: [],
    drag: null,
    textureTimer: null,
    searchQuery: "",
    eraFilter: "all",
    dirtyIds: new Set(),
    undoStack: [],
    redoStack: [],
  };

  const els = {
    canvas: document.getElementById("uiCanvas"),
    machineList: document.getElementById("machineList"),
    machineCountTag: document.getElementById("machineCountTag"),
    machineSearch: document.getElementById("machineSearch"),
    layerList: document.getElementById("layerList"),
    widgetCountTag: document.getElementById("widgetCountTag"),
    stageEraBadge: document.getElementById("stageEraBadge"),
    stageMachineTitle: document.getElementById("stageMachineTitle"),
    stageDimInfo: document.getElementById("stageDimInfo"),
    dirtyBadge: document.getElementById("dirtyBadge"),
    lintBadge: document.getElementById("lintBadge"),
    lintPopover: document.getElementById("lintPopover"),
    cursorCoord: document.getElementById("cursorCoord"),
    statusToast: document.getElementById("statusToast"),
    codePreview: document.getElementById("codePreview"),
    codeDrawer: document.getElementById("codeDrawer"),
    drawerResizer: document.getElementById("drawerResizer"),
    widgetPropForm: document.getElementById("widgetPropForm"),
    alignBar: document.getElementById("alignBar"),
    sizePresetSelect: document.getElementById("sizePresetSelect"),
    zoomSelect: document.getElementById("zoomSelect"),
    toggleGrid: document.getElementById("toggleGrid"),
    toggleBounds: document.getElementById("toggleBounds"),
    toggleSnap: document.getElementById("toggleSnap"),
    toggleMockItems: document.getElementById("toggleMockItems"),
    toggleSlotCoords: document.getElementById("toggleSlotCoords"),
    simAutoLoop: document.getElementById("simAutoLoop"),
    btnUndo: document.getElementById("btnUndo"),
    btnRedo: document.getElementById("btnRedo"),
    btnSave: document.getElementById("btnSave"),
  };
  const ctx = els.canvas.getContext("2d");

  function toast(msg, isError = false) {
    els.statusToast.textContent = msg;
    els.statusToast.style.color = isError ? "#ff2e43" : "#2ee59d";
  }

  function deepClone(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  async function apiGet(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  }

  async function apiPostJson(url, payload) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
  }

  function updateDirtyUI() {
    const isDirty = state.current && state.dirtyIds.has(state.current.meta.id);
    els.dirtyBadge.classList.toggle("hidden", !isDirty);
    els.btnSave.classList.toggle("btn-dirty", Boolean(isDirty));
    els.btnSave.textContent = isDirty ? "保存蓝图 ●" : "保存蓝图";
  }

  function markDirty() {
    if (!state.current) return;
    state.dirtyIds.add(state.current.meta.id);
    updateDirtyUI();
    renderMachineList();
  }

  function pushUndoSnapshot() {
    if (!state.current) return;
    state.undoStack.push(deepClone(state.current));
    if (state.undoStack.length > 60) state.undoStack.shift();
    state.redoStack = [];
    syncUndoButtons();
  }

  function syncUndoButtons() {
    els.btnUndo.disabled = state.undoStack.length === 0;
    els.btnRedo.disabled = state.redoStack.length === 0;
  }

  function applySnapshot(snap) {
    if (!state.current) return;
    const idx = state.blueprints.findIndex((b) => b.meta.id === state.current.meta.id);
    state.current = snap;
    if (idx >= 0) state.blueprints[idx] = snap;
    markDirty();
    syncCanvasSize();
    syncMetaAndMotionForms();
    renderLayerList();
    renderWidgetPropForm();
    scheduleRefreshTextureAndCode(true);
  }

  function performUndo() {
    if (!state.undoStack.length || !state.current) return;
    state.redoStack.push(deepClone(state.current));
    const prev = state.undoStack.pop();
    applySnapshot(prev);
    syncUndoButtons();
    toast("已撤销上一步");
  }

  function performRedo() {
    if (!state.redoStack.length || !state.current) return;
    state.undoStack.push(deepClone(state.current));
    const next = state.redoStack.pop();
    applySnapshot(next);
    syncUndoButtons();
    toast("已重做");
  }

  function scheduleRefreshTextureAndCode(immediate = false) {
    if (state.textureTimer) clearTimeout(state.textureTimer);
    state.textureTimer = setTimeout(async () => {
      await Promise.all([refreshBaseTexture(), refreshCodegen()]);
    }, immediate ? 0 : 80);
  }

  async function refreshBaseTexture() {
    if (!state.current) return;
    try {
      const res = await fetch("/api/preview-texture", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(state.current),
      });
      if (!res.ok) return;
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.onload = () => {
        if (state.baseImage && state.baseImage._blobUrl) {
          URL.revokeObjectURL(state.baseImage._blobUrl);
        }
        img._blobUrl = url;
        state.baseImage = img;
      };
      img.src = url;
    } catch (err) {
      toast(`底图渲染失败: ${err.message}`, true);
    }
  }

  async function refreshCodegen() {
    if (!state.current) return;
    try {
      const data = await apiPostJson("/api/codegen", state.current);
      state.codeCache = data;
      state.lintIssues = data.lint || [];
      renderCodeTab();
      renderLintUI();
    } catch (err) {
      toast(`代码生成失败: ${err.message}`, true);
    }
  }

  function renderLintUI() {
    const issues = state.lintIssues || [];
    const errors = issues.filter((i) => i.level === "error").length;
    const warns = issues.filter((i) => i.level === "warn").length;

    els.lintBadge.classList.remove("ok", "warn", "error");
    if (errors > 0) {
      els.lintBadge.classList.add("error");
      els.lintBadge.textContent = `✕ ${errors} 错误${warns ? ` · ${warns} 提示` : ""}`;
    } else if (warns > 0) {
      els.lintBadge.classList.add("warn");
      els.lintBadge.textContent = `⚠ ${warns} 项布局提示`;
    } else {
      els.lintBadge.classList.add("ok");
      els.lintBadge.textContent = "✓ 布局体检通过";
    }

    els.lintPopover.innerHTML = "";
    if (!issues.length) {
      els.lintPopover.innerHTML = `<div class="lint-item" style="border-left-color:#2ee59d">所有槽位、边界与索引均校验通过，无重叠冲突。</div>`;
      return;
    }
    for (const item of issues) {
      const div = document.createElement("div");
      div.className = `lint-item ${item.level}`;
      div.textContent = `[${item.code}] ${item.message}`;
      div.onclick = () => {
        if (item.widget_id) {
          state.selectedWidgetId = item.widget_id;
          renderLayerList();
          renderWidgetPropForm();
        }
        els.lintPopover.classList.add("hidden");
      };
      els.lintPopover.appendChild(div);
    }
  }

  function renderCodeTab() {
    if (!state.current) return;
    if (state.activeCodeTab === "blueprint_json") {
      els.codePreview.textContent = JSON.stringify(state.current, null, 2);
    } else {
      els.codePreview.textContent = state.codeCache[state.activeCodeTab] || "// Generating...";
    }
  }

  function syncCanvasSize() {
    if (!state.current) return;
    const w = state.current.meta.width || 210;
    const h = state.current.meta.height || 184;
    els.canvas.width = w;
    els.canvas.height = h;
    els.canvas.style.width = `${w * state.zoom}px`;
    els.canvas.style.height = `${h * state.zoom}px`;
    ctx.imageSmoothingEnabled = false;
    els.stageDimInfo.textContent = `${w}×${h} px`;

    const presetKey = `${w}x${h}`;
    els.sizePresetSelect.value = presetKey === "210x184" || presetKey === "176x166" ? presetKey : "custom";
  }

  function renderMachineList() {
    els.machineList.innerHTML = "";
    const q = state.searchQuery.trim().toLowerCase();
    const filtered = state.blueprints.filter((bp) => {
      const th = bp.meta.theme || "e1_industrial";
      const badge = (bp.meta.era_badge || "").toUpperCase();
      if (state.eraFilter === "e1" && !(th.startsWith("e1") || badge.startsWith("E1"))) return false;
      if (state.eraFilter === "e2" && !(th.startsWith("e2") || badge.startsWith("E2"))) return false;
      if (state.eraFilter === "e3" && !th.startsWith("e3")) return false;
      if (state.eraFilter === "e4" && !th.startsWith("e4")) return false;
      if (state.eraFilter === "e5" && !(th.startsWith("e6") || badge.startsWith("E5"))) return false;
      if (q) {
        const hay = `${bp.meta.id} ${bp.meta.name_zh || ""} ${bp.meta.code || ""}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    els.machineCountTag.textContent = `${filtered.length}/${state.blueprints.length}`;
    for (const bp of filtered) {
      const div = document.createElement("div");
      const active = state.current && bp.meta.id === state.current.meta.id;
      const dirty = state.dirtyIds.has(bp.meta.id);
      div.className = `machine-item${active ? " active" : ""}`;
      const themeId = bp.meta.theme || "e1_industrial";
      const eraCls = themeId.startsWith("e1") ? "era-e1" : themeId.startsWith("e2") ? "era-e2" : "era-other";
      const eraShort = themeId.slice(0, 2).toUpperCase();
      div.innerHTML = `
        <div>
          <div class="m-name">${bp.meta.name_zh || bp.meta.id}${dirty ? ' <span style="color:#ff7a1a">●</span>' : ""}</div>
          <div class="m-id">${bp.meta.id}</div>
        </div>
        <span class="era-dot ${eraCls}">${eraShort}</span>
      `;
      div.onclick = () => selectMachine(bp.meta.id);
      els.machineList.appendChild(div);
    }
  }

  function renderLayerList() {
    els.layerList.innerHTML = "";
    const widgets = state.current?.widgets || [];
    els.widgetCountTag.textContent = `${widgets.length}`;
    for (const wg of widgets) {
      const div = document.createElement("div");
      div.className = `layer-item${wg.id === state.selectedWidgetId ? " active" : ""}`;
      div.innerHTML = `<span>${wg.id}</span><span class="layer-type">${wg.type} (${wg.x},${wg.y})</span>`;
      div.onclick = () => {
        state.selectedWidgetId = wg.id;
        renderLayerList();
        renderWidgetPropForm();
      };
      els.layerList.appendChild(div);
    }
  }

  function syncMetaAndMotionForms() {
    const bp = state.current;
    if (!bp) return;
    const m = bp.meta;
    els.stageEraBadge.textContent = m.era_badge || m.theme;
    els.stageMachineTitle.textContent = `${m.name_zh || m.id} (${m.code || m.id.toUpperCase()})`;

    document.getElementById("meta_theme").value = m.theme || "e1_industrial";
    document.getElementById("meta_id").value = m.id || "";
    document.getElementById("meta_name_zh").value = m.name_zh || "";
    document.getElementById("meta_code").value = m.code || "";
    document.getElementById("meta_era_badge").value = m.era_badge || "";
    document.getElementById("meta_serial").value = m.serial || "";
    document.getElementById("meta_width").value = m.width || 210;
    document.getElementById("meta_height").value = m.height || 184;

    const mot = bp.motion || {};
    document.getElementById("mot_boot_mode").value = mot.boot?.mode || "scan_reveal";
    document.getElementById("mot_boot_easing").value = mot.boot?.easing || "ease_out_expo";
    document.getElementById("mot_boot_duration").value = mot.boot?.duration_ms ?? 280;
    document.getElementById("mot_scan_speed").value = mot.ambient?.scanline_speed_px_s ?? 22;
    document.getElementById("mot_scan_alpha").value = mot.ambient?.scanline_alpha ?? 0.13;
    document.getElementById("mot_pulse_period").value = mot.flow?.pulse_period_ms ?? 1100;
    document.getElementById("mot_scan_enabled").checked = mot.ambient?.scanline_enabled !== false;
    document.getElementById("mot_lock_flash").checked = mot.boot?.bracket_lock_flash !== false;
    document.getElementById("mot_hover_reticle").checked = mot.hover?.reticle_enabled !== false;

    syncSimControls();
    updateDirtyUI();
  }

  function syncSimControls() {
    const sim = state.current?.simulation;
    if (!sim) return;
    const setSlider = (id, pctVal, labelText) => {
      const inp = document.getElementById(`sim_${id}`);
      const lbl = document.getElementById(`val_${id}`);
      if (inp) inp.value = pctVal;
      if (lbl) lbl.textContent = labelText;
    };
    setSlider("progress", Math.round((sim.progress || 0) * 100), `${Math.round((sim.progress || 0) * 100)}%`);
    setSlider("progress_2", Math.round((sim.progress_2 || 0) * 100), `${Math.round((sim.progress_2 || 0) * 100)}%`);
    setSlider("energy", Math.round((sim.energy || 0) * 100), `${Math.round((sim.energy || 0) * 100)}%`);
    setSlider("fluid", Math.round((sim.fluid || 0) * 100), `${Math.round((sim.fluid || 0) * 100)}%`);
    setSlider("burn", Math.round((sim.burn || 0) * 100), `${Math.round((sim.burn || 0) * 100)}%`);
    setSlider("altitude_y", Math.round(sim.altitude_y || 64), `Y=${Math.round(sim.altitude_y || 64)}`);

    document.querySelectorAll("#statusPills .pill").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.status === (sim.status || "active"));
    });
  }

  function renderWidgetPropForm() {
    const form = els.widgetPropForm;
    const wg = state.current?.widgets?.find((item) => item.id === state.selectedWidgetId);
    els.alignBar.classList.toggle("hidden", !wg);
    if (!wg) {
      form.innerHTML = `<div class="empty-hint">在画布或左侧层级中点击组件以编辑坐标、样式与数据绑定。支持拖拽移动、右下角黄色手柄调宽高、方向键微调（Shift+方向键 4px）。</div>`;
      return;
    }

    const fields = [
      { key: "id", label: "组件 ID", type: "text", full: true },
      { key: "x", label: "X 坐标", type: "number" },
      { key: "y", label: "Y 坐标", type: "number" },
      { key: "w", label: "宽度 W", type: "number" },
      { key: "h", label: "高度 H", type: "number" },
    ];

    if (wg.type === "slot") {
      fields.push({ key: "slot_index", label: "槽位索引", type: "number" });
      fields.push({
        key: "role",
        label: "槽位角色",
        type: "select",
        options: ["input", "output", "fuel", "ore", "ingot", "fluid", "catalyst", "inventory"],
      });
    }
    if (wg.type === "progress") {
      fields.push({
        key: "style",
        label: "工艺动效形态",
        type: "select",
        full: true,
        options: ["chevron_arrow", "crusher_jaws", "press_piston", "gear_mesh", "coil_wind", "furnace_heat", "alloy_merge", "vertical_flow"],
      });
      fields.push({ key: "bind", label: "绑定字段", type: "select", options: ["progress", "progress_2", "lane_0", "lane_1", "lane_2", "lane_3", "lane_4", "lane_5", "lane_6", "burn", "fluid"] });
    }
    if (wg.type === "waveform") {
      fields.push({ key: "mode", label: "波形形态", type: "select", options: ["electric", "mechanical", "wind"] });
      fields.push({ key: "bind", label: "绑定字段", type: "select", options: ["progress", "burn", "fluid", "altitude_y"] });
    }
    if (wg.type === "energy_bar" || wg.type === "fluid_tank") {
      fields.push({ key: "bind", label: "绑定字段", type: "select", options: ["energy", "fluid", "progress"] });
    }
    if (wg.type === "panel" || wg.type === "divider_band") {
      fields.push({ key: "label", label: "铭牌文字", type: "text", full: true });
    }
    if (wg.type === "telemetry_text") {
      fields.push({ key: "format", label: "遥测模板", type: "text", full: true });
      fields.push({ key: "align", label: "对齐", type: "select", options: ["left", "center", "right"] });
      fields.push({ key: "tone", label: "色阶", type: "select", options: ["primary", "accent", "muted", "warn"] });
    }

    form.innerHTML = "";
    for (const f of fields) {
      const wrap = document.createElement("label");
      if (f.full) wrap.className = "full";
      wrap.textContent = f.label;
      let ctrl;
      if (f.type === "select") {
        ctrl = document.createElement("select");
        for (const opt of f.options) {
          const o = document.createElement("option");
          o.value = opt;
          o.textContent = opt;
          ctrl.appendChild(o);
        }
        ctrl.value = wg[f.key] ?? f.options[0];
      } else {
        ctrl = document.createElement("input");
        ctrl.type = f.type;
        ctrl.value = wg[f.key] ?? "";
      }
      ctrl.onfocus = () => { ctrl._snapshotPushed = false; };
      ctrl.oninput = () => {
        if (!ctrl._snapshotPushed) {
          pushUndoSnapshot();
          ctrl._snapshotPushed = true;
        }
        const val = f.type === "number" ? parseInt(ctrl.value || "0", 10) : ctrl.value;
        if (f.key === "id" && val) {
          state.selectedWidgetId = val;
        }
        wg[f.key] = val;
        markDirty();
        renderLayerList();
        scheduleRefreshTextureAndCode();
      };
      wrap.appendChild(ctrl);
      form.appendChild(wrap);
    }
  }

  function selectMachine(machineId) {
    const found = state.blueprints.find((b) => b.meta.id === machineId);
    if (!found) return;
    state.current = found;
    state.selectedWidgetId = null;
    state.undoStack = [];
    state.redoStack = [];
    syncUndoButtons();
    state.bootStartMs = performance.now();
    renderMachineList();
    renderLayerList();
    syncCanvasSize();
    syncMetaAndMotionForms();
    renderWidgetPropForm();
    scheduleRefreshTextureAndCode(true);
    toast(`已载入 ${found.meta.name_zh || machineId}`);
  }

  function addWidget(spec) {
    if (!state.current) return;
    pushUndoSnapshot();
    const [type, role] = spec.split(":");
    const uid = `${type}_${state.current.widgets.length + 1}`;
    const base = { id: uid, type, x: 76, y: 44, w: 18, h: 18 };
    if (type === "slot") {
      const used = new Set(state.current.widgets.filter((w) => w.type === "slot").map((w) => Number(w.slot_index ?? 0)));
      let nextIdx = 0;
      while (used.has(nextIdx)) nextIdx++;
      Object.assign(base, { role: role || "input", slot_index: nextIdx, w: 18, h: 18 });
    } else if (type === "energy_bar") {
      Object.assign(base, { x: 170, y: 36, w: 14, h: 38, bind: "energy" });
    } else if (type === "fluid_tank") {
      Object.assign(base, { x: 22, y: 36, w: 16, h: 38, bind: "fluid" });
    } else if (type === "progress") {
      Object.assign(base, { x: 64, y: 46, w: 48, h: 16, style: "chevron_arrow", bind: "progress" });
    } else if (type === "waveform") {
      Object.assign(base, { x: 56, y: 58, w: 60, h: 20, mode: "electric", bind: "progress" });
    } else if (type === "panel") {
      Object.assign(base, { x: 20, y: 30, w: 80, h: 50, chamfer: 3, brackets: true, label: "MODULE" });
    } else if (type === "hazard_strip") {
      Object.assign(base, { x: 20, y: 78, w: 80, h: 5, period: 6, stripe_w: 3 });
    } else if (type === "telemetry_text") {
      Object.assign(base, { x: 50, y: 72, w: 60, h: 8, format: "PROG {progress_pct}%", align: "left", tone: "accent" });
    } else if (type === "status_beacon") {
      Object.assign(base, { x: (state.current.meta.width || 210) - 34, y: 7, w: 22, h: 9, bind: "status" });
    }
    state.current.widgets.push(base);
    state.selectedWidgetId = uid;
    markDirty();
    renderLayerList();
    renderWidgetPropForm();
    scheduleRefreshTextureAndCode(true);
    toast(`已添加组件 ${uid}`);
  }

  function duplicateSelectedWidget() {
    const wg = state.current?.widgets?.find((w) => w.id === state.selectedWidgetId);
    if (!wg) return;
    pushUndoSnapshot();
    const copy = deepClone(wg);
    copy.id = `${wg.id}_copy`;
    if (copy.type === "slot") {
      const used = new Set(state.current.widgets.filter((w) => w.type === "slot").map((w) => Number(w.slot_index ?? 0)));
      let nextIdx = 0;
      while (used.has(nextIdx)) nextIdx++;
      copy.slot_index = nextIdx;
    }
    moveWidgetBy(copy, 10, 10);
    state.current.widgets.push(copy);
    state.selectedWidgetId = copy.id;
    markDirty();
    renderLayerList();
    renderWidgetPropForm();
    scheduleRefreshTextureAndCode(true);
    toast(`已复制组件 ${copy.id}`);
  }

  function deleteSelectedWidget() {
    if (!state.current || !state.selectedWidgetId) return;
    pushUndoSnapshot();
    const delId = state.selectedWidgetId;
    state.current.widgets = state.current.widgets.filter((w) => w.id !== delId);
    state.selectedWidgetId = null;
    markDirty();
    renderLayerList();
    renderWidgetPropForm();
    scheduleRefreshTextureAndCode(true);
    toast(`已删除组件 ${delId}`);
  }

  function moveWidgetBy(wg, dx, dy) {
    const maxX = (state.current.meta.width || 210) - wg.w - 2;
    const maxY = (state.current.meta.height || 184) - wg.h - 2;
    const targetX = Math.max(2, Math.min(maxX, wg.x + dx));
    const targetY = Math.max(2, Math.min(maxY, wg.y + dy));
    const adx = targetX - wg.x;
    const ady = targetY - wg.y;
    wg.x = targetX;
    wg.y = targetY;
    if (wg.type === "conduit" && Array.isArray(wg.points) && (adx !== 0 || ady !== 0)) {
      wg.points = wg.points.map((pt) => [pt[0] + adx, pt[1] + ady]);
    }
  }

  function computeSmartSnap(wg, nx, ny) {
    const guides = [];
    const cw = state.current.meta.width || 210;
    const threshold = 2;

    // Snap X to canvas center or sibling edges/centers
    const centerTargetsX = [Math.round(cw / 2)];
    const edgeTargetsX = [];
    const edgeTargetsY = [];
    for (const other of state.current.widgets || []) {
      if (other.id === wg.id || other.type === "conduit") continue;
      edgeTargetsX.push(other.x, other.x + other.w);
      edgeTargetsY.push(other.y, other.y + other.h);
      centerTargetsX.push(Math.round(other.x + other.w / 2));
    }

    let snappedX = nx;
    let snappedY = ny;
    for (const cx of centerTargetsX) {
      if (Math.abs(nx + wg.w / 2 - cx) <= threshold) {
        snappedX = Math.round(cx - wg.w / 2);
        guides.push({ axis: "x", pos: cx });
        break;
      }
    }
    if (!guides.some((g) => g.axis === "x")) {
      for (const ex of edgeTargetsX) {
        if (Math.abs(nx - ex) <= threshold) {
          snappedX = ex;
          guides.push({ axis: "x", pos: ex });
          break;
        }
      }
    }
    for (const ey of edgeTargetsY) {
      if (Math.abs(ny - ey) <= threshold) {
        snappedY = ey;
        guides.push({ axis: "y", pos: ey });
        break;
      }
    }
    return { x: snappedX, y: snappedY, guides };
  }

  function isOnResizeHandle(wg, px, py) {
    if (!wg || !RESIZABLE_TYPES.has(wg.type)) return false;
    return px >= wg.x + wg.w - 4 && px <= wg.x + wg.w + 2 && py >= wg.y + wg.h - 4 && py <= wg.y + wg.h + 2;
  }

  function hitTestWidget(px, py) {
    const widgets = state.current?.widgets || [];
    const priority = {
      slot: 10,
      progress: 9,
      energy_bar: 9,
      fluid_tank: 9,
      status_beacon: 8,
      waveform: 8,
      telemetry_text: 7,
      hazard_strip: 6,
      divider_band: 5,
      player_inventory: 4,
      panel: 2,
      conduit: 1,
    };
    const hits = widgets.filter((wg) => px >= wg.x && px <= wg.x + wg.w && py >= wg.y && py <= wg.y + wg.h);
    hits.sort((a, b) => (priority[b.type] || 3) - (priority[a.type] || 3));
    return hits[0] || null;
  }

  function canvasPointFromEvent(e) {
    const rect = els.canvas.getBoundingClientRect();
    const px = Math.floor((e.clientX - rect.left) / state.zoom);
    const py = Math.floor((e.clientY - rect.top) / state.zoom);
    return { px, py };
  }

  async function saveCurrentBlueprint() {
    if (!state.current) return;
    try {
      const res = await apiPostJson("/api/save", state.current);
      state.dirtyIds.delete(res.id);
      if (res.lint) {
        state.lintIssues = res.lint;
        renderLintUI();
      }
      updateDirtyUI();
      renderMachineList();
      toast(`已保存蓝图 ${res.id}.json`);
    } catch (err) {
      toast(`保存失败: ${err.message}`, true);
    }
  }

  function openModal(id) {
    document.getElementById(id)?.classList.remove("hidden");
  }

  function closeModal(id) {
    document.getElementById(id)?.classList.add("hidden");
  }

  function bindEvents() {
    els.btnUndo.onclick = performUndo;
    els.btnRedo.onclick = performRedo;
    els.btnSave.onclick = saveCurrentBlueprint;

    els.zoomSelect.onchange = () => {
      state.zoom = parseInt(els.zoomSelect.value, 10);
      syncCanvasSize();
    };
    els.toggleGrid.onchange = () => { state.showGrid = els.toggleGrid.checked; };
    els.toggleBounds.onchange = () => { state.showBounds = els.toggleBounds.checked; };
    els.toggleSnap.onchange = () => { state.snap2px = els.toggleSnap.checked; };
    els.toggleMockItems.onchange = () => { state.showMockItems = els.toggleMockItems.checked; };
    els.toggleSlotCoords.onchange = () => { state.showSlotCoords = els.toggleSlotCoords.checked; };
    els.simAutoLoop.onchange = () => { state.simAutoLoop = els.simAutoLoop.checked; };

    els.machineSearch.oninput = (e) => {
      state.searchQuery = e.target.value;
      renderMachineList();
    };
    document.querySelectorAll("#eraFilterRow .filter-chip").forEach((btn) => {
      btn.onclick = () => {
        document.querySelectorAll("#eraFilterRow .filter-chip").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.eraFilter = btn.dataset.era;
        renderMachineList();
      };
    });

    els.lintBadge.onclick = () => {
      els.lintPopover.classList.toggle("hidden");
    };

    els.sizePresetSelect.onchange = () => {
      if (!state.current) return;
      pushUndoSnapshot();
      const v = els.sizePresetSelect.value;
      if (v === "210x184") {
        state.current.meta.width = 210;
        state.current.meta.height = 184;
        const inv = state.current.widgets.find((w) => w.type === "player_inventory");
        if (inv) { inv.x = 24; inv.y = 104; }
        const div = state.current.widgets.find((w) => w.type === "divider_band");
        if (div) { div.x = 12; div.y = 93; div.w = 186; }
      } else if (v === "176x166") {
        state.current.meta.width = 176;
        state.current.meta.height = 166;
        const inv = state.current.widgets.find((w) => w.type === "player_inventory");
        if (inv) { inv.x = 7; inv.y = 83; }
        const div = state.current.widgets.find((w) => w.type === "divider_band");
        if (div) { div.x = 7; div.y = 73; div.w = 162; }
      }
      const cw = state.current.meta.width || 210;
      const ch = state.current.meta.height || 184;
      for (const wg of state.current.widgets || []) {
        if (wg.type === "status_beacon") {
          wg.x = Math.max(6, cw - wg.w - 12);
          wg.y = 7;
          continue;
        }
        if (wg.type === "player_inventory" || wg.type === "divider_band") continue;
        const maxX = Math.max(6, cw - wg.w - 6);
        const maxY = Math.max(6, ch - wg.h - 6);
        const clampedX = Math.max(6, Math.min(maxX, wg.x));
        const clampedY = Math.max(6, Math.min(maxY, wg.y));
        const dx = clampedX - wg.x;
        const dy = clampedY - wg.y;
        wg.x = clampedX;
        wg.y = clampedY;
        if (wg.type === "conduit" && Array.isArray(wg.points) && (dx !== 0 || dy !== 0)) {
          wg.points = wg.points.map((pt) => [pt[0] + dx, pt[1] + dy]);
        }
      }
      markDirty();
      renderLayerList();
      renderWidgetPropForm();
      syncCanvasSize();
      syncMetaAndMotionForms();
      scheduleRefreshTextureAndCode(true);
    };

    document.getElementById("btnReplayBoot").onclick = () => {
      state.bootStartMs = performance.now();
      toast("已触发开机自检动画");
    };

    // Modals open/close
    document.getElementById("btnNewMachine").onclick = () => {
      document.getElementById("newMachineError").classList.add("hidden");
      document.getElementById("new_id").value = "";
      document.getElementById("new_name_zh").value = "";
      document.getElementById("new_code").value = "";
      openModal("modalNewMachine");
    };
    document.getElementById("btnOpenExportModal").onclick = () => {
      document.getElementById("syncPreviewLog").classList.add("hidden");
      openModal("modalExport");
    };
    document.getElementById("btnOpenHelpModal").onclick = () => openModal("modalHelp");
    document.querySelectorAll(".modal-close").forEach((btn) => {
      btn.onclick = () => closeModal(btn.dataset.close);
    });
    document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
      backdrop.addEventListener("mousedown", (e) => {
        if (e.target === backdrop) closeModal(backdrop.id);
      });
    });
    ["new_id", "new_name_zh", "new_code"].forEach((fid) => {
      document.getElementById(fid).addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
          e.preventDefault();
          document.getElementById("btnConfirmNewMachine").click();
        }
      });
    });

    // New machine confirm
    document.getElementById("btnConfirmNewMachine").onclick = async () => {
      const errEl = document.getElementById("newMachineError");
      errEl.classList.add("hidden");
      const id = document.getElementById("new_id").value.trim().toLowerCase();
      const name_zh = document.getElementById("new_name_zh").value.trim() || id;
      const code = document.getElementById("new_code").value.trim().toUpperCase();
      const archetype = document.getElementById("new_archetype").value;
      const theme = document.getElementById("new_theme").value;
      const [w, h] = document.getElementById("new_size").value.split("x").map((n) => parseInt(n, 10));

      try {
        const res = await apiPostJson("/api/create-from-archetype", { id, name_zh, code, archetype, theme, width: w, height: h });
        state.blueprints = res.blueprints;
        closeModal("modalNewMachine");
        selectMachine(res.blueprint.meta.id);
        toast(`已新建蓝图 ${res.blueprint.meta.id}`);
      } catch (err) {
        errEl.textContent = err.message;
        errEl.classList.remove("hidden");
      }
    };

    // Clone machine
    document.getElementById("btnCloneMachine").onclick = async () => {
      if (!state.current) return;
      const copy = deepClone(state.current);
      const baseId = `${copy.meta.id}_copy`;
      let candidate = baseId;
      let n = 2;
      const existing = new Set(state.blueprints.map((b) => b.meta.id));
      while (existing.has(candidate)) {
        candidate = `${baseId}_${n++}`;
      }
      copy.meta.id = candidate;
      copy.meta.name_zh = `${copy.meta.name_zh || copy.meta.id} (副本)`;
      copy.meta.code = candidate.toUpperCase().slice(0, 12);
      try {
        await apiPostJson("/api/save", copy);
        state.blueprints.push(copy);
        selectMachine(candidate);
        toast(`已克隆为 ${candidate}`);
      } catch (err) {
        toast(`克隆失败: ${err.message}`, true);
      }
    };

    // Delete machine
    document.getElementById("btnDeleteMachine").onclick = async () => {
      if (!state.current || state.blueprints.length <= 1) {
        toast("至少保留 1 份机器蓝图", true);
        return;
      }
      const targetId = state.current.meta.id;
      if (!window.confirm(`确认删除机器蓝图 "${targetId}" 吗？（预设蓝图后续可在导出中心一键恢复）`)) return;
      try {
        const res = await apiPostJson("/api/delete", { id: targetId });
        state.dirtyIds.delete(targetId);
        state.blueprints = res.blueprints;
        selectMachine(state.blueprints[0].meta.id);
        toast(`已删除蓝图 ${targetId}`);
      } catch (err) {
        toast(`删除失败: ${err.message}`, true);
      }
    };

    // Export & Sync modal actions
    document.getElementById("btnExportOne").onclick = async () => {
      if (!state.current) return;
      try {
        const res = await apiPostJson("/api/export-one", state.current);
        state.dirtyIds.delete(state.current.meta.id);
        updateDirtyUI();
        renderMachineList();
        toast(`已导出 ${res.result.machine_id}（PNG + JSON + Java）`);
      } catch (err) {
        toast(`导出失败: ${err.message}`, true);
      }
    };

    document.getElementById("btnExportAll").onclick = async () => {
      try {
        toast("正在批量生成全部素材与代码...");
        const res = await apiPostJson("/api/export-all", {});
        toast(`批量完成：${res.summary.count} 台机器素材 + 图集 + Java 动效库 -> output/`);
      } catch (err) {
        toast(`批量导出失败: ${err.message}`, true);
      }
    };

    document.getElementById("btnResetPresets").onclick = async () => {
      if (!window.confirm("确认重置 E1~E2 默认预设蓝图吗？已改动的预设将被恢复为出厂布局。")) return;
      try {
        const res = await apiPostJson("/api/reset-presets", {});
        state.blueprints = res.blueprints;
        state.dirtyIds.clear();
        selectMachine(state.blueprints[0].meta.id);
        toast(`已恢复 ${res.count} 份默认预设蓝图`);
      } catch (err) {
        toast(`重置失败: ${err.message}`, true);
      }
    };

    async function runModSync(dryRun) {
      const logEl = document.getElementById("syncPreviewLog");
      const include_textures = document.getElementById("syncIncludeTextures").checked;
      const include_machines = document.getElementById("syncIncludeMachines").checked;
      try {
        const res = await apiPostJson("/api/sync-to-mod", {
          dry_run: dryRun,
          include_textures,
          include_machines,
        });
        logEl.classList.remove("hidden");
        const header = dryRun
          ? `[预览] 将同步 ${res.count} 个文件到 src/main/：`
          : `[完成] 已同步 ${res.copied} 个文件到 Mod src/main/：`;
        logEl.textContent = `${header}\n` + res.files.map((f) => `  • ${f}`).join("\n");
        toast(dryRun ? `预览就绪：共 ${res.count} 个文件` : `已同步 ${res.copied} 个文件到 Mod src/`);
      } catch (err) {
        logEl.classList.remove("hidden");
        logEl.textContent = `错误: ${err.message}`;
        toast(`同步失败: ${err.message}`, true);
      }
    }

    document.getElementById("btnPreviewSync").onclick = () => runModSync(true);
    document.getElementById("btnExecSync").onclick = () => {
      if (!window.confirm("确认将最新贴图与 client/ui Java 运行时同步写入 Mod 的 src/main/ 吗？")) return;
      runModSync(false);
    };

    // Download 256x256 PNG directly
    document.getElementById("btnDownloadPng").onclick = async () => {
      if (!state.current) return;
      try {
        const res = await fetch("/api/download-texture", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(state.current),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const blob = await res.blob();
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = `${state.current.meta.id}.png`;
        a.click();
        URL.revokeObjectURL(a.href);
        toast(`已下载 ${state.current.meta.id}.png (256×256)`);
      } catch (err) {
        toast(`下载失败: ${err.message}`, true);
      }
    };

    document.getElementById("btnCopyCode").onclick = async () => {
      const text = els.codePreview.textContent || "";
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(text);
        } else {
          const ta = document.createElement("textarea");
          ta.value = text;
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          document.body.removeChild(ta);
        }
        toast("代码已复制到剪贴板");
      } catch (err) {
        toast(`复制失败: ${err.message}`, true);
      }
    };

    document.querySelectorAll("#widgetPalette .pal-btn").forEach((btn) => {
      btn.onclick = () => addWidget(btn.dataset.add);
    });

    document.querySelectorAll(".drawer-tabs .tab-btn").forEach((btn) => {
      btn.onclick = () => {
        document.querySelectorAll(".drawer-tabs .tab-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.activeCodeTab = btn.dataset.codetab;
        renderCodeTab();
      };
    });

    document.querySelectorAll(".right-tabs .rtab-btn").forEach((btn) => {
      btn.onclick = () => {
        document.querySelectorAll(".right-tabs .rtab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".rtab-pane").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(`rtab-${btn.dataset.rtab}`).classList.add("active");
      };
    });

    // Quick Alignment & Layer Order bar
    document.querySelectorAll("#alignBar button").forEach((btn) => {
      btn.onclick = () => {
        const wg = state.current?.widgets?.find((w) => w.id === state.selectedWidgetId);
        if (!wg) return;
        pushUndoSnapshot();
        const act = btn.dataset.align;
        const cw = state.current.meta.width || 210;
        if (act === "center-x") {
          const targetX = Math.round((cw - wg.w) / 2);
          moveWidgetBy(wg, targetX - wg.x, 0);
        } else if (act === "center-bay-y") {
          const targetY = Math.round(27 + (62 - wg.h) / 2);
          moveWidgetBy(wg, 0, targetY - wg.y);
        } else if (act === "layer-up" || act === "layer-down") {
          const arr = state.current.widgets;
          const idx = arr.indexOf(wg);
          const swap = act === "layer-up" ? idx - 1 : idx + 1;
          if (swap >= 0 && swap < arr.length) {
            [arr[idx], arr[swap]] = [arr[swap], arr[idx]];
          }
        }
        markDirty();
        renderLayerList();
        renderWidgetPropForm();
        scheduleRefreshTextureAndCode(true);
      };
    });

    // Status pills & Simulation sliders
    document.querySelectorAll("#statusPills .pill").forEach((btn) => {
      btn.onclick = () => {
        if (!state.current) return;
        state.current.simulation.status = btn.dataset.status;
        syncSimControls();
      };
    });

    ["progress", "progress_2", "energy", "fluid", "burn", "altitude_y"].forEach((key) => {
      const inp = document.getElementById(`sim_${key}`);
      inp.oninput = () => {
        if (!state.current) return;
        state.simAutoLoop = false;
        els.simAutoLoop.checked = false;
        const v = Number(inp.value);
        state.current.simulation[key] = key === "altitude_y" ? v : v / 100;
        syncSimControls();
      };
    });

    // Motion controls
    const bindMotion = (id, fn) => {
      document.getElementById(id).oninput = (e) => {
        if (!state.current) return;
        pushUndoSnapshot();
        fn(e.target);
        markDirty();
        scheduleRefreshTextureAndCode();
      };
    };
    bindMotion("mot_boot_mode", (el) => { state.current.motion.boot.mode = el.value; state.bootStartMs = performance.now(); });
    bindMotion("mot_boot_easing", (el) => { state.current.motion.boot.easing = el.value; state.bootStartMs = performance.now(); });
    bindMotion("mot_boot_duration", (el) => { state.current.motion.boot.duration_ms = parseInt(el.value || "0", 10); });
    bindMotion("mot_scan_speed", (el) => { state.current.motion.ambient.scanline_speed_px_s = parseFloat(el.value || "0"); });
    bindMotion("mot_scan_alpha", (el) => { state.current.motion.ambient.scanline_alpha = parseFloat(el.value || "0"); });
    bindMotion("mot_pulse_period", (el) => { state.current.motion.flow.pulse_period_ms = parseInt(el.value || "500", 10); });
    bindMotion("mot_scan_enabled", (el) => { state.current.motion.ambient.scanline_enabled = el.checked; });
    bindMotion("mot_lock_flash", (el) => { state.current.motion.boot.bracket_lock_flash = el.checked; });
    bindMotion("mot_hover_reticle", (el) => { state.current.motion.hover.reticle_enabled = el.checked; });

    // Meta controls
    const bindMeta = (id, key, isNum = false) => {
      document.getElementById(id).oninput = (e) => {
        if (!state.current) return;
        pushUndoSnapshot();
        state.current.meta[key] = isNum ? parseInt(e.target.value || "180", 10) : e.target.value;
        if (key === "theme") {
          const th = state.themes[e.target.value];
          if (th) {
            state.current.meta.era_badge = th.era_badge;
            document.getElementById("meta_era_badge").value = th.era_badge;
          }
        }
        markDirty();
        syncCanvasSize();
        renderMachineList();
        els.stageEraBadge.textContent = state.current.meta.era_badge;
        els.stageMachineTitle.textContent = `${state.current.meta.name_zh} (${state.current.meta.code})`;
        scheduleRefreshTextureAndCode();
      };
    };
    bindMeta("meta_theme", "theme");
    bindMeta("meta_id", "id");
    bindMeta("meta_name_zh", "name_zh");
    bindMeta("meta_code", "code");
    bindMeta("meta_era_badge", "era_badge");
    bindMeta("meta_serial", "serial");
    bindMeta("meta_width", "width", true);
    bindMeta("meta_height", "height", true);

    document.getElementById("btnDupWidget").onclick = duplicateSelectedWidget;
    document.getElementById("btnDelWidget").onclick = deleteSelectedWidget;

    // Resizable bottom code drawer
    let resizingDrawer = false;
    els.drawerResizer.addEventListener("mousedown", (e) => {
      resizingDrawer = true;
      e.preventDefault();
    });
    window.addEventListener("mousemove", (e) => {
      if (!resizingDrawer) return;
      const newH = Math.max(90, Math.min(window.innerHeight * 0.55, window.innerHeight - e.clientY));
      els.codeDrawer.style.height = `${Math.round(newH)}px`;
    });
    window.addEventListener("mouseup", () => {
      resizingDrawer = false;
    });

    // Canvas mouse drag, resize handle & hover
    els.canvas.addEventListener("mousedown", (e) => {
      const { px, py } = canvasPointFromEvent(e);
      const selected = state.current?.widgets?.find((w) => w.id === state.selectedWidgetId);
      if (selected && isOnResizeHandle(selected, px, py)) {
        pushUndoSnapshot();
        state.drag = {
          mode: "resize",
          widget: selected,
          startX: px,
          startY: py,
          origW: selected.w,
          origH: selected.h,
        };
        return;
      }

      const hit = hitTestWidget(px, py);
      if (hit) {
        state.selectedWidgetId = hit.id;
        state.drag = {
          mode: "move",
          widget: hit,
          offsetX: px - hit.x,
          offsetY: py - hit.y,
          snapshotPushed: false,
        };
        renderLayerList();
        renderWidgetPropForm();
      } else {
        state.selectedWidgetId = null;
        renderLayerList();
        renderWidgetPropForm();
      }
    });

    window.addEventListener("mousemove", (e) => {
      const { px, py } = canvasPointFromEvent(e);
      if (px >= 0 && py >= 0 && state.current && px <= state.current.meta.width && py <= state.current.meta.height) {
        els.cursorCoord.textContent = `X: ${px}  Y: ${py}`;
        state.mousePos = { px, py };
        state.hoveredWidget = hitTestWidget(px, py);
        const sel = state.current.widgets.find((w) => w.id === state.selectedWidgetId);
        els.canvas.style.cursor = sel && isOnResizeHandle(sel, px, py) ? "nwse-resize" : "crosshair";
      } else {
        state.hoveredWidget = null;
        state.mousePos = null;
      }

      if (state.drag) {
        const wg = state.drag.widget;
        if (state.drag.mode === "resize") {
          let nw = state.drag.origW + (px - state.drag.startX);
          let nh = state.drag.origH + (py - state.drag.startY);
          if (state.snap2px) {
            nw = Math.round(nw / 2) * 2;
            nh = Math.round(nh / 2) * 2;
          }
          wg.w = Math.max(8, Math.min((state.current.meta.width || 210) - wg.x - 2, nw));
          wg.h = Math.max(4, Math.min((state.current.meta.height || 184) - wg.y - 2, nh));
          markDirty();
          renderWidgetPropForm();
          renderLayerList();
          scheduleRefreshTextureAndCode();
        } else {
          if (!state.drag.snapshotPushed) {
            pushUndoSnapshot();
            state.drag.snapshotPushed = true;
          }
          let nx = px - state.drag.offsetX;
          let ny = py - state.drag.offsetY;
          if (state.snap2px) {
            const smart = computeSmartSnap(wg, nx, ny);
            nx = smart.guides.some((g) => g.axis === "x") ? smart.x : Math.round(nx / 2) * 2;
            ny = smart.guides.some((g) => g.axis === "y") ? smart.y : Math.round(ny / 2) * 2;
            state.snapGuides = smart.guides;
          } else {
            state.snapGuides = [];
          }
          moveWidgetBy(wg, nx - wg.x, ny - wg.y);
          markDirty();
          renderWidgetPropForm();
          renderLayerList();
          scheduleRefreshTextureAndCode();
        }
      }
    });

    window.addEventListener("mouseup", () => {
      if (state.drag) {
        state.drag = null;
        state.snapGuides = [];
        scheduleRefreshTextureAndCode(true);
      }
    });

    window.addEventListener("beforeunload", (e) => {
      if (state.dirtyIds.size > 0) {
        e.preventDefault();
        e.returnValue = "";
      }
    });

    // Global keyboard shortcuts
    window.addEventListener("keydown", (e) => {
      const inInput = ["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement?.tagName);
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
        e.preventDefault();
        saveCurrentBlueprint();
        return;
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z" && !inInput) {
        e.preventDefault();
        if (e.shiftKey) performRedo();
        else performUndo();
        return;
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y" && !inInput) {
        e.preventDefault();
        performRedo();
        return;
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "d" && !inInput) {
        e.preventDefault();
        duplicateSelectedWidget();
        return;
      }
      if (e.key === "Escape") {
        ["modalNewMachine", "modalExport", "modalHelp"].forEach(closeModal);
        els.lintPopover.classList.add("hidden");
        state.selectedWidgetId = null;
        renderLayerList();
        renderWidgetPropForm();
        return;
      }
      if (inInput) return;

      if (e.code === "Space") {
        e.preventDefault();
        state.bootStartMs = performance.now();
        toast("已触发开机自检动画");
        return;
      }

      const wg = state.current?.widgets?.find((w) => w.id === state.selectedWidgetId);
      if (!wg) return;
      const step = e.shiftKey ? 4 : 1;
      let changed = false;
      if (e.key === "ArrowLeft") { pushUndoSnapshot(); moveWidgetBy(wg, -step, 0); changed = true; }
      if (e.key === "ArrowRight") { pushUndoSnapshot(); moveWidgetBy(wg, step, 0); changed = true; }
      if (e.key === "ArrowUp") { pushUndoSnapshot(); moveWidgetBy(wg, 0, -step); changed = true; }
      if (e.key === "ArrowDown") { pushUndoSnapshot(); moveWidgetBy(wg, 0, step); changed = true; }
      if (e.key === "Delete") {
        deleteSelectedWidget();
        e.preventDefault();
        return;
      }
      if (changed) {
        e.preventDefault();
        markDirty();
        renderLayerList();
        renderWidgetPropForm();
        scheduleRefreshTextureAndCode();
      }
    });
  }

  function startAnimationLoop() {
    let lastTs = performance.now();
    let lastDomSync = 0;
    function tick(now) {
      const dt = (now - lastTs) / 1000;
      lastTs = now;

      if (state.current) {
        if (state.simAutoLoop && state.current.simulation.status === "active") {
          const sim = state.current.simulation;
          sim.progress = (sim.progress + dt * 0.28) % 1;
          sim.progress_2 = (sim.progress_2 + dt * 0.21) % 1;
          sim.burn = 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(now / 1600));
          sim.energy = 0.22 + 0.72 * (0.5 + 0.5 * Math.sin(now / 2600));
          sim.fluid = 0.25 + 0.68 * (0.5 + 0.5 * Math.cos(now / 2200));
          // Throttle DOM slider updates to ~15fps so UI stays buttery smooth
          if (now - lastDomSync > 66) {
            syncSimControls();
            lastDomSync = now;
          }
        }

        const theme = state.themes[state.current.meta.theme] || Object.values(state.themes)[0];
        const sel = state.current.widgets.find((w) => w.id === state.selectedWidgetId);
        if (theme) {
          window.UegMotionRuntime.renderFrame({
            ctx,
            baseImage: state.baseImage,
            blueprint: state.current,
            theme,
            sim: state.current.simulation,
            bootStartMs: state.bootStartMs,
            nowMs: now,
            hoveredWidget: state.hoveredWidget,
            selectedId: state.selectedWidgetId,
            showGrid: state.showGrid,
            showBounds: state.showBounds,
            showMockItems: state.showMockItems,
            showSlotCoords: state.showSlotCoords,
            snapGuides: state.snapGuides,
            mousePos: state.mousePos,
            resizableSelected: Boolean(sel && RESIZABLE_TYPES.has(sel.type)),
          });
        }
      }
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  async function init() {
    const cfg = await apiGet("/api/config");
    state.themes = cfg.themes;
    state.bootModes = cfg.boot_modes;
    state.easingCurves = cfg.easing_curves;
    state.archetypes = cfg.archetypes || [];
    state.blueprints = cfg.blueprints;

    const themeSel = document.getElementById("meta_theme");
    const newThemeSel = document.getElementById("new_theme");
    Object.values(state.themes).forEach((t) => {
      [themeSel, newThemeSel].forEach((sel) => {
        const o = document.createElement("option");
        o.value = t.id;
        o.textContent = t.name;
        sel.appendChild(o);
      });
    });

    const archSel = document.getElementById("new_archetype");
    state.archetypes.forEach((a) => {
      const o = document.createElement("option");
      o.value = a.id;
      o.textContent = a.label;
      archSel.appendChild(o);
    });
    archSel.onchange = () => {
      const found = state.archetypes.find((a) => a.id === archSel.value);
      if (found && found.theme) newThemeSel.value = found.theme;
    };

    const bootSel = document.getElementById("mot_boot_mode");
    Object.entries(state.bootModes).forEach(([k, v]) => {
      const o = document.createElement("option");
      o.value = k;
      o.textContent = `${v.label} (${k})`;
      bootSel.appendChild(o);
    });

    const easeSel = document.getElementById("mot_boot_easing");
    Object.entries(state.easingCurves).forEach(([k, desc]) => {
      const o = document.createElement("option");
      o.value = k;
      o.textContent = `${k}`;
      o.title = desc;
      easeSel.appendChild(o);
    });

    bindEvents();
    if (state.blueprints.length > 0) {
      selectMachine(state.blueprints[0].meta.id);
    }
    startAnimationLoop();
  }

  init().catch((err) => {
    toast(`初始化失败: ${err.message}`, true);
  });
})();
