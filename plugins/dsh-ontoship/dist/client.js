window.__ModuleLoader__.load({
  id: 'dsh-ontoship',
  factory: require => {
    var module = { exports: {} };
    var exports = module.exports;
var __defProp = Object.defineProperty;
var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
var __getOwnPropNames = Object.getOwnPropertyNames;
var __hasOwnProp = Object.prototype.hasOwnProperty;
var __export = (target, all) => {
  for (var name in all)
    __defProp(target, name, { get: all[name], enumerable: true });
};
var __copyProps = (to, from, except, desc) => {
  if (from && typeof from === "object" || typeof from === "function") {
    for (let key of __getOwnPropNames(from))
      if (!__hasOwnProp.call(to, key) && key !== except)
        __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
  }
  return to;
};
var __toCommonJS = (mod) => __copyProps(__defProp({}, "__esModule", { value: true }), mod);

// client-src/index.tsx
var index_exports = {};
__export(index_exports, {
  apply: () => apply,
  inject: () => inject
});
module.exports = __toCommonJS(index_exports);

// src/protocol.ts
var PANEL_CHANNEL = "/ontoship";
var PANEL_READ = "layouts/read";
var PANEL_WRITE = "layouts/write";

// client-src/api.ts
var PanelError = class extends Error {
  code;
  /** Structured facts of the refusal, such as the schema's violation sentences. */
  details;
  constructor(code, message, details) {
    super(message);
    this.name = "PanelError";
    this.code = code;
    this.details = details;
  }
};
function unwrap(result) {
  if (!result.ok) throw new PanelError(result.error.code, result.error.message, result.error.details);
  return result.value;
}
function createPanelApi(connection) {
  return {
    async read(signal) {
      if (connection.state.getSnapshot() !== "connected") {
        throw new PanelError("PANEL_OFFLINE", "\u043D\u0435\u0442 \u0441\u043E\u0435\u0434\u0438\u043D\u0435\u043D\u0438\u044F \u0441 \u0445\u043E\u0441\u0442\u043E\u043C DSH");
      }
      return unwrap(await connection.rpc.call(PANEL_CHANNEL, PANEL_READ, {}, signal));
    },
    async write(document2, expectedHash, signal) {
      if (connection.state.getSnapshot() !== "connected") {
        throw new PanelError("PANEL_OFFLINE", "\u043D\u0435\u0442 \u0441\u043E\u0435\u0434\u0438\u043D\u0435\u043D\u0438\u044F \u0441 \u0445\u043E\u0441\u0442\u043E\u043C DSH");
      }
      const payload = expectedHash === void 0 ? { document: document2 } : { document: document2, expectedHash };
      return unwrap(await connection.rpc.call(PANEL_CHANNEL, PANEL_WRITE, payload, signal));
    }
  };
}

// client-src/LayoutsPage.tsx
var import_react = require("react");

// src/panel-messages.ts
var REASONS = {
  LAYOUTS_CONFLICT: "\u0444\u0430\u0439\u043B \u0438\u0437\u043C\u0435\u043D\u0438\u043B\u0441\u044F \u0441\u043D\u0430\u0440\u0443\u0436\u0438 \u2014 \u043F\u0440\u0430\u0432\u043A\u0438 \u043D\u0435 \u0437\u0430\u043F\u0438\u0441\u0430\u043D\u044B",
  LAYOUTS_LOCKED: "\u0444\u0430\u0439\u043B \u0441\u0435\u0439\u0447\u0430\u0441 \u043F\u0438\u0448\u0435\u0442 \u0434\u0440\u0443\u0433\u043E\u0439 \u043F\u0440\u043E\u0446\u0435\u0441\u0441 \u2014 \u043F\u043E\u0432\u0442\u043E\u0440\u0438\u0442\u0435 \u0447\u0435\u0440\u0435\u0437 \u043D\u0435\u0441\u043A\u043E\u043B\u044C\u043A\u043E \u0441\u0435\u043A\u0443\u043D\u0434",
  LAYOUTS_LOCK_FAILED: "\u043D\u0435 \u0443\u0434\u0430\u043B\u043E\u0441\u044C \u0437\u0430\u0431\u043B\u043E\u043A\u0438\u0440\u043E\u0432\u0430\u0442\u044C \u0444\u0430\u0439\u043B",
  LAYOUTS_YAML: "\u0444\u0430\u0439\u043B \u043D\u0435 \u0440\u0430\u0437\u0431\u0438\u0440\u0430\u0435\u0442\u0441\u044F \u043A\u0430\u043A YAML",
  LAYOUTS_RENDER: "\u0444\u0430\u0439\u043B \u043D\u0435 \u0443\u0434\u0430\u043B\u043E\u0441\u044C \u0437\u0430\u043F\u0438\u0441\u0430\u0442\u044C \u0431\u0435\u0437 \u043F\u043E\u0442\u0435\u0440\u0438 \u043A\u043E\u043C\u043C\u0435\u043D\u0442\u0430\u0440\u0438\u0435\u0432",
  LAYOUTS_UNREADABLE: "\u0444\u0430\u0439\u043B \u043D\u0435 \u0443\u0434\u0430\u043B\u043E\u0441\u044C \u043F\u0440\u043E\u0447\u0438\u0442\u0430\u0442\u044C",
  LAYOUTS_NOT_LOADED: "\u0444\u0430\u0439\u043B \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043E\u043A \u0435\u0449\u0451 \u043D\u0435 \u043F\u0440\u043E\u0447\u0438\u0442\u0430\u043D",
  LAYOUTS_NOT_CONFIGURED: "\u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \u043D\u0435 \u043D\u0430\u0441\u0442\u0440\u043E\u0435\u043D\u0430 \u2014 \u0441\u043E\u0437\u0434\u0430\u0439\u0442\u0435 \u0435\u0451 \u0432 \u043F\u0430\u043D\u0435\u043B\u0438",
  NO_ACTIVE_LAYOUT: "\u0432 \u0444\u0430\u0439\u043B\u0435 \u043D\u0435\u0442 \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438",
  PANEL_OFFLINE: "\u043D\u0435\u0442 \u0441\u0432\u044F\u0437\u0438 \u0441 \u0445\u043E\u0441\u0442\u043E\u043C DSH",
  PANEL_FORBIDDEN: "\u043D\u0443\u0436\u0435\u043D \u0434\u043E\u0441\u0442\u0443\u043F \u0432\u043B\u0430\u0434\u0435\u043B\u044C\u0446\u0430",
  PANEL_ENDPOINT: "\u0445\u043E\u0441\u0442 \u043D\u0435 \u0437\u043D\u0430\u0435\u0442 \u044D\u0442\u0443 \u043E\u043F\u0435\u0440\u0430\u0446\u0438\u044E \u043F\u0430\u043D\u0435\u043B\u0438",
  PANEL_FAILED: "\u0445\u043E\u0441\u0442 \u043D\u0435 \u0441\u043C\u043E\u0433 \u0432\u044B\u043F\u043E\u043B\u043D\u0438\u0442\u044C \u043E\u043F\u0435\u0440\u0430\u0446\u0438\u044E"
};
function panelErrorTitle(code, action) {
  const lead = action === "read" ? "\u0420\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u043D\u0435 \u043F\u0440\u043E\u0447\u0438\u0442\u0430\u043D\u044B" : "\u041D\u0435 \u0441\u043E\u0445\u0440\u0430\u043D\u0435\u043D\u043E";
  if (code === "LAYOUTS_INVALID") {
    return action === "read" ? `${lead}: \u0444\u0430\u0439\u043B \u043D\u0435 \u043F\u0440\u043E\u0448\u0451\u043B \u043F\u0440\u043E\u0432\u0435\u0440\u043A\u0443` : `${lead}: \u043F\u0440\u0430\u0432\u043A\u0438 \u043D\u0435 \u043F\u0440\u043E\u0448\u043B\u0438 \u043F\u0440\u043E\u0432\u0435\u0440\u043A\u0443`;
  }
  return `${lead}: ${code === void 0 ? "\u043E\u043F\u0435\u0440\u0430\u0446\u0438\u044F \u043D\u0435 \u0443\u0434\u0430\u043B\u0430\u0441\u044C" : REASONS[code] ?? "\u043E\u043F\u0435\u0440\u0430\u0446\u0438\u044F \u043D\u0435 \u0443\u0434\u0430\u043B\u0430\u0441\u044C"}`;
}
function panelProblems(details) {
  if (typeof details !== "object" || details === null) return [];
  const raw = details.problems;
  if (!Array.isArray(raw)) return [];
  return raw.filter((item) => typeof item === "string" && item.length > 0);
}

// src/layout-edit.ts
function nextLayoutName(taken) {
  for (let index = 1; ; index++) {
    const name = `layout-${index}`;
    if (!taken.includes(name)) return name;
  }
}
function addLayout(document2) {
  const source = document2.layouts.find((layout) => layout.active) ?? document2.layouts[0];
  const name = nextLayoutName(document2.layouts.map((layout) => layout.name));
  for (const layout of document2.layouts) layout.active = false;
  document2.layouts.push({
    name,
    active: true,
    pool: source === void 0 ? [] : [...source.pool],
    roles: source === void 0 ? {} : { ...source.roles }
  });
  return name;
}
function renameLayout(document2, from, to) {
  const layout = document2.layouts.find((candidate) => candidate.name === from);
  if (layout === void 0 || from === to) return false;
  if (document2.layouts.some((candidate) => candidate.name === to)) return false;
  layout.name = to;
  return true;
}
function removeLayout(document2, name) {
  if (document2.layouts.length === 1) return false;
  const index = document2.layouts.findIndex((layout) => layout.name === name);
  if (index < 0) return false;
  const [removed] = document2.layouts.splice(index, 1);
  if (removed?.active === true) document2.layouts[0].active = true;
  return true;
}

// src/schema.ts
var NAME = /^[a-z0-9][a-z0-9-]*$/;
var NAME_RULE = "\u0434\u043E\u043F\u0443\u0441\u0442\u0438\u043C\u044B \u0441\u0442\u0440\u043E\u0447\u043D\u044B\u0435 \u043B\u0430\u0442\u0438\u043D\u0441\u043A\u0438\u0435 \u0431\u0443\u043A\u0432\u044B, \u0446\u0438\u0444\u0440\u044B \u0438 \u0434\u0435\u0444\u0438\u0441, \u043F\u0435\u0440\u0432\u044B\u0439 \u0441\u0438\u043C\u0432\u043E\u043B \u2014 \u0431\u0443\u043A\u0432\u0430 \u0438\u043B\u0438 \u0446\u0438\u0444\u0440\u0430";

// src/role-edit.ts
function addRole(document2, name, route) {
  if (name.trim() === "") {
    throw new Error("\u0438\u043C\u044F \u0440\u043E\u043B\u0438 \u043F\u0443\u0441\u0442\u043E\u0435: \u0440\u043E\u043B\u044C \u0431\u0435\u0437 \u0438\u043C\u0435\u043D\u0438 \u043D\u0435\u043A\u0443\u0434\u0430 \u0437\u0430\u043F\u0438\u0441\u0430\u0442\u044C");
  }
  if (!NAME.test(name)) {
    throw new Error(`\u0438\u043C\u044F \u0440\u043E\u043B\u0438 \xAB${name}\xBB \u043D\u0435 \u043F\u043E \u0444\u043E\u0440\u043C\u0430\u0442\u0443 \u2014 ${NAME_RULE}.`);
  }
  if (document2.layouts.some((layout) => Object.hasOwn(layout.roles, name))) {
    throw new Error(`\u0440\u043E\u043B\u044C \xAB${name}\xBB \u0443\u0436\u0435 \u0435\u0441\u0442\u044C \u0432 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430\u0445 \u0444\u0430\u0439\u043B\u0430: \u0438\u043C\u044F \u0440\u043E\u043B\u0438 \u043E\u0434\u043D\u043E \u043D\u0430 \u0432\u0435\u0441\u044C \u0444\u0430\u0439\u043B`);
  }
  if (route.trim() === "") {
    throw new Error(`\u0432\u044B\u0431\u0435\u0440\u0438\u0442\u0435 \u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0434\u043B\u044F \u0440\u043E\u043B\u0438 \xAB${name}\xBB: \u0440\u043E\u043B\u044C \u0431\u0435\u0437 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 \u043D\u0435 \u0437\u0430\u043F\u0443\u0441\u043A\u0430\u0435\u0442\u0441\u044F`);
  }
  if (!document2.routes.some((candidate) => candidate.name === route)) {
    throw new Error(`\u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 \xAB${route}\xBB \u043D\u0435\u0442 \u0441\u0440\u0435\u0434\u0438 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u043E\u0432 \u0444\u0430\u0439\u043B\u0430`);
  }
  for (const layout of document2.layouts) layout.roles[name] = route;
}
function removeRole(document2, name) {
  let removed = false;
  for (const layout of document2.layouts) {
    if (!Object.hasOwn(layout.roles, name)) continue;
    delete layout.roles[name];
    removed = true;
  }
  return removed;
}

// src/route-edit.ts
var FIELD_LABEL = {
  provider: "\u041F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440",
  model: "\u041C\u043E\u0434\u0435\u043B\u044C",
  effort: "\u0423\u0440\u043E\u0432\u0435\u043D\u044C",
  family: "\u0421\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E"
};
function routeEditProblem(current, next, familyTouched) {
  const empty = ["provider", "model", "effort", "family"].filter((field) => next[field].trim().length === 0);
  if (empty.length > 0) {
    return `\u0437\u0430\u043F\u043E\u043B\u043D\u0438\u0442\u0435 \u043F\u043E\u043B\u044F \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430: ${empty.map((field) => `\xAB${FIELD_LABEL[field]}\xBB`).join(", ")}`;
  }
  const identityChanged = next.provider !== current.provider || next.model !== current.model;
  if (identityChanged && !familyTouched && next.family === current.family) {
    return "\u0441\u043C\u0435\u043D\u0430 \u043F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440\u0430 \u0438\u043B\u0438 \u043C\u043E\u0434\u0435\u043B\u0438 \u0442\u0440\u0435\u0431\u0443\u0435\u0442 \u0443\u043A\u0430\u0437\u0430\u0442\u044C \u0441\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E: \u043E\u043D\u043E \u043D\u0435 \u0432\u044B\u0432\u043E\u0434\u0438\u0442\u0441\u044F \u0438\u0437 \u0438\u0434\u0435\u043D\u0442\u0438\u0444\u0438\u043A\u0430\u0442\u043E\u0440\u0430 \u043C\u043E\u0434\u0435\u043B\u0438";
  }
  return void 0;
}
function routeEditsProblem(current, next, familyTouched, origin) {
  const problems = [];
  for (const route of next) {
    const before = current.find((candidate) => candidate.name === (origin.get(route.name) ?? route.name));
    if (before === void 0) continue;
    const touched = familyTouched.has(route.name) || before.family !== route.family;
    const problem = routeEditProblem(before, route, touched);
    if (problem !== void 0) problems.push(`\u043C\u0430\u0440\u0448\u0440\u0443\u0442 \xAB${route.name}\xBB: ${problem}`);
  }
  return problems;
}
function nextRouteName(taken) {
  for (let index = 1; ; index++) {
    const name = `route-${index}`;
    if (!taken.includes(name)) return name;
  }
}
function rewriteReferences(document2, from, to) {
  for (const layout of document2.layouts) {
    layout.pool = layout.pool.map((name) => name === from && to !== void 0 ? to : name).filter((name) => name !== from);
    for (const role of Object.keys(layout.roles)) {
      if (layout.roles[role] === from) layout.roles[role] = to ?? null;
    }
  }
  for (const route of document2.routes) {
    if (route.peak_target !== from) continue;
    if (to === void 0) {
      route.peak = "normal";
      delete route.peak_target;
    } else {
      route.peak_target = to;
    }
  }
}
function renameRoute(document2, from, to) {
  const route = document2.routes.find((candidate) => candidate.name === from);
  if (route === void 0 || from === to) return false;
  if (document2.routes.some((candidate) => candidate.name === to)) return false;
  route.name = to;
  rewriteReferences(document2, from, to);
  return true;
}
function addRoute(document2) {
  const name = nextRouteName(document2.routes.map((route) => route.name));
  document2.routes.push({ name, provider: "", model: "", effort: "", family: "", peak: "normal" });
  return name;
}
function removeRoute(document2, name) {
  const index = document2.routes.findIndex((route) => route.name === name);
  if (index < 0) return false;
  rewriteReferences(document2, name, void 0);
  document2.routes.splice(index, 1);
  return true;
}

// client-src/styles.ts
var PANEL_CSS = `
.ont-panel {
  height: 100%;
  overflow: auto;
  background: var(--dsw-alias-bg-base);
  color: var(--dsw-alias-label-primary);
  font: 13px/1.45 "Inter", "Segoe UI", system-ui, sans-serif;
}
.ont-panel * { box-sizing: border-box; }
.ont-shell { width: 100%; max-width: none; margin: 0; padding: 20px 24px 28px;
  display: flex; flex-direction: column; min-height: 100%; }
.ont-head { display: flex; align-items: baseline; gap: 14px; margin-bottom: 14px; }
.ont-head h1 { font-size: 16px; font-weight: 600; margin: 0; letter-spacing: .2px; }
.ont-crumb { color: var(--dsw-alias-label-tertiary); font-size: 12px; }
.ont-clock { margin-left: auto; color: var(--dsw-alias-label-secondary); font-size: 12px; }
.ont-dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%;
  background: var(--dsw-alias-state-success-primary); margin-right: 6px; vertical-align: 1px; }
.ont-dot.peak { background: var(--dsw-alias-state-warn-primary); }
.ont-grid { display: grid; grid-template-columns: minmax(258px, 320px) minmax(0, 1fr); gap: 14px; }
.ont-card { background: var(--dsw-alias-bg-layer-1); border: 1px solid var(--dsw-alias-border-l1);
  border-radius: 10px; overflow: visible; }
.ont-card h2 { font-size: 11px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase;
  color: var(--dsw-alias-label-secondary); margin: 0; padding: 11px 13px 9px;
  border-bottom: 1px solid var(--dsw-alias-border-l1); display: flex; align-items: center; gap: 8px; }
.ont-card h2 .cnt { margin-left: auto; text-transform: none; letter-spacing: 0;
  color: var(--dsw-alias-label-tertiary); font-weight: 400; font-size: 11px; }
.ont-layout-note { padding: 0 13px 10px; color: var(--dsw-alias-label-secondary); font-size: 11.5px;
  line-height: 1.4; }
.ont-rolecount { color: var(--dsw-alias-label-tertiary); font-size: 10.5px; white-space: nowrap; }
.ont-roleform { display: flex; align-items: center; gap: 8px; padding: 9px 13px;
  border-top: 1px solid var(--dsw-alias-border-l1); }
.ont-roleform .ont-input { min-width: 120px; max-width: 180px; }
.ont-roleform-error { padding: 9px 13px 0; }
.ont-roleform-error .ont-banner { margin: 0; }
.ont-presets { padding: 6px; display: flex; flex-direction: column; gap: 2px; }
.ont-preset { padding: 8px 9px; border-radius: 7px; }
.ont-preset:hover { background: var(--dsw-alias-interactive-bg-hover); }
.ont-preset.active { background: color-mix(in srgb, var(--dsw-alias-brand-primary) 14%, transparent);
  box-shadow: inset 2px 0 0 var(--dsw-alias-brand-primary); }
.ont-preset-row { display: flex; align-items: center; gap: 8px; }
.ont-preset-mark { flex: none; display: flex; align-items: center; justify-content: center;
  width: 18px; height: 18px; padding: 0; background: transparent; border: 0; cursor: pointer; }
.ont-preset-mark:disabled { cursor: default; }
.ont-preset-mark:focus-visible { outline: 2px solid var(--dsw-alias-brand-primary);
  outline-offset: 1px; border-radius: 50%; }
.ont-preset .mark { width: 14px; height: 14px; border-radius: 50%;
  border: 1px solid var(--dsw-alias-label-tertiary); flex: none; }
.ont-preset:hover .ont-preset-mark:not(:disabled) .mark { border-color: var(--dsw-alias-brand-primary); }
.ont-preset.active .mark { border-color: var(--dsw-alias-brand-primary);
  background: var(--dsw-alias-brand-primary); box-shadow: inset 0 0 0 3px var(--dsw-alias-bg-layer-1); }
.ont-preset .tag { margin-left: auto; font-size: 10.5px; color: var(--dsw-alias-brand-primary);
  white-space: nowrap; }
.ont-purpose { display: block; width: 100%; margin-top: 4px; font: inherit; font-size: 11.5px;
  line-height: 1.45; text-align: left; color: var(--dsw-alias-label-secondary);
  background: transparent; border: 1px solid transparent; border-radius: 6px; padding: 3px 5px; }
button.ont-purpose { cursor: text; }
.ont-purpose.empty { color: var(--dsw-alias-label-tertiary); }
textarea.ont-purpose { resize: vertical; min-height: 46px; color: var(--dsw-alias-label-primary);
  background: var(--dsw-alias-bg-layer-2); border-color: var(--dsw-alias-brand-primary); }
.ont-purpose:hover:not(:disabled) { border-color: var(--dsw-alias-border-l1); }
.ont-purpose:focus-visible { outline: 2px solid var(--dsw-alias-brand-primary); outline-offset: 0; }
.ont-help { position: relative; display: inline-flex; flex: none; }
.ont-help-btn { font: inherit; font-size: 11px; line-height: 1; width: 16px; height: 16px;
  border-radius: 50%; border: 1px solid var(--dsw-alias-border-l2); background: transparent;
  color: var(--dsw-alias-label-tertiary); cursor: pointer; padding: 0; }
.ont-help-btn:hover { color: var(--dsw-alias-label-primary);
  border-color: var(--dsw-alias-brand-primary); }
.ont-help-pop { position: absolute; top: 22px; left: 0; z-index: 30; width: 330px; padding: 9px 11px;
  background: var(--dsw-alias-bg-layer-2); border: 1px solid var(--dsw-alias-border-l2);
  border-radius: 8px; box-shadow: 0 8px 24px rgb(0 0 0 / .35);
  color: var(--dsw-alias-label-secondary); font-size: 11.5px; line-height: 1.5;
  text-transform: none; letter-spacing: normal; font-weight: 400; }
.ont-right { display: flex; flex-direction: column; gap: 14px; min-width: 0; }
.ont-table { width: 100%; border-collapse: collapse; }
.ont-table th { font-size: 10.5px; letter-spacing: .07em; text-transform: uppercase;
  color: var(--dsw-alias-label-tertiary); font-weight: 600; text-align: left;
  padding: 8px 13px; border-bottom: 1px solid var(--dsw-alias-border-l1); white-space: nowrap; }
.ont-table td { padding: 6px 10px; border-bottom: 1px solid var(--dsw-alias-border-l1); vertical-align: middle; }
.ont-table tr:last-child td { border-bottom: none; }
.ont-role { font-family: ui-monospace, "JetBrains Mono", monospace; font-size: 12px; white-space: nowrap; }
.ont-lvl { color: var(--dsw-alias-label-secondary); font-size: 11.5px; white-space: nowrap; }
.ont-now { color: var(--dsw-alias-label-secondary); font-size: 11.5px; white-space: nowrap;
  font-family: ui-monospace, monospace; }
.ont-now .arrow { color: var(--dsw-alias-label-tertiary); }
.ont-input { font: inherit; color: var(--dsw-alias-label-primary);
  background: var(--dsw-alias-bg-layer-2); border: 1px solid var(--dsw-alias-border-l2);
  border-radius: 6px; padding: 4px 7px; min-width: 110px; max-width: 100%; }
.ont-input:focus-visible { outline: 2px solid var(--dsw-alias-brand-primary);
  outline-offset: 1px; }
.ont-input.sm { min-width: 80px; }
.ont-input.wide { min-width: 140px; }
.ont-dd { position: relative; display: inline-block; min-width: 110px; max-width: 100%; }
.ont-dd.sm { min-width: 80px; }
.ont-dd-btn { display: flex; align-items: center; justify-content: space-between; gap: 8px;
  width: 100%; font: inherit; font-size: 13px; line-height: 1.35; text-align: left;
  color: var(--dsw-alias-label-primary); background: var(--dsw-alias-bg-layer-2);
  border: 1px solid var(--dsw-alias-border-l2); border-radius: 6px; padding: 4px 7px;
  cursor: pointer; }
.ont-dd-btn:hover:not(:disabled) { border-color: var(--dsw-alias-brand-primary); }
.ont-dd-btn:focus-visible { outline: 2px solid var(--dsw-alias-brand-primary); outline-offset: 1px; }
.ont-dd-btn:disabled { opacity: .6; cursor: default; }
.ont-dd-value { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ont-dd-caret { flex: none; color: var(--dsw-alias-label-tertiary); font-size: 9px; line-height: 1; }
.ont-dd-menu { position: absolute; z-index: 40; top: calc(100% + 4px); left: 0;
  display: flex; flex-direction: column; gap: 1px; min-width: 100%; width: max-content;
  max-width: 320px; max-height: 260px; overflow: auto; padding: 4px;
  background: var(--dsw-alias-bg-layer-2); border: 1px solid var(--dsw-alias-border-l2);
  border-radius: 8px; box-shadow: 0 10px 30px rgb(0 0 0 / .45); }
.ont-dd-opt { flex: none; font: inherit; font-size: 12.5px; line-height: 1.4; text-align: left;
  color: var(--dsw-alias-label-primary); background: transparent; border: 0;
  border-radius: 5px; padding: 5px 8px; cursor: pointer; white-space: nowrap;
  overflow: hidden; text-overflow: ellipsis; }
.ont-dd-opt:hover, .ont-dd-opt:focus-visible { background: var(--dsw-alias-interactive-bg-hover);
  outline: none; }
.ont-dd-opt.on { background: color-mix(in srgb, var(--dsw-alias-brand-primary) 18%, transparent); }
.ont-dd.add { min-width: 0; }
.ont-dd.add .ont-dd-btn { font-size: 11.5px; color: var(--dsw-alias-label-secondary);
  background: transparent; border: 1px dashed var(--dsw-alias-border-l2); border-radius: 999px;
  padding: 3px 10px; }
.ont-dd.add .ont-dd-btn:hover:not(:disabled) { color: var(--dsw-alias-label-primary);
  border-color: var(--dsw-alias-brand-primary); }
.ont-namebox { display: block; min-width: 0; }
.ont-namebox.ont-rename { min-width: 110px; }
.ont-namebox.ont-lrename { flex: 1; min-width: 70px; }
.ont-namefield { width: 100%; font: inherit; color: var(--dsw-alias-label-primary);
  background: transparent; border: 1px solid transparent;
  border-bottom: 1px dashed var(--dsw-alias-border-l2); border-radius: 5px; padding: 1px 4px; }
.ont-namebox.ont-rename .ont-namefield { min-width: 90px;
  font-family: ui-monospace, "JetBrains Mono", monospace; font-size: 11.5px; font-weight: 500; }
.ont-namebox.ont-lrename .ont-namefield { font-size: 13px; font-weight: 500; }
.ont-namefield:hover:not(:disabled) { border-color: var(--dsw-alias-border-l1);
  border-bottom-style: solid; }
.ont-namefield:focus-visible { outline: none; border-color: var(--dsw-alias-brand-primary);
  background: var(--dsw-alias-bg-layer-2); }
.ont-namefield:disabled { opacity: .7; cursor: default; }
.ont-namefield[aria-invalid="true"] { border-color: var(--dsw-alias-state-error-primary); }
.ont-rused { display: block; color: var(--dsw-alias-label-tertiary); font-size: 10.5px;
  margin: 2px 0 0 5px; }
.ont-name-error { display: block; color: var(--dsw-alias-state-error-primary); font-size: 10.5px;
  margin: 2px 0 0 5px; }
.ont-addroute { margin-left: 10px; font: inherit; font-size: 11px; font-weight: 500;
  letter-spacing: 0; text-transform: none; color: var(--dsw-alias-label-secondary);
  background: transparent; border: 1px dashed var(--dsw-alias-border-l2); border-radius: 6px;
  padding: 3px 8px; cursor: pointer; }
.ont-addroute:hover:not(:disabled) { color: var(--dsw-alias-label-primary);
  border-color: var(--dsw-alias-brand-primary); }
.ont-addroute:disabled { opacity: .5; cursor: default; }
.ont-delcell { width: 30px; text-align: center; }
.ont-del { font: inherit; font-size: 14px; line-height: 1; color: var(--dsw-alias-label-tertiary);
  background: transparent; border: 0; border-radius: 5px; padding: 2px 6px; cursor: pointer; }
.ont-del:hover:not(:disabled) { color: var(--dsw-alias-state-error-primary);
  background: var(--dsw-alias-interactive-bg-hover); }
.ont-del:disabled { opacity: .4; cursor: default; }
.ont-peak-wait { color: var(--dsw-alias-state-warn-primary); }
.ont-foot { display: flex; align-items: center; gap: 12px; margin-top: 14px; padding: 10px 13px;
  background: var(--dsw-alias-bg-layer-1); border: 1px solid var(--dsw-alias-border-l1);
  border-radius: 10px; color: var(--dsw-alias-label-secondary); font-size: 12px; }
.ont-foot .w { color: var(--dsw-alias-label-primary); font-family: ui-monospace, monospace;
  font-size: 11.5px; }
.ont-foot .tail { margin-left: auto; color: var(--dsw-alias-label-tertiary); }
.ont-banner { margin-bottom: 12px; padding: 9px 12px; border-radius: 8px; font-size: 12px;
  border: 1px solid var(--dsw-alias-border-l1); background: var(--dsw-alias-bg-layer-1); }
.ont-banner.error { border-color: var(--dsw-alias-state-error-primary); color: var(--dsw-alias-state-error-primary); }
.ont-banner-title { font-weight: 600; }
.ont-problems { margin: 7px 0 0; padding-left: 18px; display: flex; flex-direction: column; gap: 3px;
  color: var(--dsw-alias-label-primary); }
.ont-detail { margin-top: 7px; }
.ont-detail summary { cursor: pointer; color: var(--dsw-alias-label-tertiary); font-size: 11px; }
.ont-detail pre { margin: 6px 0 0; white-space: pre-wrap; font-family: ui-monospace, monospace;
  font-size: 11px; line-height: 1.5; color: var(--dsw-alias-label-secondary); }
.ont-actions { position: sticky; bottom: 0; z-index: 20; display: flex; justify-content: flex-end;
  margin-top: auto; padding: 18px 0 6px;
  background: linear-gradient(to top, var(--dsw-alias-bg-base) 70%, transparent); }
.ont-savebox { display: flex; flex-direction: column; align-items: stretch; gap: 8px;
  width: min(760px, 100%); }
.ont-savebox .ont-banner { margin: 0; max-height: 240px; overflow: auto; }
.ont-savebar { display: flex; align-items: center; justify-content: flex-end; gap: 12px; }
.ont-dirty { color: var(--dsw-alias-label-tertiary); font-size: 12px; margin-right: auto; }
.ont-dirty.on { color: var(--dsw-alias-state-warn-label); }
.ont-second { font: inherit; font-size: 12px; color: var(--dsw-alias-label-secondary);
  background: transparent; border: 1px solid var(--dsw-alias-border-l2); border-radius: 7px;
  padding: 6px 12px; cursor: pointer; }
.ont-second:hover { color: var(--dsw-alias-label-primary); border-color: var(--dsw-alias-brand-primary); }
.ont-second:focus-visible { outline: 2px solid var(--dsw-alias-brand-primary); outline-offset: 2px; }
.ont-cta { font: inherit; font-size: 12.5px; font-weight: 500; line-height: 1.2;
  color: var(--dsw-alias-label-primary-foreground); background: var(--dsw-alias-button-primary-fill);
  border: 1px solid var(--dsw-alias-button-primary-fill); border-radius: 7px;
  padding: 7px 18px; cursor: pointer; }
.ont-cta:hover:not(:disabled) { background: var(--dsw-alias-button-primary-hover);
  border-color: var(--dsw-alias-button-primary-hover); }
.ont-cta:focus-visible { outline: 2px solid var(--dsw-alias-brand-primary); outline-offset: 2px; }
.ont-cta:disabled { color: var(--dsw-alias-label-secondary); background: var(--dsw-alias-bg-layer-2);
  border-color: var(--dsw-alias-border-l2); opacity: 1; cursor: default; }
.ont-empty { padding: 16px; color: var(--dsw-alias-label-secondary); font-size: 12px; }
@media (max-width: 900px) {
  .ont-grid { grid-template-columns: 1fr; }
  .ont-shell { padding: 16px; }
}
`;

// client-src/LayoutsPage.tsx
var import_jsx_runtime = require("react/jsx-runtime");
function Hint({ label, children }) {
  const [open, setOpen] = (0, import_react.useState)(false);
  const ref = (0, import_react.useRef)(null);
  (0, import_react.useEffect)(() => {
    if (!open) return void 0;
    const outside = (event) => {
      if (event.target instanceof Node && ref.current?.contains(event.target) === true) return;
      setOpen(false);
    };
    const escape = (event) => {
      if (event.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", outside);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("mousedown", outside);
      document.removeEventListener("keydown", escape);
    };
  }, [open]);
  return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { className: "ont-help", ref, children: [
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
      "button",
      {
        type: "button",
        className: "ont-help-btn",
        "aria-label": label,
        "aria-expanded": open,
        onClick: () => setOpen((value) => !value),
        children: "?"
      }
    ),
    open && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-help-pop", role: "tooltip", children })
  ] });
}
function Dropdown({ label, value, choices, placeholder, disabled, title, className = "", onChange }) {
  const [open, setOpen] = (0, import_react.useState)(false);
  const root = (0, import_react.useRef)(null);
  const trigger = (0, import_react.useRef)(null);
  const menu = (0, import_react.useRef)(null);
  const selected = choices.find((choice) => choice.value === value);
  (0, import_react.useEffect)(() => {
    if (!open) return void 0;
    const current = menu.current?.querySelector('[aria-selected="true"]') ?? menu.current?.querySelector("button");
    current?.focus({ preventScroll: true });
    let frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => {
        const list = menu.current;
        if (list === null || current === null || current === void 0) return;
        const option = current.getBoundingClientRect();
        const box = list.getBoundingClientRect();
        if (option.top < box.top) list.scrollTop -= box.top - option.top;
        else if (option.bottom > box.bottom) list.scrollTop += option.bottom - box.bottom;
      });
    });
    const outside = (event) => {
      if (event.target instanceof Node && root.current?.contains(event.target) === true) return;
      setOpen(false);
    };
    const escape = (event) => {
      if (event.key !== "Escape") return;
      setOpen(false);
      trigger.current?.focus();
    };
    document.addEventListener("mousedown", outside);
    document.addEventListener("keydown", escape);
    return () => {
      cancelAnimationFrame(frame);
      document.removeEventListener("mousedown", outside);
      document.removeEventListener("keydown", escape);
    };
  }, [open]);
  return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
    "span",
    {
      className: `ont-dd ${className}`.trim(),
      ref: root,
      onBlur: (event) => {
        if (event.relatedTarget instanceof Node && root.current?.contains(event.relatedTarget) === true) return;
        setOpen(false);
      },
      children: [
        /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
          "button",
          {
            ref: trigger,
            type: "button",
            className: "ont-dd-btn",
            disabled,
            title,
            "aria-haspopup": "listbox",
            "aria-expanded": open,
            "aria-label": label,
            onClick: () => setOpen((value2) => !value2),
            children: [
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-dd-value", children: selected?.label ?? placeholder ?? "" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-dd-caret", "aria-hidden": "true", children: "\u25BE" })
            ]
          }
        ),
        open && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-dd-menu", role: "listbox", "aria-label": label, ref: menu, children: choices.map((choice) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
          "button",
          {
            type: "button",
            role: "option",
            "aria-selected": choice.value === value,
            className: `ont-dd-opt${choice.value === value ? " on" : ""}`,
            onClick: () => {
              setOpen(false);
              onChange(choice.value);
              trigger.current?.focus();
            },
            children: choice.label
          },
          choice.value
        )) })
      ]
    }
  );
}
function NameField({ label, name, className, editable, focus, hint, title, duplicate, onRename }) {
  const [value, setValue] = (0, import_react.useState)(name);
  const [problem, setProblem] = (0, import_react.useState)(void 0);
  const cancelled = (0, import_react.useRef)(false);
  const input = (0, import_react.useRef)(null);
  (0, import_react.useEffect)(() => {
    setValue(name);
    setProblem(void 0);
    cancelled.current = false;
  }, [name]);
  (0, import_react.useEffect)(() => {
    const node = input.current;
    if (focus === void 0 || node === null) return;
    node.focus();
    if (focus === "select") node.select();
  }, [focus]);
  function commit() {
    const next = value.trim();
    if (cancelled.current) {
      cancelled.current = false;
      setValue(name);
      setProblem(void 0);
      return;
    }
    if (next === "" || next === name) {
      setValue(name);
      setProblem(void 0);
      return;
    }
    if (!onRename(name, next)) {
      setValue(name);
      setProblem(`\u0438\u043C\u044F \u0443\u0436\u0435 \u0437\u0430\u043D\u044F\u0442\u043E ${duplicate}`);
      return;
    }
    setValue(next);
    setProblem(void 0);
  }
  return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { className: `ont-namebox ${className}`, children: [
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
      "input",
      {
        ref: input,
        className: "ont-namefield",
        value,
        disabled: !editable,
        "aria-label": `${label} ${name}`,
        "aria-invalid": problem !== void 0,
        title,
        onChange: (event) => {
          setValue(event.target.value);
          setProblem(void 0);
        },
        onBlur: commit,
        onKeyDown: (event) => {
          if (event.key === "Enter") {
            commit();
          } else if (event.key === "Escape") {
            cancelled.current = true;
            setValue(name);
            event.currentTarget.blur();
          }
        }
      }
    ),
    problem !== void 0 ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-name-error", role: "alert", children: problem }) : hint === void 0 ? null : /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-rused", children: hint })
  ] });
}
function clone(value) {
  return JSON.parse(JSON.stringify(value));
}
function editorOf(snapshot) {
  const document2 = clone(snapshot.document);
  return {
    draft: document2,
    base: clone(document2),
    hash: snapshot.hash,
    configured: snapshot.configured,
    familyTouched: /* @__PURE__ */ new Set(),
    origin: new Map(document2.routes.map((route) => [route.name, route.name]))
  };
}
function sameDocument(left, right) {
  return JSON.stringify(left) === JSON.stringify(right);
}
function writeable(draft) {
  const next = clone(draft);
  for (const route of next.routes) {
    route.provider = route.provider.trim();
    route.model = route.model.trim();
    route.effort = route.effort.trim();
    route.family = route.family.trim();
  }
  for (const layout of next.layouts) {
    if (layout.purpose === void 0) continue;
    const purpose = layout.purpose.trim();
    if (purpose === "") delete layout.purpose;
    else layout.purpose = purpose;
  }
  return next;
}
function noticeOf(error, action) {
  const code = error instanceof PanelError ? error.code : void 0;
  const problems = error instanceof PanelError ? panelProblems(error.details) : [];
  const detail = error instanceof Error ? error.message : String(error);
  return { title: panelErrorTitle(code, action), problems, detail };
}
function clockOf(iso) {
  return iso.slice(11, 16);
}
function dateOf(iso) {
  return `${iso.slice(8, 10)}.${iso.slice(5, 7)}`;
}
function currentClock(now, zone) {
  return new Intl.DateTimeFormat("ru-RU", {
    timeZone: zone,
    hour: "2-digit",
    minute: "2-digit"
  }).format(new Date(now));
}
function statusText(snapshot) {
  if (snapshot.activePeak !== null) {
    return `\u043F\u0438\u043A \xAB${snapshot.activePeak.name}\xBB \u0434\u043E ${clockOf(snapshot.activePeak.closesAt)}`;
  }
  if (snapshot.nextPeak !== null) {
    return `\u043D\u0435 \u043F\u0438\u043A \xB7 \u0441\u043B\u0435\u0434\u0443\u044E\u0449\u0438\u0439 ${dateOf(snapshot.nextPeak.opensAt)} \u0432 ${clockOf(snapshot.nextPeak.opensAt)}`;
  }
  return "\u043D\u0435 \u043F\u0438\u043A \xB7 \u043E\u043A\u043E\u043D \u043D\u0435\u0442";
}
function roleRoute(routeName, routes, peak) {
  if (routeName === null) return "\u2014";
  const route = routes.find((candidate) => candidate.name === routeName);
  if (route === void 0) return `${routeName} (\u043D\u0435\u0442 \u0442\u0430\u043A\u043E\u0433\u043E \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430)`;
  const inScope = peak !== null && (route.peak_windows === void 0 || route.peak_windows.includes(peak.name));
  if (peak !== null && inScope && route.peak === "route" && route.peak_target !== void 0) {
    return `${routeName} \u2192 \u0432 \u043F\u0438\u043A ${route.peak_target}`;
  }
  return routeName;
}
function routeLevel(routeName, routes) {
  if (routeName === null) return "";
  return routes.find((candidate) => candidate.name === routeName)?.effort ?? "";
}
function roleCountLabel(count) {
  const lastTwo = count % 100;
  if (lastTwo >= 11 && lastTwo <= 14) return `${count} \u0440\u043E\u043B\u0435\u0439`;
  const last = count % 10;
  if (last === 1) return `${count} \u0440\u043E\u043B\u044C`;
  if (last >= 2 && last <= 4) return `${count} \u0440\u043E\u043B\u0438`;
  return `${count} \u0440\u043E\u043B\u0435\u0439`;
}
function usedBy(routeName, layouts, routes) {
  const places = layouts.filter((layout) => layout.pool.includes(routeName) || Object.values(layout.roles).some((route) => route === routeName)).map((layout) => layout.name);
  const twins = routes.filter((route) => route.peak_target === routeName).map((route) => `\u043F\u0438\u043A \u2192 ${route.name}`);
  const all = [...places, ...twins];
  return all.length === 0 ? "\u043D\u0438\u0433\u0434\u0435 \u043D\u0435 \u0438\u0441\u043F\u043E\u043B\u044C\u0437\u0443\u0435\u0442\u0441\u044F" : all.join(" \xB7 ");
}
function twinNames(route, routes) {
  const names = routes.filter((candidate) => candidate.name !== route.name && candidate.family === route.family && candidate.peak !== "wait").map((candidate) => candidate.name);
  const current = route.peak_target;
  if (current !== void 0 && current !== route.name && !names.includes(current) && routes.some((candidate) => candidate.name === current)) {
    names.unshift(current);
  }
  return names;
}
function NoticeView({ notice }) {
  return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-banner error", role: "alert", children: [
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-banner-title", children: notice.title }),
    notice.problems.length > 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("ul", { className: "ont-problems", children: notice.problems.map((problem, index) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)("li", { children: problem }, `${index}:${problem}`)) }),
    notice.detail !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("details", { className: "ont-detail", children: [
      /* @__PURE__ */ (0, import_jsx_runtime.jsx)("summary", { children: "\u0442\u0435\u0445\u043D\u0438\u0447\u0435\u0441\u043A\u0438\u0435 \u043F\u043E\u0434\u0440\u043E\u0431\u043D\u043E\u0441\u0442\u0438" }),
      /* @__PURE__ */ (0, import_jsx_runtime.jsx)("pre", { children: notice.detail })
    ] })
  ] });
}
function LayoutsPage({ api }) {
  const [snapshot, setSnapshot] = (0, import_react.useState)(void 0);
  const [editor, setEditor] = (0, import_react.useState)(void 0);
  const [readError, setReadError] = (0, import_react.useState)(void 0);
  const [saveError, setSaveError] = (0, import_react.useState)(void 0);
  const [busy, setBusy] = (0, import_react.useState)(false);
  const [savedAt, setSavedAt] = (0, import_react.useState)(void 0);
  const [purposeEdit, setPurposeEdit] = (0, import_react.useState)(void 0);
  const [focusRoute, setFocusRoute] = (0, import_react.useState)(void 0);
  const [focusLayout, setFocusLayout] = (0, import_react.useState)(void 0);
  const [layoutNote, setLayoutNote] = (0, import_react.useState)(void 0);
  const [roleForm, setRoleForm] = (0, import_react.useState)(false);
  const [roleDraftName, setRoleDraftName] = (0, import_react.useState)("");
  const [roleDraftRoute, setRoleDraftRoute] = (0, import_react.useState)(void 0);
  const [roleError, setRoleError] = (0, import_react.useState)(void 0);
  const [roleNote, setRoleNote] = (0, import_react.useState)(void 0);
  const busyRef = (0, import_react.useRef)(false);
  const mounted = (0, import_react.useRef)(true);
  const lastWrite = (0, import_react.useRef)(0);
  const addRouteButton = (0, import_react.useRef)(null);
  const addRoleButton = (0, import_react.useRef)(null);
  (0, import_react.useEffect)(() => {
    mounted.current = true;
    const controller = new AbortController();
    let timer;
    const load = async () => {
      if (busyRef.current) return;
      const startedAt = Date.now();
      try {
        const next = await api.read(controller.signal);
        if (!mounted.current || startedAt < lastWrite.current) return;
        setSnapshot(next);
        setReadError(void 0);
        setEditor((current) => {
          if (current === void 0) return editorOf(next);
          if (next.configured === current.configured && next.hash === current.hash) return current;
          if (!sameDocument(current.draft, current.base)) return current;
          return editorOf(next);
        });
      } catch (cause) {
        if (!mounted.current || controller.signal.aborted) return;
        setReadError(noticeOf(cause, "read"));
      }
    };
    const tickLoop = () => {
      void load().finally(() => {
        if (!mounted.current) return;
        timer = setTimeout(tickLoop, 1500);
      });
    };
    tickLoop();
    return () => {
      mounted.current = false;
      controller.abort();
      if (timer !== void 0) clearTimeout(timer);
    };
  }, [api]);
  async function save() {
    if (editor === void 0 || busyRef.current) return;
    const next = writeable(editor.draft);
    const problems = routeEditsProblem(editor.base.routes, next.routes, editor.familyTouched, editor.origin);
    if (problems.length > 0) {
      setSaveError({ title: "\u041D\u0435 \u0441\u043E\u0445\u0440\u0430\u043D\u0435\u043D\u043E: \u043F\u0440\u043E\u0432\u0435\u0440\u044C\u0442\u0435 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u044B", problems });
      return;
    }
    busyRef.current = true;
    setBusy(true);
    setSaveError(void 0);
    setSavedAt(void 0);
    try {
      const written = await api.write(next, editor.configured ? editor.hash : void 0);
      if (!mounted.current) return;
      lastWrite.current = Date.now();
      setSnapshot(written);
      setEditor(editorOf(written));
      setReadError(void 0);
      setSavedAt(currentClock(written.now, written.displayZone));
      setLayoutNote(void 0);
      setRoleForm(false);
      setRoleDraftName("");
      setRoleDraftRoute(void 0);
      setRoleError(void 0);
      setRoleNote(void 0);
    } catch (cause) {
      if (!mounted.current) return;
      setSaveError(noticeOf(cause, "save"));
    } finally {
      busyRef.current = false;
      if (mounted.current) setBusy(false);
    }
  }
  function change(edit, familyOf) {
    setEditor((current) => {
      if (current === void 0) return current;
      const draft = clone(current.draft);
      edit(draft);
      return {
        ...current,
        draft,
        familyTouched: familyOf === void 0 ? current.familyTouched : new Set(current.familyTouched).add(familyOf)
      };
    });
    setSaveError(void 0);
    setSavedAt(void 0);
  }
  function reloadFile() {
    if (snapshot === void 0) return;
    setEditor(editorOf(snapshot));
    setReadError(void 0);
    setSaveError(void 0);
    setSavedAt(void 0);
    setPurposeEdit(void 0);
    setLayoutNote(void 0);
    setRoleForm(false);
    setRoleDraftName("");
    setRoleDraftRoute(void 0);
    setRoleError(void 0);
    setRoleNote(void 0);
  }
  const doc = editor?.draft;
  const active = doc?.layouts.find((layout) => layout.active);
  const routes = doc?.routes ?? [];
  const notConfigured = snapshot !== void 0 && !snapshot.configured;
  const editable = !busy && doc !== void 0 && (active !== void 0 || editor?.configured === false);
  const dirty = editor !== void 0 && !sameDocument(editor.draft, editor.base);
  const stale = editor !== void 0 && snapshot !== void 0 && (editor.configured !== snapshot.configured || editor.configured && editor.hash !== snapshot.hash);
  const baseActive = editor?.base.layouts.find((layout) => layout.active);
  const baseRoutes = editor?.base.routes ?? [];
  (0, import_react.useEffect)(() => {
    if (!dirty) return void 0;
    const leaving = (event) => {
      event.preventDefault();
      event.returnValue = "";
    };
    window.addEventListener("beforeunload", leaving);
    return () => window.removeEventListener("beforeunload", leaving);
  }, [dirty]);
  (0, import_react.useEffect)(() => {
    if (focusRoute === void 0) return;
    setFocusRoute(void 0);
  }, [focusRoute]);
  (0, import_react.useEffect)(() => {
    if (focusLayout === void 0) return;
    setFocusLayout(void 0);
  }, [focusLayout]);
  function activateLayout(name) {
    if (active?.name === name) return;
    change((document2) => {
      for (const layout of document2.layouts) layout.active = layout.name === name;
    });
    setLayoutNote(void 0);
  }
  function addLayoutRow() {
    if (editor === void 0) return;
    const name = nextLayoutName(editor.draft.layouts.map((layout) => layout.name));
    change((document2) => {
      addLayout(document2);
    });
    setFocusLayout({ name, mode: "select" });
    setLayoutNote(void 0);
  }
  function renameLayoutName(from, to) {
    if (editor === void 0 || editor.draft.layouts.some((layout) => layout.name === to)) return false;
    setEditor((current) => {
      if (current === void 0) return current;
      const draft = clone(current.draft);
      if (!renameLayout(draft, from, to)) return current;
      return { ...current, draft };
    });
    if (purposeEdit === from) setPurposeEdit(to);
    setSaveError(void 0);
    setSavedAt(void 0);
    setLayoutNote(void 0);
    return true;
  }
  function removeLayoutRow(name) {
    if (editor === void 0) return;
    const layouts = editor.draft.layouts;
    const index = layouts.findIndex((layout) => layout.name === name);
    const removed = layouts[index];
    const remaining = layouts.filter((layout) => layout.name !== name);
    if (removed === void 0 || remaining.length === 0) return;
    setEditor((current) => {
      if (current === void 0) return current;
      const draft = clone(current.draft);
      if (!removeLayout(draft, name)) return current;
      return { ...current, draft };
    });
    if (purposeEdit === name) setPurposeEdit(void 0);
    setSaveError(void 0);
    setSavedAt(void 0);
    const nowActive = removed.active ? remaining[0] : void 0;
    setLayoutNote(
      `\u0420\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \xAB${name}\xBB \u0443\u0434\u0430\u043B\u0435\u043D\u0430 \u0438\u0437 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0430${nowActive === void 0 ? "" : ` \xB7 \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439 \u0441\u0442\u0430\u043B\u0430 \xAB${nowActive.name}\xBB`}.`
    );
    const neighbour = remaining[Math.min(index, remaining.length - 1)];
    if (neighbour !== void 0) setFocusLayout({ name: neighbour.name, mode: "caret" });
  }
  function setRoleRoute(role, value) {
    change((document2) => {
      const layout = document2.layouts.find((candidate) => candidate.active);
      if (layout !== void 0) layout.roles[role] = value === "__none__" ? null : value;
    });
  }
  function resetRoleForm() {
    setRoleForm(false);
    setRoleDraftName("");
    setRoleDraftRoute(void 0);
    setRoleError(void 0);
  }
  function submitRole() {
    if (!editable || editor === void 0) return;
    if (editor.draft.layouts.length === 0) {
      setRoleError({
        title: "\u0420\u043E\u043B\u044C \u043D\u0435 \u0434\u043E\u0431\u0430\u0432\u043B\u0435\u043D\u0430",
        problems: ["\u0441\u043D\u0430\u0447\u0430\u043B\u0430 \u0434\u043E\u0431\u0430\u0432\u044C\u0442\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443 \u043A\u043D\u043E\u043F\u043A\u043E\u0439 \xAB+ \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430\xBB"]
      });
      return;
    }
    const name = roleDraftName.trim();
    const draft = clone(editor.draft);
    try {
      addRole(draft, name, roleDraftRoute ?? "");
    } catch (cause) {
      setRoleError({
        title: "\u0420\u043E\u043B\u044C \u043D\u0435 \u0434\u043E\u0431\u0430\u0432\u043B\u0435\u043D\u0430",
        problems: [cause instanceof Error ? cause.message : String(cause)]
      });
      return;
    }
    setEditor((current) => current === void 0 ? current : { ...current, draft });
    setRoleError(void 0);
    setRoleNote(`\u0420\u043E\u043B\u044C \xAB${name}\xBB \u0434\u043E\u0431\u0430\u0432\u043B\u0435\u043D\u0430 \u0432\u043E \u0432\u0441\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0430: \u0432 \u0444\u0430\u0439\u043B \u0443\u0439\u0434\u0451\u0442 \u043F\u043E \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB.`);
    setRoleForm(false);
    setRoleDraftName("");
    setRoleDraftRoute(void 0);
    setSaveError(void 0);
    setSavedAt(void 0);
    addRoleButton.current?.focus({ preventScroll: true });
  }
  function removeRoleRow(role) {
    if (editor === void 0) return;
    const draft = clone(editor.draft);
    if (!removeRole(draft, role)) return;
    setEditor((current) => current === void 0 ? current : { ...current, draft });
    setRoleError(void 0);
    setRoleNote(`\u0420\u043E\u043B\u044C \xAB${role}\xBB \u0443\u0431\u0440\u0430\u043D\u0430 \u0438\u0437 \u0432\u0441\u0435\u0445 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043E\u043A \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0430: \u0432 \u0444\u0430\u0439\u043B \u0443\u0439\u0434\u0451\u0442 \u043F\u043E \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB.`);
    setSaveError(void 0);
    setSavedAt(void 0);
    addRoleButton.current?.focus({ preventScroll: true });
  }
  function setPurpose(layoutName, value) {
    change((document2) => {
      const layout = document2.layouts.find((candidate) => candidate.name === layoutName);
      if (layout !== void 0) layout.purpose = value;
    });
  }
  function revertPurpose(layoutName) {
    if (editor === void 0) return;
    const saved = editor.base.layouts.find((layout) => layout.name === layoutName);
    change((document2) => {
      const layout = document2.layouts.find((candidate) => candidate.name === layoutName);
      if (layout === void 0) return;
      if (saved?.purpose === void 0) delete layout.purpose;
      else layout.purpose = saved.purpose;
    });
  }
  function setRouteField(routeName, field, value) {
    change((document2) => {
      const route = document2.routes.find((candidate) => candidate.name === routeName);
      if (route !== void 0) route[field] = value;
    }, field === "family" ? routeName : void 0);
  }
  function setPeak(routeName, value) {
    change((document2) => {
      const route = document2.routes.find((candidate) => candidate.name === routeName);
      if (route === void 0) return;
      route.peak = value;
      if (value === "normal") delete route.peak_windows;
      if (value !== "route") {
        delete route.peak_target;
        return;
      }
      const sameFamily = document2.routes.find((candidate) => candidate.name !== routeName && candidate.family === route.family && candidate.peak !== "wait");
      if (sameFamily !== void 0) route.peak_target = sameFamily.name;
      else delete route.peak_target;
    });
  }
  function setPeakTarget(routeName, target) {
    change((document2) => {
      const route = document2.routes.find((candidate) => candidate.name === routeName);
      if (route === void 0) return;
      if (target === "") delete route.peak_target;
      else route.peak_target = target;
    });
  }
  function addPool(routeName) {
    if (routeName === "") return;
    change((document2) => {
      const layout = document2.layouts.find((candidate) => candidate.active);
      if (layout !== void 0 && !layout.pool.includes(routeName)) layout.pool.push(routeName);
    });
  }
  function removePool(index) {
    change((document2) => {
      const layout = document2.layouts.find((candidate) => candidate.active);
      if (layout !== void 0) layout.pool.splice(index, 1);
    });
  }
  function addRouteRow() {
    if (editor === void 0) return;
    const name = nextRouteName(editor.draft.routes.map((route) => route.name));
    change((document2) => {
      addRoute(document2);
    });
    setFocusRoute(name);
  }
  function removeRouteRow(name) {
    setEditor((current) => {
      if (current === void 0) return current;
      const draft = clone(current.draft);
      if (!removeRoute(draft, name)) return current;
      const origin = new Map(current.origin);
      origin.delete(name);
      const familyTouched = new Set(current.familyTouched);
      familyTouched.delete(name);
      return { ...current, draft, origin, familyTouched };
    });
    setSaveError(void 0);
    setSavedAt(void 0);
    addRouteButton.current?.focus({ preventScroll: true });
  }
  function renameRouteName(from, to) {
    if (editor === void 0 || editor.draft.routes.some((route) => route.name === to)) return false;
    setEditor((current) => {
      if (current === void 0) return current;
      if (current.draft.routes.some((route) => route.name === to)) return current;
      const draft = clone(current.draft);
      if (!renameRoute(draft, from, to)) return current;
      const origin = new Map(current.origin);
      const source = origin.get(from) ?? from;
      origin.delete(from);
      origin.set(to, source);
      const familyTouched = new Set(current.familyTouched);
      if (familyTouched.delete(from)) familyTouched.add(to);
      return { ...current, draft, origin, familyTouched };
    });
    setSaveError(void 0);
    setSavedAt(void 0);
    return true;
  }
  const roleNames = Object.keys(active?.roles ?? {}).sort();
  const poolFamilies = new Set((active?.pool ?? []).map((name) => routes.find((route) => route.name === name)?.family).filter((family) => family !== void 0));
  const poolCandidates = active === void 0 ? [] : routes.filter((route) => !active.pool.includes(route.name) && route.peak !== "wait" && !poolFamilies.has(route.family)).map((route) => route.name);
  return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-panel", children: [
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("style", { children: PANEL_CSS }),
    /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-shell", children: [
      /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-head", children: [
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h1", { children: "\u0420\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u041E\u043D\u0442\u043E\u0448\u0438\u043F" }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-crumb", children: "OntoShip \xB7 \u043C\u0430\u0448\u0438\u043D\u043D\u044B\u0435 \u043D\u0430\u0441\u0442\u0440\u043E\u0439\u043A\u0438" }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-clock", children: snapshot === void 0 || readError !== void 0 ? "\u043D\u0435\u0442 \u0441\u0432\u0435\u0436\u0438\u0445 \u0434\u0430\u043D\u043D\u044B\u0445" : /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(import_jsx_runtime.Fragment, { children: [
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: `ont-dot${snapshot.activePeak === null ? "" : " peak"}` }),
          currentClock(snapshot.now, snapshot.displayZone),
          " \xB7 ",
          statusText(snapshot)
        ] }) })
      ] }),
      readError !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsx)(NoticeView, { notice: readError }),
      notConfigured && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-banner info", role: "status", children: [
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-banner-title", children: "\u0420\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \u043D\u0435 \u043D\u0430\u0441\u0442\u0440\u043E\u0435\u043D\u0430" }),
        "\u0424\u0430\u0439\u043B\u0430 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043E\u043A \u0435\u0449\u0451 \u043D\u0435\u0442. \u0417\u0430\u0432\u0435\u0434\u0438\u0442\u0435 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u044B, \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443, \u043F\u0443\u043B \u0438 \u0440\u043E\u043B\u0438 \u0438 \u043D\u0430\u0436\u043C\u0438\u0442\u0435 \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB \u2014 \u043F\u0435\u0440\u0432\u043E\u0435 \u0441\u043E\u0445\u0440\u0430\u043D\u0435\u043D\u0438\u0435 \u0441\u043E\u0437\u0434\u0430\u0441\u0442 \u0444\u0430\u0439\u043B."
      ] }),
      doc === void 0 ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-empty", children: readError === void 0 ? "\u0437\u0430\u0433\u0440\u0443\u0437\u043A\u0430 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043E\u043A\u2026" : "\u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u043D\u0435 \u043E\u0442\u043A\u0440\u044B\u0442\u044B \u2014 \u0441\u043C. \u043E\u0448\u0438\u0431\u043A\u0443 \u0432\u044B\u0448\u0435" }) : /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(import_jsx_runtime.Fragment, { children: [
        /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-grid", children: [
          /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-card", children: [
            /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("h2", { children: [
              "\u0420\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u041E\u043D\u0442\u043E\u0448\u0438\u043F",
              /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Hint, { label: "\u0447\u0442\u043E \u0434\u0435\u043B\u0430\u0435\u0442 \xAB+ \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430\xBB \u0438 \u043A\u0430\u043A \u043F\u0435\u0440\u0435\u043A\u043B\u044E\u0447\u0438\u0442\u044C \u0430\u043A\u0442\u0438\u0432\u043D\u0443\u044E", children: [
                active === void 0 ? "\u0424\u0430\u0439\u043B\u0430 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043E\u043A \u0435\u0449\u0451 \u043D\u0435\u0442: \u043F\u0435\u0440\u0432\u0430\u044F \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \u0441\u043E\u0437\u0434\u0430\u0451\u0442\u0441\u044F \u043F\u0443\u0441\u0442\u043E\u0439, \u043D\u0435 \u043A\u043E\u043F\u0438\u0435\u0439 \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439; \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u044B, \u043F\u0443\u043B \u0438 \u0440\u043E\u043B\u0438 \u0437\u0430\u0432\u043E\u0434\u0438\u0442 \u043E\u043F\u0435\u0440\u0430\u0442\u043E\u0440. " : "\u041D\u043E\u0432\u0430\u044F \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \u2014 \u043A\u043E\u043F\u0438\u044F \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439: \u043F\u0443\u043B \u0438 \u0442\u0430\u0431\u043B\u0438\u0446\u0430 \u0440\u043E\u043B\u0435\u0439 \u043D\u0430\u0441\u043B\u0435\u0434\u0443\u044E\u0442\u0441\u044F; ",
                "\u0418\u043C\u044F \u043F\u043E \u0443\u043C\u043E\u043B\u0447\u0430\u043D\u0438\u044E layout-1, layout-2, \u2026, \u043D\u043E\u0432\u0430\u044F \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \u0441\u0440\u0430\u0437\u0443 \u0430\u043A\u0442\u0438\u0432\u043D\u0430 \u0432 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0435. \u0421\u0434\u0435\u043B\u0430\u0442\u044C \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439 \u2014 \u043A\u0440\u0443\u0436\u043E\u043A \u0441\u043B\u0435\u0432\u0430 \u043E\u0442 \u0438\u043C\u0435\u043D\u0438; \u043F\u043E\u0441\u043B\u0435 \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB \u0441\u043B\u0435\u0434\u0443\u044E\u0449\u0430\u044F \u0441\u0431\u043E\u0440\u043A\u0430 \u0431\u0435\u0440\u0451\u0442 \u043F\u0443\u043B \u0438 \u0440\u043E\u043B\u0438 \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438. \u0414\u0430\u043B\u044C\u0448\u0435 \u043F\u0440\u0430\u0432\u044C\u0442\u0435 \u0438\u043C\u044F, \u043F\u0443\u043B, \u0440\u043E\u043B\u0438 \u0438 \u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435; \u0444\u0430\u0439\u043B \u043C\u0435\u043D\u044F\u0435\u0442\u0441\u044F \u0442\u043E\u043B\u044C\u043A\u043E \u043F\u043E \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB. \u0415\u0434\u0438\u043D\u0441\u0442\u0432\u0435\u043D\u043D\u0443\u044E \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443 \u0443\u0434\u0430\u043B\u0438\u0442\u044C \u043D\u0435\u043B\u044C\u0437\u044F, \u0443 \u0443\u0434\u0430\u043B\u0451\u043D\u043D\u043E\u0439 \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439 \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0441\u0442\u044C \u043F\u0435\u0440\u0435\u0445\u043E\u0434\u0438\u0442 \u043F\u0435\u0440\u0432\u043E\u0439 \u043E\u0441\u0442\u0430\u0432\u0448\u0435\u0439\u0441\u044F."
              ] }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "cnt", children: doc.layouts.length }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                "button",
                {
                  type: "button",
                  className: "ont-addroute",
                  disabled: !editable,
                  "aria-label": active === void 0 ? "\u0434\u043E\u0431\u0430\u0432\u0438\u0442\u044C \u043F\u0435\u0440\u0432\u0443\u044E \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443" : "\u0434\u043E\u0431\u0430\u0432\u0438\u0442\u044C \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443 \u2014 \u043A\u043E\u043F\u0438\u044E \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439",
                  title: active === void 0 ? "\u043F\u0435\u0440\u0432\u0430\u044F \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \u0441\u043E\u0437\u0434\u0430\u0451\u0442\u0441\u044F \u043F\u0443\u0441\u0442\u043E\u0439: \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u044B, \u043F\u0443\u043B \u0438 \u0440\u043E\u043B\u0438 \u0437\u0430\u0432\u043E\u0434\u0438\u0442 \u043E\u043F\u0435\u0440\u0430\u0442\u043E\u0440" : "\u043A\u043E\u043F\u0438\u044F \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438: \u043F\u0443\u043B \u0438 \u0440\u043E\u043B\u0438 \u043D\u0430\u0441\u043B\u0435\u0434\u0443\u044E\u0442\u0441\u044F, \u043A\u043E\u043F\u0438\u044F \u0441\u0440\u0430\u0437\u0443 \u0441\u0442\u0430\u043D\u043E\u0432\u0438\u0442\u0441\u044F \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439",
                  onClick: addLayoutRow,
                  children: "+ \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430"
                }
              )
            ] }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-presets", children: doc.layouts.map((layout, index) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
              "div",
              {
                className: `ont-preset${layout.active ? " active" : ""}`,
                children: [
                  /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-preset-row", children: [
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                      "button",
                      {
                        type: "button",
                        className: "ont-preset-mark",
                        "aria-pressed": layout.active,
                        "aria-label": layout.active ? `\u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 ${layout.name} \u0443\u0436\u0435 \u0430\u043A\u0442\u0438\u0432\u043D\u0430` : `\u0441\u0434\u0435\u043B\u0430\u0442\u044C \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443 ${layout.name}`,
                        title: layout.active ? "\u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \u0443\u0436\u0435 \u0430\u043A\u0442\u0438\u0432\u043D\u0430" : "\u0441\u0434\u0435\u043B\u0430\u0442\u044C \u0430\u043A\u0442\u0438\u0432\u043D\u043E\u0439: \u0441\u043B\u0435\u0434\u0443\u044E\u0449\u0430\u044F \u0441\u0431\u043E\u0440\u043A\u0430 \u0432\u043E\u0437\u044C\u043C\u0451\u0442 \u043F\u0443\u043B \u0438 \u0440\u043E\u043B\u0438 \u044D\u0442\u043E\u0439 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438",
                        disabled: !editable || layout.active,
                        onClick: () => activateLayout(layout.name),
                        children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "mark" })
                      }
                    ),
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                      NameField,
                      {
                        label: "\u0438\u043C\u044F \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438",
                        name: layout.name,
                        className: "ont-lrename",
                        editable,
                        focus: focusLayout?.name === layout.name ? focusLayout.mode : void 0,
                        duplicate: "\u0434\u0440\u0443\u0433\u043E\u0439 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u043E\u0439",
                        title: "\u0438\u043C\u044F \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u043F\u0440\u0430\u0432\u0438\u0442\u0441\u044F \u0437\u0434\u0435\u0441\u044C: Enter \u0438\u043B\u0438 \u0443\u0445\u043E\u0434 \u0438\u0437 \u043F\u043E\u043B\u044F \u0441\u043E\u0445\u0440\u0430\u043D\u044F\u044E\u0442 \u0435\u0433\u043E \u0432 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0435, Escape \u043E\u0442\u043C\u0435\u043D\u044F\u0435\u0442",
                        onRename: renameLayoutName
                      }
                    ),
                    layout.active && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "tag", children: "\u0430\u043A\u0442\u0438\u0432\u0435\u043D" }),
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-rolecount", title: "\u0441\u043A\u043E\u043B\u044C\u043A\u043E \u0440\u043E\u043B\u0435\u0439 \u043E\u0431\u044A\u044F\u0432\u043B\u0435\u043D\u043E \u0432 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0435", children: roleCountLabel(Object.keys(layout.roles).length) }),
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                      "button",
                      {
                        type: "button",
                        className: "ont-del",
                        disabled: !editable || doc.layouts.length === 1,
                        "aria-label": `\u0443\u0434\u0430\u043B\u0438\u0442\u044C \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443 ${layout.name}`,
                        title: doc.layouts.length === 1 ? "\u0435\u0434\u0438\u043D\u0441\u0442\u0432\u0435\u043D\u043D\u0443\u044E \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443 \u0443\u0434\u0430\u043B\u0438\u0442\u044C \u043D\u0435\u043B\u044C\u0437\u044F" : "\u0443\u0434\u0430\u043B\u0438\u0442\u044C \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443 \u0438\u0437 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0430; \u0444\u0430\u0439\u043B \u043C\u0435\u043D\u044F\u0435\u0442\u0441\u044F \u0442\u043E\u043B\u044C\u043A\u043E \u043F\u043E \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB",
                        onClick: () => removeLayoutRow(layout.name),
                        children: "\xD7"
                      }
                    )
                  ] }),
                  purposeEdit === layout.name ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                    "textarea",
                    {
                      className: "ont-purpose",
                      "aria-label": `\u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 ${layout.name}`,
                      rows: 2,
                      autoFocus: true,
                      value: layout.purpose ?? "",
                      onChange: (event) => setPurpose(layout.name, event.target.value),
                      onBlur: () => setPurposeEdit(void 0),
                      onKeyDown: (event) => {
                        if (event.key === "Escape") {
                          revertPurpose(layout.name);
                          setPurposeEdit(void 0);
                        } else if (event.key === "Enter" && !event.shiftKey) {
                          event.preventDefault();
                          event.currentTarget.blur();
                        }
                      }
                    }
                  ) : /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                    "button",
                    {
                      type: "button",
                      className: `ont-purpose${(layout.purpose ?? "") === "" ? " empty" : ""}`,
                      "aria-label": `\u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 ${layout.name}: \u0438\u0437\u043C\u0435\u043D\u0438\u0442\u044C`,
                      disabled: !editable,
                      onClick: () => setPurposeEdit(layout.name),
                      children: (layout.purpose ?? "") === "" ? "\u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435: \u043A\u043E\u0433\u0434\u0430 \u0432\u044B\u0431\u0438\u0440\u0430\u0442\u044C" : layout.purpose
                    }
                  )
                ]
              },
              index
            )) }),
            layoutNote !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-layout-note", role: "status", children: layoutNote })
          ] }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-right", children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-card", children: [
            /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("h2", { children: [
              "\u0420\u043E\u043B\u0438 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \xAB",
              active?.name ?? "\u2014",
              "\xBB",
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Hint, { label: "\u043F\u043E\u0447\u0435\u043C\u0443 \u0440\u043E\u043B\u044C \u043C\u0435\u043D\u044F\u0435\u0442\u0441\u044F \u0432\u043E \u0432\u0441\u0435\u0445 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430\u0445 \u0444\u0430\u0439\u043B\u0430", children: "\u0420\u043E\u043B\u044C \u2014 \u0441\u0442\u0440\u043E\u043A\u0430 \u043A\u0430\u0436\u0434\u043E\u0439 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u0444\u0430\u0439\u043B\u0430: \u043D\u0430\u0431\u043E\u0440 \u0440\u043E\u043B\u0435\u0439 \u043E\u0431\u044F\u0437\u0430\u043D \u0441\u043E\u0432\u043F\u0430\u0434\u0430\u0442\u044C, \u0438\u043D\u0430\u0447\u0435 \u0441\u0445\u0435\u043C\u0430 \u043D\u0435 \u043F\u0440\u043E\u043F\u0443\u0441\u0442\u0438\u0442 \u0444\u0430\u0439\u043B. \xAB+ \u0440\u043E\u043B\u044C\xBB \u043F\u0438\u0448\u0435\u0442 \u0438\u043C\u044F \u0438 \u0432\u044B\u0431\u0440\u0430\u043D\u043D\u044B\u0439 \u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0432\u043E \u0432\u0441\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438, \xAB\xD7\xBB \u0443\u0431\u0438\u0440\u0430\u0435\u0442 \u0438\u043C\u044F \u043E\u0442\u043E\u0432\u0441\u044E\u0434\u0443. \u041F\u0440\u0430\u0432\u043A\u0438 \u043A\u043E\u043F\u044F\u0442\u0441\u044F \u0432 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0435 \u0438 \u0443\u0445\u043E\u0434\u044F\u0442 \u0432 \u0444\u0430\u0439\u043B \u043F\u043E \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB; \u0443\u0434\u0430\u043B\u0438\u0442\u044C \u0440\u043E\u043B\u044C \u044F\u0434\u0440\u0430 \u043F\u0430\u043D\u0435\u043B\u044C \u043D\u0435 \u0437\u0430\u043F\u0440\u0435\u0449\u0430\u0435\u0442, \u043E\u0442\u043A\u0430\u0437 \u043F\u0440\u0438\u0434\u0451\u0442 \u043F\u043E\u0437\u0436\u0435 \u0438 \u0433\u0440\u043E\u043C\u043A\u043E." }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "cnt", children: roleCountLabel(roleNames.length) }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                "button",
                {
                  ref: addRoleButton,
                  type: "button",
                  className: "ont-addroute",
                  disabled: !editable || active === void 0,
                  "aria-label": "\u0434\u043E\u0431\u0430\u0432\u0438\u0442\u044C \u0440\u043E\u043B\u044C \u0432\u043E \u0432\u0441\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u0444\u0430\u0439\u043B\u0430",
                  title: active === void 0 ? "\u0441\u043D\u0430\u0447\u0430\u043B\u0430 \u0434\u043E\u0431\u0430\u0432\u044C\u0442\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0443" : "\u0434\u043E\u0431\u0430\u0432\u0438\u0442\u044C \u0440\u043E\u043B\u044C: \u0438\u043C\u044F \u0438 \u043C\u0430\u0440\u0448\u0440\u0443\u0442, \u0441\u0442\u0440\u043E\u043A\u0430 \u043F\u043E\u044F\u0432\u0438\u0442\u0441\u044F \u0432\u043E \u0432\u0441\u0435\u0445 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430\u0445 \u0444\u0430\u0439\u043B\u0430; \u0432 \u0444\u0430\u0439\u043B \u0443\u0439\u0434\u0451\u0442 \u043F\u043E \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB",
                  onClick: () => {
                    setRoleForm(true);
                    setRoleError(void 0);
                    setRoleNote(void 0);
                  },
                  children: "+ \u0440\u043E\u043B\u044C"
                }
              )
            ] }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", { className: "ont-table", children: [
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0420\u043E\u043B\u044C" }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u041C\u0430\u0440\u0448\u0440\u0443\u0442" }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0423\u0440\u043E\u0432\u0435\u043D\u044C" }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0421\u0435\u0439\u0447\u0430\u0441" }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {})
              ] }) }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tbody", { children: roleNames.map((role) => {
                const routeName = active?.roles[role] ?? null;
                return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { className: "ont-role", children: role }),
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                    Dropdown,
                    {
                      label: `\u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0440\u043E\u043B\u0438 ${role}`,
                      value: routeName ?? "__none__",
                      choices: [
                        { value: "__none__", label: "(\u043D\u0435\u0442 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430)" },
                        ...routes.map((route) => ({ value: route.name, label: route.name }))
                      ],
                      disabled: !editable,
                      onChange: (value) => setRoleRoute(role, value)
                    }
                  ) }),
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { className: "ont-lvl", children: routeLevel(routeName, routes) }),
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { className: "ont-now", title: "\u043A\u0430\u043A \u0437\u0430\u043F\u0438\u0441\u0430\u043D\u043E \u0432 \u0444\u0430\u0439\u043B\u0435 \u0441\u0435\u0439\u0447\u0430\u0441", children: snapshot === void 0 ? "" : roleRoute(baseActive?.roles[role] ?? null, baseRoutes, snapshot.activePeak) }),
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { className: "ont-delcell", children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                    "button",
                    {
                      type: "button",
                      className: "ont-del",
                      disabled: !editable,
                      "aria-label": `\u0443\u0434\u0430\u043B\u0438\u0442\u044C \u0440\u043E\u043B\u044C ${role}`,
                      title: "\u0443\u0434\u0430\u043B\u0438\u0442\u044C \u0440\u043E\u043B\u044C \u0432\u043E \u0432\u0441\u0435\u0445 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430\u0445 \u0444\u0430\u0439\u043B\u0430: \u0432 \u0444\u0430\u0439\u043B \u0443\u0439\u0434\u0451\u0442 \u043F\u043E \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB",
                      onClick: () => removeRoleRow(role),
                      children: "\xD7"
                    }
                  ) })
                ] }, role);
              }) })
            ] }),
            roleForm && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-roleform", children: [
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                "input",
                {
                  className: "ont-input",
                  autoFocus: true,
                  value: roleDraftName,
                  placeholder: "\u0438\u043C\u044F \u0440\u043E\u043B\u0438",
                  disabled: !editable,
                  "aria-label": "\u0438\u043C\u044F \u043D\u043E\u0432\u043E\u0439 \u0440\u043E\u043B\u0438",
                  onChange: (event) => {
                    setRoleDraftName(event.target.value);
                    setRoleError(void 0);
                  },
                  onKeyDown: (event) => {
                    if (event.key === "Enter") submitRole();
                    else if (event.key === "Escape") resetRoleForm();
                  }
                }
              ),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                Dropdown,
                {
                  label: "\u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u043D\u043E\u0432\u043E\u0439 \u0440\u043E\u043B\u0438",
                  value: roleDraftRoute,
                  placeholder: "\u2014 \u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u2014",
                  choices: routes.map((route) => ({ value: route.name, label: route.name })),
                  disabled: !editable,
                  onChange: (value) => {
                    setRoleDraftRoute(value);
                    setRoleError(void 0);
                  }
                }
              ),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", { type: "button", className: "ont-cta", disabled: !editable, onClick: submitRole, children: "\u0414\u043E\u0431\u0430\u0432\u0438\u0442\u044C" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", { type: "button", className: "ont-second", onClick: resetRoleForm, children: "\u041E\u0442\u043C\u0435\u043D\u0430" })
            ] }),
            roleError !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-roleform-error", children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(NoticeView, { notice: roleError }) }),
            roleNote !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-layout-note", role: "status", children: roleNote }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-pool", children: [
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "lbl", children: "\u041F\u0443\u043B \u043A\u043E\u043D\u0441\u0438\u043B\u0438\u0443\u043C\u0430" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Hint, { label: "\u0447\u0442\u043E \u0442\u0430\u043A\u043E\u0435 \u043F\u0443\u043B \u043A\u043E\u043D\u0441\u0438\u043B\u0438\u0443\u043C\u0430", children: "\u041A\u043E\u043D\u0441\u0438\u043B\u0438\u0443\u043C \u043F\u0440\u043E\u0432\u0435\u0440\u044F\u0435\u0442 \u0441\u043F\u0435\u043A\u0443 \u0441 \u043D\u0435\u0441\u043A\u043E\u043B\u044C\u043A\u0438\u0445 \u0443\u0433\u043B\u043E\u0432 \u2014 \u043F\u043E \u043E\u0434\u043D\u043E\u043C\u0443 \u0441\u0443\u0431\u0430\u0433\u0435\u043D\u0442\u0443 \u043D\u0430 \u0443\u0433\u043E\u043B; \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u044B \u0431\u0435\u0440\u0443\u0442\u0441\u044F \u0438\u0437 \u043F\u0443\u043B\u0430 \u043F\u043E \u043A\u0440\u0443\u0433\u0443. \u041D\u0443\u0436\u043D\u043E \u043C\u0438\u043D\u0438\u043C\u0443\u043C \u0434\u0432\u0430 \u0440\u0430\u0437\u043D\u044B\u0445 \u0441\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u0430 \u043C\u043E\u0434\u0435\u043B\u0435\u0439, \u0438\u043D\u0430\u0447\u0435 \u0432\u0441\u0435 \u0443\u0433\u043B\u044B \u0441\u043C\u043E\u0442\u0440\u0438\u0442 \u043E\u0434\u043D\u0430 \u043C\u043E\u0434\u0435\u043B\u044C. \u041C\u0430\u0440\u0448\u0440\u0443\u0442 \u0441\u043E \u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435\u043C \xAB\u043F\u0435\u0440\u0435\u0436\u0434\u0430\u0442\u044C\xBB \u0432 \u043F\u0443\u043B \u043D\u0435 \u0433\u043E\u0434\u0438\u0442\u0441\u044F: \u0432 \u043E\u043A\u043D\u043E \u043F\u0438\u043A\u0430 \u0440\u043E\u043B\u044C \u043D\u0430 \u043D\u0451\u043C \u043D\u0435 \u0441\u0442\u0430\u0440\u0442\u043E\u0432\u0430\u043B\u0430 \u0431\u044B." }),
              (active?.pool ?? []).map((name, index) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { className: "ont-chip", children: [
                name,
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  "button",
                  {
                    type: "button",
                    "aria-label": `\u0443\u0431\u0440\u0430\u0442\u044C ${name} \u0438\u0437 \u043F\u0443\u043B\u0430`,
                    disabled: !editable,
                    onClick: () => removePool(index),
                    children: "\xD7"
                  }
                )
              ] }, `${name}:${index}`)),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                Dropdown,
                {
                  className: "add",
                  label: "\u0434\u043E\u0431\u0430\u0432\u0438\u0442\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0432 \u043F\u0443\u043B",
                  value: void 0,
                  placeholder: "+ \u0432 \u043F\u0443\u043B",
                  choices: poolCandidates.map((name) => ({ value: name, label: name })),
                  disabled: !editable || poolCandidates.length === 0,
                  onChange: addPool
                }
              )
            ] })
          ] }) })
        ] }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-card", style: { marginTop: "14px" }, children: [
          /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("h2", { children: [
            "\u041C\u0430\u0440\u0448\u0440\u0443\u0442\u044B \xB7 \u0440\u0435\u0434\u0430\u043A\u0442\u0438\u0440\u0443\u044E\u0442\u0441\u044F \u0437\u0434\u0435\u0441\u044C \u0438 \u0436\u0438\u0432\u0443\u0442 \u0432\u043E \u0432\u0441\u0435\u0445 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430\u0445",
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Hint, { label: "\u043A\u0430\u043A \u0440\u0430\u0431\u043E\u0442\u0430\u0435\u0442 \u0438\u043C\u044F \u0438 \u0443\u0434\u0430\u043B\u0435\u043D\u0438\u0435 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430", children: "\u0418\u043C\u044F \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 \u2014 \u0438\u0434\u0435\u043D\u0442\u0438\u0444\u0438\u043A\u0430\u0442\u043E\u0440: \u043D\u0430 \u043D\u0435\u0433\u043E \u0441\u0441\u044B\u043B\u0430\u044E\u0442\u0441\u044F \u043F\u0443\u043B, \u0440\u043E\u043B\u0438 \u0438 \u043F\u0438\u043A\u043E\u0432\u044B\u0439 \u0434\u0432\u043E\u0439\u043D\u0438\u043A. Enter \u0438\u043B\u0438 \u0443\u0445\u043E\u0434 \u0438\u0437 \u043F\u043E\u043B\u044F \u043F\u0435\u0440\u0435\u0438\u043C\u0435\u043D\u043E\u0432\u044B\u0432\u0430\u044E\u0442 \u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0438 \u043F\u0435\u0440\u0435\u043D\u043E\u0441\u044F\u0442 \u044D\u0442\u0438 \u0441\u0441\u044B\u043B\u043A\u0438, Escape \u043E\u0442\u043C\u0435\u043D\u044F\u0435\u0442 \u043F\u0440\u0430\u0432\u043A\u0443. \xAB\xD7\xBB \u0443\u0434\u0430\u043B\u044F\u0435\u0442 \u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0438\u0437 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0430: \u043E\u043D \u0443\u0445\u043E\u0434\u0438\u0442 \u0438\u0437 \u043F\u0443\u043B\u043E\u0432, \u0440\u043E\u043B\u0438 \u043E\u0441\u0442\u0430\u044E\u0442\u0441\u044F \u0431\u0435\u0437 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430, \u0430 \u043F\u0438\u043A\u043E\u0432\u044B\u0435 \u0434\u0432\u043E\u0439\u043D\u0438\u043A\u0438 \u0432\u043E\u0437\u0432\u0440\u0430\u0449\u0430\u044E\u0442\u0441\u044F \u043A \xAB\u043A\u0430\u043A \u043E\u0431\u044B\u0447\u043D\u043E\xBB. \u0424\u0430\u0439\u043B \u043C\u0435\u043D\u044F\u0435\u0442\u0441\u044F \u0442\u043E\u043B\u044C\u043A\u043E \u043F\u043E \xAB\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C\xBB." }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "cnt", children: routes.length }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
              "button",
              {
                type: "button",
                ref: addRouteButton,
                className: "ont-addroute",
                disabled: !editable,
                "aria-label": "\u0434\u043E\u0431\u0430\u0432\u0438\u0442\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442",
                onClick: addRouteRow,
                children: "+ \u043C\u0430\u0440\u0448\u0440\u0443\u0442"
              }
            )
          ] }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", { className: "ont-table", children: [
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0418\u043C\u044F" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u041F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u041C\u043E\u0434\u0435\u043B\u044C" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0421\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0423\u0440\u043E\u0432\u0435\u043D\u044C" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0412 \u043F\u0438\u043A" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {}),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {})
            ] }) }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tbody", { children: routes.map((route, index) => {
              const twins = twinNames(route, routes);
              return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  NameField,
                  {
                    label: "\u0438\u043C\u044F \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430",
                    name: route.name,
                    className: "ont-rename",
                    editable,
                    focus: route.name === focusRoute ? "select" : void 0,
                    hint: usedBy(route.name, doc.layouts, routes),
                    duplicate: "\u0434\u0440\u0443\u0433\u0438\u043C \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u043E\u043C",
                    title: "\u0438\u043C\u044F \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 \u2014 \u0438\u0434\u0435\u043D\u0442\u0438\u0444\u0438\u043A\u0430\u0442\u043E\u0440: \u043F\u0443\u043B, \u0440\u043E\u043B\u0438 \u0438 \u043F\u0438\u043A\u043E\u0432\u044B\u0439 \u0434\u0432\u043E\u0439\u043D\u0438\u043A \u0441\u0441\u044B\u043B\u0430\u044E\u0442\u0441\u044F \u043D\u0430 \u043D\u0435\u0433\u043E; \u043F\u0435\u0440\u0435\u0438\u043C\u0435\u043D\u043E\u0432\u0430\u043D\u0438\u0435 \u043F\u0435\u0440\u0435\u043D\u043E\u0441\u0438\u0442 \u0441\u0441\u044B\u043B\u043A\u0438",
                    onRename: renameRouteName
                  }
                ) }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  "input",
                  {
                    className: "ont-input wide",
                    size: Math.max(18, route.provider.length + 2),
                    value: route.provider,
                    disabled: !editable,
                    "aria-label": `\u043F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
                    onChange: (event) => setRouteField(route.name, "provider", event.target.value)
                  }
                ) }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  "input",
                  {
                    className: "ont-input wide",
                    size: Math.max(18, route.model.length + 2),
                    value: route.model,
                    disabled: !editable,
                    "aria-label": `\u043C\u043E\u0434\u0435\u043B\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
                    onChange: (event) => setRouteField(route.name, "model", event.target.value)
                  }
                ) }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  "input",
                  {
                    className: "ont-input wide",
                    size: Math.max(14, route.family.length + 2),
                    value: route.family,
                    disabled: !editable,
                    "aria-label": `\u0441\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
                    title: "\u0441\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E \u043D\u0435 \u0432\u044B\u0432\u043E\u0434\u0438\u0442\u0441\u044F \u0438\u0437 \u0438\u0434\u0435\u043D\u0442\u0438\u0444\u0438\u043A\u0430\u0442\u043E\u0440\u0430 \u043C\u043E\u0434\u0435\u043B\u0438: \u043C\u0435\u043D\u044F\u0439\u0442\u0435 \u0435\u0433\u043E \u0432\u043C\u0435\u0441\u0442\u0435 \u0441 \u043F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440\u043E\u043C \u0438 \u043C\u043E\u0434\u0435\u043B\u044C\u044E",
                    onChange: (event) => setRouteField(route.name, "family", event.target.value)
                  }
                ) }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  "input",
                  {
                    className: "ont-input sm",
                    size: Math.max(8, route.effort.length + 2),
                    value: route.effort,
                    disabled: !editable,
                    "aria-label": `\u0443\u0440\u043E\u0432\u0435\u043D\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
                    onChange: (event) => setRouteField(route.name, "effort", event.target.value)
                  }
                ) }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  Dropdown,
                  {
                    className: "sm",
                    label: `\u043F\u0438\u043A \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
                    value: route.peak,
                    choices: [
                      { value: "normal", label: "\u043A\u0430\u043A \u043E\u0431\u044B\u0447\u043D\u043E" },
                      { value: "route", label: "\u2192 \u043C\u0430\u0440\u0448\u0440\u0443\u0442" },
                      { value: "wait", label: "\u043F\u0435\u0440\u0435\u0436\u0434\u0430\u0442\u044C" }
                    ],
                    disabled: !editable,
                    onChange: (value) => setPeak(route.name, value)
                  }
                ) }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: route.peak === "route" && /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  Dropdown,
                  {
                    className: "sm",
                    label: `\u043F\u0438\u043A\u043E\u0432\u044B\u0439 \u0434\u0432\u043E\u0439\u043D\u0438\u043A ${route.name}`,
                    value: route.peak_target ?? "",
                    placeholder: "\u2014 \u0434\u0432\u043E\u0439\u043D\u0438\u043A \u2014",
                    choices: [
                      { value: "", label: "\u2014 \u0434\u0432\u043E\u0439\u043D\u0438\u043A \u2014" },
                      ...twins.map((name) => ({ value: name, label: name }))
                    ],
                    disabled: !editable || twins.length === 0,
                    title: twins.length === 0 ? "\u043D\u0435\u0442 \u0434\u0440\u0443\u0433\u043E\u0433\u043E \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 \u0442\u043E\u0433\u043E \u0436\u0435 \u0441\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u0430 \u2014 \u0432\u0435\u0440\u043D\u0438\u0442\u0435 \xAB\u043A\u0430\u043A \u043E\u0431\u044B\u0447\u043D\u043E\xBB" : void 0,
                    onChange: (value) => setPeakTarget(route.name, value)
                  }
                ) }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { className: "ont-delcell", children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                  "button",
                  {
                    type: "button",
                    className: "ont-del",
                    disabled: !editable,
                    "aria-label": `\u0443\u0434\u0430\u043B\u0438\u0442\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442 ${route.name}`,
                    title: "\u0443\u0434\u0430\u043B\u0438\u0442\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0438\u0437 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A\u0430: \u0443\u0439\u0434\u0451\u0442 \u0438\u0437 \u043F\u0443\u043B\u043E\u0432, \u0440\u043E\u043B\u0438 \u043E\u0441\u0442\u0430\u043D\u0443\u0442\u0441\u044F \u0431\u0435\u0437 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430, \u043F\u0438\u043A\u043E\u0432\u044B\u0435 \u0434\u0432\u043E\u0439\u043D\u0438\u043A\u0438 \u0432\u0435\u0440\u043D\u0443\u0442\u0441\u044F \u043A \xAB\u043A\u0430\u043A \u043E\u0431\u044B\u0447\u043D\u043E\xBB",
                    onClick: () => removeRouteRow(route.name),
                    children: "\xD7"
                  }
                ) })
              ] }, index);
            }) })
          ] })
        ] }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-foot", children: [
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "\u041F\u0438\u043A:" }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "w", children: snapshot?.peakText ?? "\u2014" }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "tail", children: "\u0418\u0437\u043C\u0435\u043D\u0435\u043D\u0438\u044F \u043F\u0440\u0438\u043C\u0435\u043D\u044F\u044E\u0442\u0441\u044F \u043A \u0441\u043B\u0435\u0434\u0443\u044E\u0449\u0435\u043C\u0443 \u0441\u043F\u0430\u0432\u043D\u0443 \xB7 \u0442\u0435\u043A\u0443\u0449\u0438\u0435 \u043F\u0440\u043E\u0433\u043E\u043D\u044B \u043D\u0435 \u043F\u0435\u0440\u0435\u043A\u043B\u044E\u0447\u0430\u044E\u0442\u0441\u044F" })
        ] }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-actions", children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-savebox", children: [
          saveError !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsx)(NoticeView, { notice: saveError }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-savebar", children: [
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: `ont-dirty${dirty || readError !== void 0 || stale ? " on" : ""}`, "aria-live": "polite", children: busy ? "\u0441\u043E\u0445\u0440\u0430\u043D\u044F\u044E\u2026" : readError !== void 0 ? "\u0444\u0430\u0439\u043B \u043D\u0435 \u043F\u0440\u043E\u0447\u0438\u0442\u0430\u043D \u2014 \u0441\u043E\u0445\u0440\u0430\u043D\u0435\u043D\u0438\u0435 \u043D\u0435\u0434\u043E\u0441\u0442\u0443\u043F\u043D\u043E" : stale ? "\u0444\u0430\u0439\u043B \u0438\u0437\u043C\u0435\u043D\u0438\u043B\u0441\u044F \u0441\u043D\u0430\u0440\u0443\u0436\u0438 \u2014 \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A \u043D\u0435 \u043E\u0431\u043D\u043E\u0432\u043B\u0451\u043D" : dirty ? "\u0435\u0441\u0442\u044C \u043D\u0435\u0441\u043E\u0445\u0440\u0430\u043D\u0451\u043D\u043D\u044B\u0435 \u043F\u0440\u0430\u0432\u043A\u0438" : notConfigured ? "\u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \u043D\u0435 \u043D\u0430\u0441\u0442\u0440\u043E\u0435\u043D\u0430 \u2014 \u043F\u0435\u0440\u0432\u043E\u0435 \u0441\u043E\u0445\u0440\u0430\u043D\u0435\u043D\u0438\u0435 \u0441\u043E\u0437\u0434\u0430\u0441\u0442 \u0444\u0430\u0439\u043B" : savedAt === void 0 ? "\u0438\u0437\u043C\u0435\u043D\u0435\u043D\u0438\u0439 \u043D\u0435\u0442" : `\u0441\u043E\u0445\u0440\u0430\u043D\u0435\u043D\u043E \u0432 ${savedAt}` }),
            (stale || dirty) && /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
              "button",
              {
                type: "button",
                className: "ont-second",
                "aria-label": stale ? "\u043F\u0435\u0440\u0435\u0447\u0438\u0442\u0430\u0442\u044C \u0444\u0430\u0439\u043B \u0438 \u043E\u0442\u0431\u0440\u043E\u0441\u0438\u0442\u044C \u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A" : "\u043E\u0442\u043C\u0435\u043D\u0438\u0442\u044C \u043F\u0440\u0430\u0432\u043A\u0438 \u0438 \u0432\u0435\u0440\u043D\u0443\u0442\u044C \u0444\u0430\u0439\u043B",
                title: "\u0447\u0435\u0440\u043D\u043E\u0432\u0438\u043A \u0431\u0443\u0434\u0435\u0442 \u043E\u0442\u0431\u0440\u043E\u0448\u0435\u043D",
                onClick: reloadFile,
                children: stale ? "\u041F\u0435\u0440\u0435\u0447\u0438\u0442\u0430\u0442\u044C \u0444\u0430\u0439\u043B" : "\u041E\u0442\u043C\u0435\u043D\u0438\u0442\u044C \u043F\u0440\u0430\u0432\u043A\u0438"
              }
            ),
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
              "button",
              {
                type: "button",
                className: "ont-cta",
                disabled: !editable || !dirty || busy || readError !== void 0,
                "aria-label": "\u0441\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438",
                onClick: () => void save(),
                children: "\u0421\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C"
              }
            )
          ] })
        ] }) })
      ] })
    ] })
  ] });
}

// client-src/index.tsx
var import_jsx_runtime2 = require("react/jsx-runtime");
var inject = ["slots", "connection"];
var PANEL_ID = "ontoship-layouts";
function LayoutsIcon({ size = 16 }) {
  return /* @__PURE__ */ (0, import_jsx_runtime2.jsxs)("svg", { width: size, height: size, viewBox: "0 0 16 16", fill: "none", "aria-hidden": "true", children: [
    /* @__PURE__ */ (0, import_jsx_runtime2.jsx)("rect", { x: "2", y: "2.5", width: "12", height: "3.2", rx: "1", stroke: "currentColor", strokeWidth: "1.2" }),
    /* @__PURE__ */ (0, import_jsx_runtime2.jsx)("rect", { x: "2", y: "7.2", width: "7.2", height: "6.3", rx: "1", stroke: "currentColor", strokeWidth: "1.2" }),
    /* @__PURE__ */ (0, import_jsx_runtime2.jsx)("rect", { x: "10.6", y: "7.2", width: "3.4", height: "6.3", rx: "1", stroke: "currentColor", strokeWidth: "1.2" })
  ] });
}
function apply(ctx) {
  const connection = ctx.connection ?? ctx.get("connection");
  if (connection === void 0) {
    throw new Error("ontoship-layouts: the Client Connection service is unavailable");
  }
  const api = createPanelApi(connection);
  ctx.slots.inject("main", () => ctx.slots.register({
    name: "main",
    key: PANEL_ID,
    inject: () => ({ api })
  }, LayoutsPage));
  ctx.slots.inject("sidebar.panellist", () => ctx.slots.register({
    name: "sidebar.panellist",
    id: PANEL_ID,
    order: 30,
    label: () => "\u0420\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u041E\u043D\u0442\u043E\u0448\u0438\u043F"
  }, LayoutsIcon));
}

    return module.exports;
  },
});
