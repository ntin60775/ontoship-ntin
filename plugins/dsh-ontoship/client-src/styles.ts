/** Page styles, scoped under `.ont-panel` and built only from host theme tokens. */
export const PANEL_CSS = `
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
  border-radius: 10px; overflow: hidden; }
.ont-card h2 { font-size: 11px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase;
  color: var(--dsw-alias-label-secondary); margin: 0; padding: 11px 13px 9px;
  border-bottom: 1px solid var(--dsw-alias-border-l1); display: flex; align-items: center; gap: 8px; }
.ont-card h2 .cnt { margin-left: auto; text-transform: none; letter-spacing: 0;
  color: var(--dsw-alias-label-tertiary); font-weight: 400; font-size: 11px; }
.ont-presets { padding: 6px; display: flex; flex-direction: column; gap: 2px; }
.ont-preset { text-align: left; font: inherit; color: inherit; background: transparent; border: 0;
  padding: 8px 9px; border-radius: 7px; cursor: pointer; }
.ont-preset:hover { background: var(--dsw-alias-interactive-bg-hover); }
.ont-preset[aria-pressed="true"] { background: color-mix(in srgb, var(--dsw-alias-brand-primary) 14%, transparent);
  box-shadow: inset 2px 0 0 var(--dsw-alias-brand-primary); }
.ont-preset .top { display: flex; align-items: center; gap: 9px; }
.ont-preset .mark { width: 14px; height: 14px; border-radius: 50%;
  border: 1px solid var(--dsw-alias-label-tertiary); flex: none; }
.ont-preset[aria-pressed="true"] .mark { border-color: var(--dsw-alias-brand-primary);
  background: var(--dsw-alias-brand-primary); box-shadow: inset 0 0 0 3px var(--dsw-alias-bg-layer-1); }
.ont-preset .name { font-weight: 500; }
.ont-preset .tag { margin-left: auto; font-size: 10.5px; color: var(--dsw-alias-label-tertiary); }
.ont-preset[aria-pressed="true"] .tag { color: var(--dsw-alias-brand-primary); }
.ont-preset .sub { color: var(--dsw-alias-label-tertiary); font-size: 10.5px; margin: 2px 0 0 23px; }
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
.ont-hint { color: var(--dsw-alias-label-tertiary); font-size: 11.5px; margin-left: auto; }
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
`