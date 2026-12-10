// Calm for Claude Code — a minimal transcript filter.
//
// While on: ToolUse, ToolResult and ToolGroup rows draw at zero height. Everything
// else (your prompts, Claude's text, the spinner) draws as Claude Code draws it.
// It never rewrites a message. Hidden rows stay in the transcript, the model context,
// the session file and exports. Toggle off and every row comes back.
//
// Toggle: /calm. The choice persists in this plugin's own store, a JSON file Claude
// Code keeps under ~/.claude, so it survives restarts and applies in every project.
// Kill switch: the whole module is a no-op unless CLAUDE_CODE_ENABLE_FUNCTION_HOOKS=1.
//
// Pattern borrowed from firstmate's Calm mod (github.com/kunchenguid/firstmate),
// rewritten without the sailboat spinner, the Firstmate-marker hiding and the
// working-note hiding. Only tool rows are touched.
import type { EngineInterface, Register, RenderElement, RenderInput } from "claude-code";

const CALM_COMMAND = "calm";
const STORE_KEY = "calm";

let calm = false;
let activation: Promise<boolean> | undefined;
let loading: Promise<void> | undefined;

function isActivated($: EngineInterface): Promise<boolean> {
  if (activation === undefined) {
    activation = $.env.get("CLAUDE_CODE_ENABLE_FUNCTION_HOOKS").then(
      (value) => value === "1",
      () => false,
    );
  }
  return activation;
}

async function load($: EngineInterface): Promise<void> {
  try {
    calm = (await $.store.get(STORE_KEY)) === true;
  } catch {
    calm = false;
  }
  $.ui.invalidate("ui.render");
}

// Lazy and cached: a resumed transcript can draw rows before session.start, so every
// hook awaits this load instead of trusting a stale "off".
function ensureLoaded($: EngineInterface): Promise<void> {
  if (loading === undefined) loading = load($);
  return loading;
}

/** A zero-height drawing: the row contributes nothing to the transcript's layout. */
function hiddenRow($: EngineInterface, e: RenderInput): RenderElement {
  const { Box } = $.ui.resolve(e);
  return Box({ display: "none" });
}

export const register: Register = (on) => {
  on("session.start", async ($, e, next) => {
    if (!(await isActivated($))) return next(e);
    loading = undefined;
    await ensureLoaded($);
    await $.command.register({
      name: CALM_COMMAND,
      description: "Toggle Calm: hide or show tool-call rows in the transcript.",
    });
    return next(e);
  });

  on("command.run", { command: CALM_COMMAND }, async ($, e, next) => {
    if (!(await isActivated($))) return next(e);
    await ensureLoaded($);
    const active = !calm;
    try {
      await $.store.set(STORE_KEY, active);
    } catch (error) {
      const reason = error instanceof Error ? error.message : String(error);
      $.ui.toast(`Calm unchanged: could not save the preference (${reason})`);
      return {};
    }
    calm = active;
    $.ui.invalidate("ui.render");
    $.ui.toast(active ? "Calm on — tool rows hidden" : "Calm off — tool rows shown");
    // No `text`: the toggle leaves no output row in the transcript.
    return {};
  });

  // One hook per row type, written out so `claude plugin validate` can read each filter.
  on("ui.render", { component: "ToolUse" }, async ($, e, next) => {
    if (!(await isActivated($))) return next(e);
    await ensureLoaded($);
    return calm ? hiddenRow($, e) : next(e);
  });
  on("ui.render", { component: "ToolResult" }, async ($, e, next) => {
    if (!(await isActivated($))) return next(e);
    await ensureLoaded($);
    return calm ? hiddenRow($, e) : next(e);
  });
  on("ui.render", { component: "ToolGroup" }, async ($, e, next) => {
    if (!(await isActivated($))) return next(e);
    await ensureLoaded($);
    return calm ? hiddenRow($, e) : next(e);
  });
};
