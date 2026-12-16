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
`