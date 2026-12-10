const maxChars = 4000;
const bridge = window.AstrBotPluginView;
const form = document.getElementById("screen");
const input = document.getElementById("text");
const button = document.getElementById("submit");
const status = document.getElementById("status");

const messages = {
  checking: "Screening…",
  hold: "Hold for review. The structural check found a pattern. Behavioral screening did not run.",
  no_finding: "No structural finding. Behavioral screening did not run.",
  unsupported: "Enter plain text of 1 to 4,000 characters.",
  unavailable: "Screening unavailable. No result was established.",
};

let state = "";

function translate(key, fallback) {
  return bridge?.t(`views.screen.${key}`, fallback) ?? fallback;
}

function renderStatus() {
  status.textContent = state ? translate(state, messages[state]) : "";
}

function render() {
  document.documentElement.lang = bridge.getLocale() === "zh-CN" ? "zh-CN" : "en";
  for (const key of ["title", "help", "label", "submit"]) {
    const element = document.getElementById(key);
    element.textContent = translate(key, element.textContent);
  }
  renderStatus();
}

try {
  await bridge.ready();
  bridge.onContext(render);
  button.disabled = false;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (button.disabled) return;
    const text = input.value;
    if (text.length > maxChars * 2 || !text.trim() || Array.from(text).length > maxChars) {
      state = "unsupported";
      renderStatus();
      return;
    }
    button.disabled = true;
    input.readOnly = true;
    state = "checking";
    renderStatus();
    try {
      const result = await bridge.apiPost("screen", { text });
      state = ["hold", "no_finding", "unsupported", "unavailable"].includes(result?.outcome)
        ? result.outcome
        : "unavailable";
    } catch {
      state = "unavailable";
    } finally {
      button.disabled = false;
      input.readOnly = false;
      renderStatus();
    }
  });
  input.addEventListener("input", () => {
    state = "";
    renderStatus();
  });
} catch {
  state = "unavailable";
  renderStatus();
}
