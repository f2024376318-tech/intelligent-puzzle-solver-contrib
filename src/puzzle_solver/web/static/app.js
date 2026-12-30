"use strict";

const state = {
  presets: null,
  sudoku: {
    given: Array.from({ length: 9 }, () => Array(9).fill(0)),
    grid: Array.from({ length: 9 }, () => Array(9).fill(0)),
    lastHint: null,
    traceTimer: null,
  },
  sliding: {
    current: [4, 1, 2, 7, 5, 3, 0, 8, 6],
    goal: [1, 2, 3, 4, 5, 6, 7, 8, 0],
    pathStates: [],
    pathIdx: 0,
    playTimer: null,
  },
  nqueens: {
    n: 8,
    placement: [],
  },
};

async function api(path, method = "GET", body = null) {
  const opts = { method, headers: {} };
  if (body !== null) {
    opts.headers["Content-Type"] = "application/json";
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(path, opts);
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.error || `HTTP ${res.status}`);
  }
  return data;
}

function setBadge(el, text, variant = "indigo") {
  el.textContent = text;
  el.className = `badge badge-${variant}`;
}

function parseGridStr(str) {
  const g = [];
  for (let r = 0; r < 9; r++) {
    const row = [];
    for (let c = 0; c < 9; c++) {
      row.push(Number(str[r * 9 + c]) || 0);
    }
    g.push(row);
  }
  return g;
}

function cloneGrid(g) {
  return g.map((r) => r.slice());
}

// ============================================================
// Navigation Tabs
// ============================================================
function initTabs() {
  document.querySelectorAll(".nav-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-tab").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
      if (btn.dataset.tab === "benchmarks") {
        loadBenchmarks();
      }
    });
  });
}

// ============================================================
// Sudoku Module
// ============================================================
function renderSudokuBoard(highlightCells = [], conflictKeys = new Set(), activeCell = null) {
  const board = document.getElementById("sudoku-board");
  board.innerHTML = "";
  const focusSet = new Set(highlightCells.map((p) => `${p.row},${p.col}`));

  for (let r = 0; r < 9; r++) {
    for (let c = 0; c < 9; c++) {
      const input = document.createElement("input");
      input.type = "text";
      input.inputMode = "numeric";
      input.maxLength = 1;
      input.className = "sudoku-cell";
      input.setAttribute("aria-label", `Row ${r + 1} Column ${c + 1}`);
      if (c === 2 || c === 5) input.classList.add("box-right");
      if (r === 2 || r === 5) input.classList.add("box-bottom");
      if (state.sudoku.given[r][c] !== 0) input.classList.add("given");
      if (focusSet.has(`${r},${c}`)) input.classList.add("hint-focus");
      if (conflictKeys.has(`${r},${c}`)) input.classList.add("conflict");
      if (activeCell && activeCell.row === r && activeCell.col === c) {
        input.classList.add("trace-active");
      }
      const val = state.sudoku.grid[r][c];
      input.value = val === 0 ? "" : String(val);
      input.readOnly = state.sudoku.given[r][c] !== 0;

      input.addEventListener("input", () => {
        const cleaned = input.value.replace(/[^1-9]/g, "");
        input.value = cleaned.slice(0, 1);
        state.sudoku.grid[r][c] = cleaned ? Number(cleaned[0]) : 0;
        clearHintUI();
        validateSudokuLive();
      });

      board.appendChild(input);
    }
  }
}

function clearHintUI() {
  state.sudoku.lastHint = null;
  document.getElementById("btn-apply-hint").hidden = true;
}

function stopSudokuTrace() {
  if (state.sudoku.traceTimer) {
    clearInterval(state.sudoku.traceTimer);
    state.sudoku.traceTimer = null;
  }
}

async function validateSudokuLive() {
  try {
    const res = await api("/api/sudoku/validate", "POST", { grid: state.sudoku.grid });
    const badge = document.getElementById("sudoku-status-badge");
    if (res.valid) {
      setBadge(badge, "Consistent", "emerald");
    } else {
      setBadge(badge, `${res.conflicts.length} Conflict(s)`, "danger");
    }
  } catch (_) {
    // Ignore transient edits
  }
}

function loadSudokuPreset(idx) {
  stopSudokuTrace();
  const preset = state.presets.sudoku[idx];
  const g = parseGridStr(preset.grid);
  state.sudoku.given = cloneGrid(g);
  state.sudoku.grid = cloneGrid(g);
  clearHintUI();
  document.getElementById("sudoku-trace-status").textContent = `${preset.difficulty.toUpperCase()} (${preset.givens} givens)`;
  setBadge(document.getElementById("sudoku-status-badge"), "Ready", "indigo");
  renderSudokuBoard();
}

function renderSingleResult(containerId, res) {
  const el = document.getElementById(containerId);
  const status = res.solved ? "Solved" : res.timed_out ? "Timeout" : "Unsolved";
  el.innerHTML = `
    <div class="kpi-grid">
      <div class="kpi"><div class="kpi-label">Status</div><div class="kpi-value">${status}</div></div>
      <div class="kpi"><div class="kpi-label">Runtime</div><div class="kpi-value">${res.runtime_ms.toFixed(2)} ms</div></div>
      <div class="kpi"><div class="kpi-label">Nodes</div><div class="kpi-value">${res.nodes_explored.toLocaleString()}</div></div>
    </div>
    <div class="mono-muted">${res.algorithm} &bull; Backtracks: ${res.backtracks.toLocaleString()}</div>
  `;
}

function renderCompareTable(containerId, rows, colLabel = "Backtracks", colKey = "backtracks") {
  const el = document.getElementById(containerId);
  const trs = rows
    .map((r) => {
      const status = r.solved ? "Solved" : r.timed_out ? "Timeout" : "No";
      const badgeCls = r.solved ? "badge-emerald" : "badge-warn";
      const extraVal = r[colKey] === null || r[colKey] === undefined ? "—" : Number(r[colKey]).toLocaleString();
      return `
        <tr>
          <td><strong>${r.algorithm}</strong></td>
          <td><span class="badge ${badgeCls}">${status}</span></td>
          <td class="num">${r.runtime_ms.toFixed(2)}</td>
          <td class="num">${r.nodes_explored.toLocaleString()}</td>
          <td class="num">${extraVal}</td>
        </tr>
      `;
    })
    .join("");
  el.innerHTML = `
    <div class="data-table-wrap">
      <table class="data-table">
        <thead>
          <tr><th>Algorithm</th><th>Status</th><th class="num">Time (ms)</th><th class="num">Nodes</th><th class="num">${colLabel}</th></tr>
        </thead>
        <tbody>${trs}</tbody>
      </table>
    </div>
  `;
}

function initSudoku() {
  const presetSel = document.getElementById("sudoku-preset");
  state.presets.sudoku.forEach((p, idx) => {
    const opt = document.createElement("option");
    opt.value = String(idx);
    opt.textContent = `${p.name} (${p.difficulty}, ${p.givens} clues)`;
    presetSel.appendChild(opt);
  });
  presetSel.addEventListener("change", () => loadSudokuPreset(Number(presetSel.value)));
  loadSudokuPreset(0);

  document.getElementById("btn-sudoku-solve").addEventListener("click", async () => {
    stopSudokuTrace();
    const algo = document.getElementById("sudoku-algo").value;
    const badge = document.getElementById("sudoku-status-badge");
    setBadge(badge, "Solving...", "indigo");
    try {
      const res = await api("/api/sudoku/solve", "POST", {
        grid: state.sudoku.grid,
        algo,
        timeout_s: 4.0,
      });
      renderSingleResult("sudoku-metrics", res);
      if (res.solved && res.solution) {
        state.sudoku.grid = res.solution;
        renderSudokuBoard();
        setBadge(badge, "Solved", "emerald");
      } else {
        setBadge(badge, res.timed_out ? "Timed Out" : "Unsolved", "warn");
      }
    } catch (err) {
      setBadge(badge, "Invalid Board", "danger");
      document.getElementById("sudoku-metrics").innerHTML = `<p class="metrics-placeholder">${err.message}</p>`;
    }
  });

  document.getElementById("btn-sudoku-hint").addEventListener("click", async () => {
    stopSudokuTrace();
    const level = Number(document.getElementById("sudoku-hint-level").value);
    const body = document.getElementById("sudoku-hint-body");
    try {
      const data = await api("/api/sudoku/hint", "POST", { grid: state.sudoku.grid, level });
      if (!data.hint) {
        body.textContent = data.message || "No hint available.";
        clearHintUI();
        return;
      }
      const h = data.hint;
      state.sudoku.lastHint = h;
      body.innerHTML = `
        <div class="hint-rule-tag">Level ${h.level} &bull; ${h.rule}</div>
        <div><strong>${h.summary}</strong></div>
        <div style="margin-top:6px;">${h.explanation}</div>
        ${h.unit_name ? `<div class="mono-muted" style="margin-top:6px;">Scope: ${h.unit_name}</div>` : ""}
      `;
      document.getElementById("btn-apply-hint").hidden = h.value === null || h.value === undefined;
      renderSudokuBoard(h.focus_cells || []);
    } catch (err) {
      body.textContent = err.message;
    }
  });

  document.getElementById("btn-apply-hint").addEventListener("click", () => {
    const h = state.sudoku.lastHint;
    if (!h || h.value === null || h.value === undefined) return;
    state.sudoku.grid[h.row][h.col] = h.value;
    clearHintUI();
    renderSudokuBoard();
    validateSudokuLive();
  });

  document.getElementById("btn-sudoku-animate").addEventListener("click", async () => {
    stopSudokuTrace();
    const algo = document.getElementById("sudoku-algo").value;
    const supported = ["naive", "csp", "ac3", "logic_csp"].includes(algo) ? algo : "logic_csp";
    const statusEl = document.getElementById("sudoku-trace-status");
    statusEl.textContent = "Capturing trace...";
    try {
      const base = cloneGrid(state.sudoku.given);
      const res = await api("/api/sudoku/solve", "POST", {
        grid: base,
        algo: supported,
        record_steps: true,
        timeout_s: 4.0,
      });
      renderSingleResult("sudoku-metrics", res);
      const steps = (res.extra && res.extra.steps) || [];
      if (!steps.length) {
        if (res.solution) state.sudoku.grid = res.solution;
        renderSudokuBoard();
        statusEl.textContent = "Solved directly (0 trace steps).";
        return;
      }
      state.sudoku.grid = cloneGrid(base);
      let i = 0;
      state.sudoku.traceTimer = setInterval(() => {
        if (i >= steps.length) {
          stopSudokuTrace();
          if (res.solution) state.sudoku.grid = res.solution;
          renderSudokuBoard();
          statusEl.textContent = `Trace complete (${steps.length} steps).`;
          setBadge(document.getElementById("sudoku-status-badge"), res.solved ? "Solved" : "Done", "emerald");
          return;
        }
        const s = steps[i++];
        state.sudoku.grid[s.row][s.col] = s.value;
        statusEl.textContent = `Step ${i}/${steps.length}: ${s.kind} (${s.note})`;
        renderSudokuBoard([], new Set(), { row: s.row, col: s.col });
      }, 35);
    } catch (err) {
      statusEl.textContent = err.message;
    }
  });

  document.getElementById("btn-sudoku-compare").addEventListener("click", async () => {
    stopSudokuTrace();
    const badge = document.getElementById("sudoku-status-badge");
    setBadge(badge, "Benchmarking...", "indigo");
    try {
      const data = await api("/api/sudoku/compare", "POST", {
        grid: state.sudoku.given.some((r) => r.some((v) => v !== 0)) ? state.sudoku.given : state.sudoku.grid,
        timeout_s: 2.5,
      });
      renderCompareTable("sudoku-metrics", data.results, "Backtracks", "backtracks");
      setBadge(badge, "Compared 6 Solvers", "emerald");
    } catch (err) {
      setBadge(badge, "Error", "danger");
      document.getElementById("sudoku-metrics").innerHTML = `<p class="metrics-placeholder">${err.message}</p>`;
    }
  });

  document.getElementById("btn-sudoku-reset").addEventListener("click", () => {
    loadSudokuPreset(Number(presetSel.value));
  });

  document.getElementById("btn-sudoku-clear").addEventListener("click", () => {
    stopSudokuTrace();
    state.sudoku.given = Array.from({ length: 9 }, () => Array(9).fill(0));
    state.sudoku.grid = Array.from({ length: 9 }, () => Array(9).fill(0));
    clearHintUI();
    renderSudokuBoard();
    setBadge(document.getElementById("sudoku-status-badge"), "Blank", "indigo");
  });
}

// ============================================================
// 8-Puzzle Module
// ============================================================
function stopSlidePlay() {
  if (state.sliding.playTimer) {
    clearInterval(state.sliding.playTimer);
    state.sliding.playTimer = null;
  }
}

function renderSlidingBoard() {
  const board = document.getElementById("sliding-board");
  board.innerHTML = "";
  const arr = state.sliding.current;
  const zeroIdx = arr.indexOf(0);
  const zr = Math.floor(zeroIdx / 3);
  const zc = zeroIdx % 3;

  arr.forEach((tile, idx) => {
    const btn = document.createElement("button");
    btn.className = "slide-tile" + (tile === 0 ? " empty" : "");
    btn.textContent = tile === 0 ? "" : String(tile);
    btn.setAttribute("aria-label", tile === 0 ? "Empty slot" : `Tile ${tile}`);
    btn.addEventListener("click", () => {
      if (tile === 0) return;
      const r = Math.floor(idx / 3);
      const c = idx % 3;
      if (Math.abs(r - zr) + Math.abs(c - zc) === 1) {
        stopSlidePlay();
        [arr[idx], arr[zeroIdx]] = [arr[zeroIdx], arr[idx]];
        state.sliding.pathStates = [];
        state.sliding.pathIdx = 0;
        updateSlideControls();
        renderSlidingBoard();
      }
    });
    board.appendChild(btn);
  });
}

function updateSlideControls() {
  const total = Math.max(0, state.sliding.pathStates.length - 1);
  document.getElementById("sliding-step-label").textContent = `Step ${state.sliding.pathIdx} / ${total}`;
  document.getElementById("btn-slide-prev").disabled = state.sliding.pathIdx <= 0;
  document.getElementById("btn-slide-next").disabled = state.sliding.pathIdx >= total;
  document.getElementById("btn-slide-play").disabled = total === 0;
}

function loadSlidingPreset(idx) {
  stopSlidePlay();
  const p = state.presets.sliding[idx];
  state.sliding.current = p.state.slice();
  state.sliding.goal = p.goal.slice();
  state.sliding.pathStates = [];
  state.sliding.pathIdx = 0;
  const badge = document.getElementById("sliding-parity-badge");
  setBadge(badge, p.difficulty === "edge" ? "Unsolvable" : "Preset Loaded", p.difficulty === "edge" ? "danger" : "emerald");
  updateSlideControls();
  renderSlidingBoard();
}

function shuffleSliding() {
  stopSlidePlay();
  const arr = state.sliding.goal.slice();
  let zero = arr.indexOf(0);
  let last = -1;
  for (let i = 0; i < 24; i++) {
    const r = Math.floor(zero / 3);
    const c = zero % 3;
    const moves = [];
    if (r > 0) moves.push(zero - 3);
    if (r < 2) moves.push(zero + 3);
    if (c > 0) moves.push(zero - 1);
    if (c < 2) moves.push(zero + 1);
    const choices = moves.filter((m) => m !== last);
    const nxt = choices[Math.floor(Math.random() * choices.length)];
    [arr[zero], arr[nxt]] = [arr[nxt], arr[zero]];
    last = zero;
    zero = nxt;
  }
  state.sliding.current = arr;
  state.sliding.pathStates = [];
  state.sliding.pathIdx = 0;
  setBadge(document.getElementById("sliding-parity-badge"), "Solvable (Shuffled)", "emerald");
  updateSlideControls();
  renderSlidingBoard();
}

function initSliding() {
  const sel = document.getElementById("sliding-preset");
  state.presets.sliding.forEach((p, idx) => {
    const opt = document.createElement("option");
    opt.value = String(idx);
    opt.textContent = p.name;
    sel.appendChild(opt);
  });
  sel.value = "2";
  sel.addEventListener("change", () => loadSlidingPreset(Number(sel.value)));
  loadSlidingPreset(2);

  document.getElementById("btn-sliding-solve").addEventListener("click", async () => {
    stopSlidePlay();
    const algo = document.getElementById("sliding-algo").value;
    const res = await api("/api/sliding/solve", "POST", {
      state: state.sliding.current,
      goal: state.sliding.goal,
      algo,
      timeout_s: 4.0,
    });
    const badge = document.getElementById("sliding-parity-badge");
    setBadge(badge, res.solvable ? (res.solved ? `Solved (${res.path_length} moves)` : "Timeout") : "Unsolvable Parity", res.solved ? "emerald" : "danger");
    renderSingleResult("sliding-metrics", res);
    if (res.solved && res.solution && res.solution.states) {
      state.sliding.pathStates = res.solution.states;
      state.sliding.pathIdx = 0;
      state.sliding.current = res.solution.states[0].slice();
      updateSlideControls();
      renderSlidingBoard();
    }
  });

  document.getElementById("btn-sliding-compare").addEventListener("click", async () => {
    stopSlidePlay();
    const data = await api("/api/sliding/compare", "POST", {
      state: state.sliding.current,
      goal: state.sliding.goal,
      timeout_s: 2.5,
    });
    renderCompareTable("sliding-metrics", data.results, "Path Len", "path_length");
    setBadge(document.getElementById("sliding-parity-badge"), data.solvable ? "Compared 6 Search Algos" : "Unsolvable Parity", data.solvable ? "emerald" : "danger");
  });

  document.getElementById("btn-sliding-shuffle").addEventListener("click", shuffleSliding);
  document.getElementById("btn-sliding-reset").addEventListener("click", () => loadSlidingPreset(Number(sel.value)));

  document.getElementById("btn-slide-prev").addEventListener("click", () => {
    stopSlidePlay();
    if (state.sliding.pathIdx > 0) {
      state.sliding.pathIdx--;
      state.sliding.current = state.sliding.pathStates[state.sliding.pathIdx].slice();
      updateSlideControls();
      renderSlidingBoard();
    }
  });

  document.getElementById("btn-slide-next").addEventListener("click", () => {
    stopSlidePlay();
    if (state.sliding.pathIdx < state.sliding.pathStates.length - 1) {
      state.sliding.pathIdx++;
      state.sliding.current = state.sliding.pathStates[state.sliding.pathIdx].slice();
      updateSlideControls();
      renderSlidingBoard();
    }
  });

  document.getElementById("btn-slide-play").addEventListener("click", () => {
    if (state.sliding.playTimer) {
      stopSlidePlay();
      return;
    }
    if (state.sliding.pathIdx >= state.sliding.pathStates.length - 1) {
      state.sliding.pathIdx = 0;
    }
    state.sliding.playTimer = setInterval(() => {
      if (state.sliding.pathIdx >= state.sliding.pathStates.length - 1) {
        stopSlidePlay();
        return;
      }
      state.sliding.pathIdx++;
      state.sliding.current = state.sliding.pathStates[state.sliding.pathIdx].slice();
      updateSlideControls();
      renderSlidingBoard();
    }, 320);
  });
}

// ============================================================
// N-Queens Module
// ============================================================
const QUEEN_SVG = `<svg class="nq-queen" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 16L3 5l5.5 5L12 4l3.5 6L21 5l-2 11H5zm14 3c0 .6-.4 1-1 1H6c-.6 0-1-.4-1-1v-1h14v1z"/></svg>`;

function renderNQueensBoard() {
  const board = document.getElementById("nqueens-board");
  const n = state.nqueens.n;
  board.style.gridTemplateColumns = `repeat(${n}, 1fr)`;
  board.innerHTML = "";
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      const cell = document.createElement("div");
      cell.className = "nq-cell " + ((r + c) % 2 === 0 ? "light" : "dark");
      if (state.nqueens.placement[r] === c) {
        cell.innerHTML = QUEEN_SVG;
      }
      board.appendChild(cell);
    }
  }
}

function initNQueens() {
  const slider = document.getElementById("nqueens-n");
  const valEl = document.getElementById("nqueens-n-val");
  const badge = document.getElementById("nqueens-status-badge");

  slider.addEventListener("input", () => {
    state.nqueens.n = Number(slider.value);
    state.nqueens.placement = [];
    valEl.textContent = String(state.nqueens.n);
    setBadge(badge, `N = ${state.nqueens.n}`, "indigo");
    renderNQueensBoard();
  });

  document.getElementById("btn-nqueens-solve").addEventListener("click", async () => {
    const algo = document.getElementById("nqueens-algo").value;
    const res = await api("/api/nqueens/solve", "POST", { n: state.nqueens.n, algo, timeout_s: 4.0 });
    renderSingleResult("nqueens-metrics", res);
    if (res.solved && res.solution) {
      state.nqueens.placement = res.solution;
      renderNQueensBoard();
      setBadge(badge, `Solved (N=${state.nqueens.n})`, "emerald");
    } else {
      setBadge(badge, "Timeout / Unsolved", "warn");
    }
  });

  document.getElementById("btn-nqueens-compare").addEventListener("click", async () => {
    const data = await api("/api/nqueens/compare", "POST", { n: state.nqueens.n, timeout_s: 2.5 });
    renderCompareTable("nqueens-metrics", data.results, "Backtracks", "backtracks");
    const cspSol = data.results.find((r) => r.solved && r.solution);
    if (cspSol) {
      state.nqueens.placement = cspSol.solution;
      renderNQueensBoard();
    }
    setBadge(badge, `Compared (N=${state.nqueens.n})`, "emerald");
  });

  renderNQueensBoard();
}

// ============================================================
// Benchmarks Tab
// ============================================================
async function loadBenchmarks() {
  const container = document.getElementById("bench-content");
  const ts = document.getElementById("bench-timestamp");
  try {
    const data = await api("/api/benchmarks");
    if (data.missing || !data.summaries) {
      ts.textContent = "No results yet";
      container.innerHTML = `<p class="metrics-placeholder">Run <code>python scripts/run_benchmarks.py</code> to generate benchmark metrics.</p>`;
      return;
    }
    ts.textContent = `Generated: ${data.generated_at.slice(0, 19).replace("T", " ")} UTC`;
    const sections = [
      { key: "sudoku", title: "Sudoku Solvers (Baseline: Naive Backtracking)", baseline: "naive" },
      { key: "sliding", title: "8-Puzzle Search (Baseline: BFS)", baseline: "bfs" },
      { key: "nqueens", title: "N-Queens CSP Solvers (Baseline: Naive Backtracking)", baseline: "naive" },
    ];
    container.innerHTML = sections
      .map((s) => {
        const rows = data.summaries[s.key] || [];
        const maxMs = Math.max(...rows.map((r) => r.avg_runtime_ms), 1);
        const bars = rows
          .map((r) => {
            const pct = Math.max(2, (r.avg_runtime_ms / maxMs) * 100);
            const cls = r.algo_key === s.baseline ? "bar-fill baseline" : "bar-fill";
            return `
              <div class="bar-row">
                <span>${r.algorithm}</span>
                <div class="bar-track"><div class="${cls}" style="width:${pct.toFixed(1)}%"></div></div>
                <span class="mono" style="text-align:right">${r.avg_runtime_ms.toFixed(2)} ms</span>
              </div>
            `;
          })
          .join("");
        const trs = rows
          .map(
            (r) => `
            <tr>
              <td><strong>${r.algorithm}</strong></td>
              <td class="num">${r.solved}/${r.total} (${r.solve_rate_pct}%)</td>
              <td class="num">${r.timed_out}</td>
              <td class="num">${r.avg_runtime_ms.toFixed(3)}</td>
              <td class="num">${r.avg_nodes.toFixed(1)}</td>
            </tr>`
          )
          .join("");
        return `
          <div class="bench-section">
            <h3>${s.title}</h3>
            ${bars}
            <div class="data-table-wrap" style="margin-top:10px;">
              <table class="data-table">
                <thead><tr><th>Algorithm</th><th class="num">Solved</th><th class="num">Timeouts</th><th class="num">Avg ms</th><th class="num">Avg Nodes</th></tr></thead>
                <tbody>${trs}</tbody>
              </table>
            </div>
          </div>
        `;
      })
      .join("");
  } catch (err) {
    container.innerHTML = `<p class="metrics-placeholder">Failed to load benchmarks: ${err.message}</p>`;
  }
}

// Bootstrap
(async function main() {
  initTabs();
  state.presets = await api("/api/presets");
  initSudoku();
  initSliding();
  initNQueens();
})();
