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
  constructor(code, message) {
    super(message);
    this.name = "PanelError";
    this.code = code;
  }
};
function unwrap(result) {
  if (!result.ok) throw new PanelError(result.error.code, result.error.message);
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
      return unwrap(
        await connection.rpc.call(PANEL_CHANNEL, PANEL_WRITE, { document: document2, expectedHash }, signal)
      );
    }
  };
}

// client-src/LayoutsPage.tsx
var import_react = require("react");

// src/route-edit.ts
function routeEditProblem(current, next, familyTouched) {
  const empty = ["provider", "model", "effort", "family"].filter((field) => next[field].trim().length === 0);
  if (empty.length > 0) return `\u0437\u0430\u043F\u043E\u043B\u043D\u0438 \u043F\u043E\u043B\u044F \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430: ${empty.join(", ")}`;
  const identityChanged = next.provider !== current.provider || next.model !== current.model;
  if (identityChanged && !familyTouched && next.family === current.family) {
    return "\u0441\u043C\u0435\u043D\u0430 \u043F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440\u0430 \u0438\u043B\u0438 \u043C\u043E\u0434\u0435\u043B\u0438 \u0442\u0440\u0435\u0431\u0443\u0435\u0442 \u0443\u043A\u0430\u0437\u0430\u0442\u044C \u0441\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E: \u043E\u043D\u043E \u043D\u0435 \u0432\u044B\u0432\u043E\u0434\u0438\u0442\u0441\u044F \u0438\u0437 \u0438\u0434\u0435\u043D\u0442\u0438\u0444\u0438\u043A\u0430\u0442\u043E\u0440\u0430 \u043C\u043E\u0434\u0435\u043B\u0438";
  }
  return void 0;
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
.ont-shell { width: 100%; max-width: none; margin: 0; padding: 20px 24px 28px; }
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
.ont-presets { padding: 6px; display: flex; flex-direction: column; gap: 2px; }
.ont-preset { padding: 8px 9px; border-radius: 7px; }
.ont-preset:hover { background: var(--dsw-alias-interactive-bg-hover); }
.ont-preset.active { background: color-mix(in srgb, var(--dsw-alias-brand-primary) 14%, transparent);
  box-shadow: inset 2px 0 0 var(--dsw-alias-brand-primary); }
.ont-preset-head { display: flex; align-items: center; gap: 9px; width: 100%; text-align: left;
  font: inherit; color: inherit; background: transparent; border: 0; padding: 0; cursor: pointer; }
.ont-preset-head:disabled { cursor: default; }
.ont-preset .mark { width: 14px; height: 14px; border-radius: 50%;
  border: 1px solid var(--dsw-alias-label-tertiary); flex: none; }
.ont-preset.active .mark { border-color: var(--dsw-alias-brand-primary);
  background: var(--dsw-alias-brand-primary); box-shadow: inset 0 0 0 3px var(--dsw-alias-bg-layer-1); }
.ont-preset .name { font-weight: 500; }
.ont-preset .tag { margin-left: auto; font-size: 10.5px; color: var(--dsw-alias-brand-primary); }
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
  color: var(--dsw-alias-label-secondary); font-size: 11.5px; line-height: 1.5; }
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
.ont-select, .ont-input { font: inherit; color: var(--dsw-alias-label-primary);
  background: var(--dsw-alias-bg-layer-2); border: 1px solid var(--dsw-alias-border-l2);
  border-radius: 6px; padding: 4px 7px; min-width: 110px; max-width: 100%; }
.ont-select:focus-visible, .ont-input:focus-visible { outline: 2px solid var(--dsw-alias-brand-primary);
  outline-offset: 1px; }
.ont-input.sm, .ont-select.sm { min-width: 80px; }
.ont-input.wide { min-width: 140px; }
.ont-pool { display: flex; align-items: center; gap: 8px; padding: 10px 13px;
  border-top: 1px solid var(--dsw-alias-border-l1); flex-wrap: wrap; }
.ont-pool .lbl { color: var(--dsw-alias-label-secondary); font-size: 11.5px; margin-right: 2px; }
.ont-chip { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap;
  background: var(--dsw-alias-bg-layer-2); border: 1px solid var(--dsw-alias-border-l2);
  border-radius: 999px; padding: 3px 5px 3px 10px; font-size: 11.5px;
  font-family: ui-monospace, monospace; }
.ont-chip button { font: inherit; color: var(--dsw-alias-label-tertiary); background: transparent;
  border: 0; cursor: pointer; padding: 0 4px; line-height: 1; }
.ont-chip button:hover { color: var(--dsw-alias-state-error-primary); }
.ont-add { font: inherit; font-size: 11.5px; color: var(--dsw-alias-label-secondary);
  background: transparent; border: 1px dashed var(--dsw-alias-border-l2); border-radius: 999px;
  padding: 3px 10px; cursor: pointer; }
.ont-add:hover { color: var(--dsw-alias-label-primary); border-color: var(--dsw-alias-brand-primary); }
.ont-savecell { white-space: nowrap; }
.ont-save { font: inherit; font-size: 11.5px; color: var(--dsw-alias-label-secondary);
  background: var(--dsw-alias-bg-layer-2); border: 1px solid var(--dsw-alias-border-l2);
  border-radius: 6px; padding: 4px 8px; cursor: pointer; }
.ont-save:hover:not(:disabled) { color: var(--dsw-alias-label-primary); border-color: var(--dsw-alias-brand-primary); }
.ont-save:disabled { opacity: .45; cursor: default; }
.ont-problem { display: block; max-width: 230px; margin-top: 3px; white-space: normal;
  color: var(--dsw-alias-state-error-primary); font-size: 10.5px; }
.ont-mono { font-family: ui-monospace, "JetBrains Mono", monospace; font-size: 11.5px; }
.ont-rname { font-weight: 500; white-space: nowrap; }
.ont-rused { display: block; color: var(--dsw-alias-label-tertiary); font-size: 10.5px; margin-top: 2px; }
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
.ont-banner.ok { border-color: var(--dsw-alias-state-success-primary); }
.ont-banner .code { font-family: ui-monospace, monospace; font-size: 11px; opacity: .8; }
.ont-empty { padding: 16px; color: var(--dsw-alias-label-secondary); font-size: 12px; }
.ont-error-text { white-space: pre-wrap; }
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
function cloneDoc(snapshot) {
  return JSON.parse(JSON.stringify(snapshot.document));
}
function errorOf(error) {
  if (error instanceof PanelError) return { kind: "error", text: error.message, code: error.code };
  return { kind: "error", text: error instanceof Error ? error.message : String(error) };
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
  if (peak !== null && route.peak === "route" && route.peak_target !== void 0) {
    return `${routeName} \u2192 \u0432 \u043F\u0438\u043A ${route.peak_target}`;
  }
  return routeName;
}
function routeLevel(routeName, routes) {
  if (routeName === null) return "";
  return routes.find((candidate) => candidate.name === routeName)?.effort ?? "";
}
function usedBy(routeName, layouts) {
  return layouts.filter((layout) => layout.pool.includes(routeName) || Object.values(layout.roles).some((route) => route === routeName)).map((layout) => layout.name).join(" \xB7 ");
}
function fieldsOf(route) {
  return { provider: route.provider, model: route.model, effort: route.effort, family: route.family };
}
function RouteIdentity({ route, editable, onSave }) {
  const [draft, setDraft] = (0, import_react.useState)(() => fieldsOf(route));
  const [familyTouched, setFamilyTouched] = (0, import_react.useState)(false);
  const [problem, setProblem] = (0, import_react.useState)(void 0);
  (0, import_react.useEffect)(() => {
    setDraft(fieldsOf(route));
    setFamilyTouched(false);
    setProblem(void 0);
  }, [route.name, route.provider, route.model, route.effort, route.family]);
  const dirty = ["provider", "model", "effort", "family"].some((field) => draft[field] !== route[field]);
  function edit(field, value) {
    setDraft((current) => ({ ...current, [field]: value }));
    if (field === "family") setFamilyTouched(true);
    setProblem(void 0);
  }
  function save() {
    const refusal = routeEditProblem(fieldsOf(route), draft, familyTouched);
    if (refusal !== void 0) {
      setProblem(refusal);
      return;
    }
    onSave(route.name, {
      provider: draft.provider.trim(),
      model: draft.model.trim(),
      effort: draft.effort.trim(),
      family: draft.family.trim()
    });
  }
  return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(import_jsx_runtime.Fragment, { children: [
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
      "input",
      {
        className: "ont-input wide",
        size: Math.max(18, draft.provider.length + 2),
        value: draft.provider,
        disabled: !editable,
        "aria-label": `\u043F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
        onChange: (event) => edit("provider", event.target.value)
      }
    ) }),
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
      "input",
      {
        className: "ont-input wide",
        size: Math.max(18, draft.model.length + 2),
        value: draft.model,
        disabled: !editable,
        "aria-label": `\u043C\u043E\u0434\u0435\u043B\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
        onChange: (event) => edit("model", event.target.value)
      }
    ) }),
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
      "input",
      {
        className: "ont-input wide",
        size: Math.max(14, draft.family.length + 2),
        value: draft.family,
        disabled: !editable,
        "aria-label": `\u0441\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
        title: "\u0441\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E \u043D\u0435 \u0432\u044B\u0432\u043E\u0434\u0438\u0442\u0441\u044F \u0438\u0437 \u0438\u0434\u0435\u043D\u0442\u0438\u0444\u0438\u043A\u0430\u0442\u043E\u0440\u0430 \u043C\u043E\u0434\u0435\u043B\u0438: \u043F\u0440\u0430\u0432\u044C \u0435\u0433\u043E \u0432\u043C\u0435\u0441\u0442\u0435 \u0441 \u043F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440\u043E\u043C \u0438 \u043C\u043E\u0434\u0435\u043B\u044C\u044E",
        onChange: (event) => edit("family", event.target.value)
      }
    ) }),
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
      "input",
      {
        className: "ont-input sm",
        size: Math.max(8, draft.effort.length + 2),
        value: draft.effort,
        disabled: !editable,
        "aria-label": `\u0443\u0440\u043E\u0432\u0435\u043D\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
        onChange: (event) => edit("effort", event.target.value)
      }
    ) }),
    /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", { className: "ont-savecell", children: [
      /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
        "button",
        {
          type: "button",
          className: "ont-save",
          disabled: !editable || !dirty,
          "aria-label": `\u0441\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442 ${route.name}`,
          onClick: save,
          children: "\u0441\u043E\u0445\u0440\u0430\u043D\u0438\u0442\u044C"
        }
      ),
      problem !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-problem", role: "alert", children: problem })
    ] })
  ] });
}
function LayoutsPage({ api }) {
  const [snapshot, setSnapshot] = (0, import_react.useState)(void 0);
  const [error, setError] = (0, import_react.useState)(void 0);
  const [notice, setNotice] = (0, import_react.useState)(void 0);
  const [busy, setBusy] = (0, import_react.useState)(false);
  const [tick, setTick] = (0, import_react.useState)(0);
  const [purposeEdit, setPurposeEdit] = (0, import_react.useState)(void 0);
  const busyRef = (0, import_react.useRef)(false);
  const mounted = (0, import_react.useRef)(true);
  (0, import_react.useEffect)(() => {
    mounted.current = true;
    const controller = new AbortController();
    let timer;
    const load = async () => {
      if (busyRef.current) return;
      try {
        const next = await api.read(controller.signal);
        if (!mounted.current) return;
        setSnapshot(next);
        setError(void 0);
      } catch (cause) {
        if (!mounted.current || controller.signal.aborted) return;
        if (cause instanceof PanelError && cause.code.startsWith("LAYOUTS_")) setSnapshot(void 0);
        setError(errorOf(cause));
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
  async function commit(next, okText) {
    if (snapshot === void 0 || busyRef.current) return;
    busyRef.current = true;
    setBusy(true);
    setNotice(void 0);
    try {
      const written = await api.write(next, snapshot.hash);
      if (!mounted.current) return;
      setSnapshot(written);
      setError(void 0);
      setNotice({ kind: "ok", text: okText });
    } catch (cause) {
      if (!mounted.current) return;
      setNotice(errorOf(cause));
      setTick((value) => value + 1);
    } finally {
      busyRef.current = false;
      if (mounted.current) setBusy(false);
    }
  }
  const doc = snapshot === void 0 ? void 0 : cloneDoc(snapshot);
  const active = doc?.layouts.find((layout) => layout.active);
  const routes = doc?.routes ?? [];
  const editable = !busy && doc !== void 0 && active !== void 0;
  function mutate(change, okText) {
    if (doc === void 0 || active === void 0) return;
    const next = JSON.parse(JSON.stringify(doc));
    const layout = next.layouts.find((candidate) => candidate.active);
    if (layout === void 0) return;
    change(next, layout);
    void commit(next, okText);
  }
  function activateLayout(name) {
    if (doc === void 0 || snapshot === void 0 || active?.name === name) return;
    const next = JSON.parse(JSON.stringify(doc));
    for (const layout of next.layouts) layout.active = layout.name === name;
    void commit(next, `\u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430 \xAB${name}\xBB \u0430\u043A\u0442\u0438\u0432\u043D\u0430`);
  }
  function setRoleRoute(role, value) {
    mutate((_document, layout) => {
      layout.roles[role] = value === "__none__" ? null : value;
    }, `\u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0440\u043E\u043B\u0438 \xAB${role}\xBB \u0441\u043E\u0445\u0440\u0430\u043D\u0451\u043D`);
  }
  function savePurpose(layoutName, value) {
    const layout = doc?.layouts.find((candidate) => candidate.name === layoutName);
    if (layout === void 0 || doc === void 0) return;
    const next = value.trim();
    if ((layout.purpose ?? "") === next) return;
    const copy = JSON.parse(JSON.stringify(doc));
    const target = copy.layouts.find((candidate) => candidate.name === layoutName);
    if (target === void 0) return;
    if (next === "") delete target.purpose;
    else target.purpose = next;
    void commit(copy, next === "" ? `\u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \xAB${layoutName}\xBB \u043E\u0447\u0438\u0449\u0435\u043D\u043E` : `\u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \xAB${layoutName}\xBB \u0441\u043E\u0445\u0440\u0430\u043D\u0435\u043D\u043E`);
  }
  function saveRoute(routeName, fields) {
    const route = routes.find((candidate) => candidate.name === routeName);
    if (route === void 0) return;
    if (["provider", "model", "effort", "family"].every((field) => route[field] === fields[field])) return;
    mutate((document2) => {
      const target = document2.routes.find((candidate) => candidate.name === routeName);
      if (target === void 0) return;
      target.provider = fields.provider;
      target.model = fields.model;
      target.effort = fields.effort;
      target.family = fields.family;
    }, `\u043C\u0430\u0440\u0448\u0440\u0443\u0442 \xAB${routeName}\xBB \u0441\u043E\u0445\u0440\u0430\u043D\u0451\u043D`);
  }
  function setPeak(routeName, value) {
    mutate((document2) => {
      const route = document2.routes.find((candidate) => candidate.name === routeName);
      if (route === void 0) return;
      route.peak = value;
      if (value !== "route") {
        delete route.peak_target;
        return;
      }
      const sameFamily = document2.routes.find((candidate) => candidate.name !== routeName && candidate.family === route.family && candidate.peak !== "wait");
      if (sameFamily !== void 0) route.peak_target = sameFamily.name;
      else delete route.peak_target;
    }, `\u043F\u0438\u043A \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 \xAB${routeName}\xBB \u0441\u043E\u0445\u0440\u0430\u043D\u0451\u043D`);
  }
  function setPeakTarget(routeName, target) {
    mutate((document2) => {
      const route = document2.routes.find((candidate) => candidate.name === routeName);
      if (route !== void 0) route.peak_target = target;
    }, `\u043F\u0438\u043A\u043E\u0432\u044B\u0439 \u0434\u0432\u043E\u0439\u043D\u0438\u043A \xAB${routeName}\xBB \u0441\u043E\u0445\u0440\u0430\u043D\u0451\u043D`);
  }
  function addPool(routeName) {
    if (routeName === "") return;
    mutate((_document, layout) => {
      if (!layout.pool.includes(routeName)) layout.pool.push(routeName);
    }, `\u043C\u0430\u0440\u0448\u0440\u0443\u0442 \xAB${routeName}\xBB \u0434\u043E\u0431\u0430\u0432\u043B\u0435\u043D \u0432 \u043F\u0443\u043B`);
  }
  function removePool(index) {
    mutate((_document, layout) => {
      layout.pool.splice(index, 1);
    }, "\u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0443\u0431\u0440\u0430\u043D \u0438\u0437 \u043F\u0443\u043B\u0430");
  }
  const poolFamilies = new Set((active?.pool ?? []).map((name) => routes.find((route) => route.name === name)?.family).filter((family) => family !== void 0));
  const poolCandidates = active === void 0 ? [] : routes.filter((route) => !active.pool.includes(route.name) && route.peak !== "wait" && !poolFamilies.has(route.family)).map((route) => route.name);
  return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-panel", children: [
    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("style", { children: PANEL_CSS }),
    /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-shell", children: [
      /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-head", children: [
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h1", { children: "\u0420\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u041E\u043D\u0442\u043E\u0448\u0438\u043F" }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-crumb", children: "OntoShip \xB7 \u043C\u0430\u0448\u0438\u043D\u043D\u044B\u0435 \u043D\u0430\u0441\u0442\u0440\u043E\u0439\u043A\u0438" }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-clock", children: snapshot === void 0 ? "\u043D\u0435\u0442 \u0434\u0430\u043D\u043D\u044B\u0445" : /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(import_jsx_runtime.Fragment, { children: [
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: `ont-dot${snapshot.activePeak === null ? "" : " peak"}` }),
          currentClock(snapshot.now, snapshot.displayZone),
          " \xB7 ",
          statusText(snapshot)
        ] }) })
      ] }),
      error !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-banner error", role: "alert", children: [
        error.code !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { className: "code", children: [
          "[",
          error.code,
          "] "
        ] }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-error-text", children: error.text })
      ] }),
      notice !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: `ont-banner ${notice.kind}`, role: "status", "aria-live": "polite", children: [
        notice.code !== void 0 && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { className: "code", children: [
          "[",
          notice.code,
          "] "
        ] }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-error-text", children: notice.text })
      ] }),
      snapshot === void 0 ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-empty", children: error === void 0 ? "\u0437\u0430\u0433\u0440\u0443\u0437\u043A\u0430 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043E\u043A\u2026" : "\u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u043D\u0435 \u043F\u0440\u043E\u0447\u0438\u0442\u0430\u043D\u044B \u2014 \u0441\u043C. \u043E\u0448\u0438\u0431\u043A\u0443 \u0432\u044B\u0448\u0435" }) : /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(import_jsx_runtime.Fragment, { children: [
        /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-grid", children: [
          /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-card", children: [
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: "\u0420\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \u041E\u043D\u0442\u043E\u0448\u0438\u043F" }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-presets", children: snapshot.document.layouts.map((layout) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
              "div",
              {
                className: `ont-preset${layout.active ? " active" : ""}`,
                children: [
                  /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
                    "button",
                    {
                      type: "button",
                      className: "ont-preset-head",
                      "aria-pressed": layout.active,
                      disabled: busy,
                      onClick: () => activateLayout(layout.name),
                      children: [
                        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "mark" }),
                        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "name", children: layout.name }),
                        layout.active && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "tag", children: "\u0430\u043A\u0442\u0438\u0432\u0435\u043D" })
                      ]
                    }
                  ),
                  purposeEdit === layout.name ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)(
                    "textarea",
                    {
                      className: "ont-purpose",
                      "aria-label": `\u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 ${layout.name}`,
                      rows: 2,
                      autoFocus: true,
                      defaultValue: layout.purpose ?? "",
                      onBlur: (event) => {
                        setPurposeEdit(void 0);
                        savePurpose(layout.name, event.target.value);
                      },
                      onKeyDown: (event) => {
                        if (event.key === "Escape") {
                          event.currentTarget.value = layout.purpose ?? "";
                          event.currentTarget.blur();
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
                      className: `ont-purpose${layout.purpose === void 0 ? " empty" : ""}`,
                      "aria-label": `\u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 ${layout.name}: \u0438\u0437\u043C\u0435\u043D\u0438\u0442\u044C`,
                      disabled: !editable,
                      onClick: () => setPurposeEdit(layout.name),
                      children: layout.purpose ?? "\u043D\u0430\u0437\u043D\u0430\u0447\u0435\u043D\u0438\u0435: \u043A\u043E\u0433\u0434\u0430 \u0432\u044B\u0431\u0438\u0440\u0430\u0442\u044C"
                    }
                  )
                ]
              },
              `${layout.name}:${snapshot.hash}:${tick}`
            )) })
          ] }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "ont-right", children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-card", children: [
            /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("h2", { children: [
              "\u0420\u043E\u043B\u0438 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0438 \xAB",
              active?.name ?? "\u2014",
              "\xBB"
            ] }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", { className: "ont-table", children: [
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0420\u043E\u043B\u044C" }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u041C\u0430\u0440\u0448\u0440\u0443\u0442" }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0423\u0440\u043E\u0432\u0435\u043D\u044C" }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0421\u0435\u0439\u0447\u0430\u0441" })
              ] }) }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tbody", { children: Object.keys(active?.roles ?? {}).sort().map((role) => {
                const routeName = active?.roles[role] ?? null;
                return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { className: "ont-role", children: role }),
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
                    "select",
                    {
                      className: "ont-select",
                      "aria-label": `\u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0440\u043E\u043B\u0438 ${role}`,
                      value: routeName ?? "__none__",
                      disabled: !editable,
                      onChange: (event) => setRoleRoute(role, event.target.value),
                      children: [
                        /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: "__none__", children: "(\u043D\u0435\u0442 \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430)" }),
                        routes.map((route) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: route.name, children: route.name }, route.name))
                      ]
                    }
                  ) }),
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { className: "ont-lvl", children: routeLevel(routeName, routes) }),
                  /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { className: "ont-now", children: roleRoute(routeName, routes, snapshot.activePeak) })
                ] }, `${role}:${snapshot.hash}:${tick}`);
              }) })
            ] }),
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
              ] }, `${name}:${index}:${snapshot.hash}`)),
              /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
                "select",
                {
                  className: "ont-add",
                  "aria-label": "\u0434\u043E\u0431\u0430\u0432\u0438\u0442\u044C \u043C\u0430\u0440\u0448\u0440\u0443\u0442 \u0432 \u043F\u0443\u043B",
                  value: "",
                  disabled: !editable || poolCandidates.length === 0,
                  onChange: (event) => addPool(event.target.value),
                  children: [
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: "", children: "+ \u043C\u0430\u0440\u0448\u0440\u0443\u0442" }),
                    poolCandidates.map((name) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: name, children: name }, name))
                  ]
                }
              )
            ] })
          ] }) })
        ] }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-card", style: { marginTop: "14px" }, children: [
          /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("h2", { children: [
            "\u041C\u0430\u0440\u0448\u0440\u0443\u0442\u044B \xB7 \u0440\u0435\u0434\u0430\u043A\u0442\u0438\u0440\u0443\u044E\u0442\u0441\u044F \u0437\u0434\u0435\u0441\u044C \u0438 \u0436\u0438\u0432\u0443\u0442 \u0432\u043E \u0432\u0441\u0435\u0445 \u0440\u0430\u0441\u043A\u043B\u0430\u0434\u043A\u0430\u0445",
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "cnt", children: routes.length })
          ] }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", { className: "ont-table", children: [
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0418\u043C\u044F" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u041F\u0440\u043E\u0432\u0430\u0439\u0434\u0435\u0440" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u041C\u043E\u0434\u0435\u043B\u044C" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0421\u0435\u043C\u0435\u0439\u0441\u0442\u0432\u043E" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0423\u0440\u043E\u0432\u0435\u043D\u044C" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {}),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "\u0412 \u043F\u0438\u043A" }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {})
            ] }) }),
            /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tbody", { children: routes.map((route) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
              /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", { children: [
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-mono ont-rname", children: route.name }),
                /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "ont-rused", children: usedBy(route.name, doc?.layouts ?? []) })
              ] }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)(RouteIdentity, { route, editable, onSave: saveRoute }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
                "select",
                {
                  className: "ont-select sm",
                  "aria-label": `\u043F\u0438\u043A \u043C\u0430\u0440\u0448\u0440\u0443\u0442\u0430 ${route.name}`,
                  value: route.peak,
                  disabled: !editable,
                  onChange: (event) => setPeak(route.name, event.target.value),
                  children: [
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: "normal", children: "\u043A\u0430\u043A \u043E\u0431\u044B\u0447\u043D\u043E" }),
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: "route", children: "\u2192 \u043C\u0430\u0440\u0448\u0440\u0443\u0442" }),
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: "wait", children: "\u043F\u0435\u0440\u0435\u0436\u0434\u0430\u0442\u044C" })
                  ]
                }
              ) }),
              /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: route.peak === "route" && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(
                "select",
                {
                  className: "ont-select sm",
                  "aria-label": `\u043F\u0438\u043A\u043E\u0432\u044B\u0439 \u0434\u0432\u043E\u0439\u043D\u0438\u043A ${route.name}`,
                  value: route.peak_target ?? "",
                  disabled: !editable,
                  onChange: (event) => setPeakTarget(route.name, event.target.value),
                  children: [
                    /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: "", children: "\u2014 \u0434\u0432\u043E\u0439\u043D\u0438\u043A \u2014" }),
                    routes.filter((candidate) => candidate.family === route.family && candidate.peak !== "wait").map((candidate) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", { value: candidate.name, children: candidate.name }, candidate.name))
                  ]
                }
              ) })
            ] }, `${route.name}:${snapshot.hash}:${tick}`)) })
          ] })
        ] }),
        /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { className: "ont-foot", children: [
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "\u041F\u0438\u043A:" }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "w", children: snapshot.peakText }),
          /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "tail", children: "\u0418\u0437\u043C\u0435\u043D\u0435\u043D\u0438\u044F \u043F\u0440\u0438\u043C\u0435\u043D\u044F\u044E\u0442\u0441\u044F \u043A \u0441\u043B\u0435\u0434\u0443\u044E\u0449\u0435\u043C\u0443 \u0441\u043F\u0430\u0432\u043D\u0443 \xB7 \u0442\u0435\u043A\u0443\u0449\u0438\u0435 \u043F\u0440\u043E\u0433\u043E\u043D\u044B \u043D\u0435 \u043F\u0435\u0440\u0435\u043A\u043B\u044E\u0447\u0430\u044E\u0442\u0441\u044F" })
        ] })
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
