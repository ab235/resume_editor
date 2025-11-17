(async function init() {
  const profile = await requestProfile();
  if (!profile) {
    console.warn("ATS Autofill: No profile found");
    return;
  }
  injectStyles();
  const panel = buildPanel(profile);
  document.body.appendChild(panel);
})();

function requestProfile() {
  return new Promise((resolve) => {
    chrome.runtime.sendMessage({ type: "getProfile" }, (response) => {
      if (chrome.runtime.lastError) {
        console.error("ATS Autofill:", chrome.runtime.lastError.message);
        resolve(null);
        return;
      }
      if (response?.error) {
        console.error("ATS Autofill:", response.error);
        resolve(null);
        return;
      }
      resolve(response?.profile ?? null);
    });
  });
}

function buildPanel(profile) {
  const panel = document.createElement("div");
  panel.className = "ats-autofill-panel";

  const title = document.createElement("div");
  title.className = "ats-autofill-panel__title";
  title.textContent = "ATS Autofill Assistant";

  const description = document.createElement("p");
  const name =
    profile.personal_info?.full_name ||
    `${profile.personal_info?.first_name ?? ""} ${profile.personal_info?.last_name ?? ""}`.trim() ||
    profile.personal?.full_name ||
    "your profile";
  description.textContent = `Ready to autofill this application using ${name}.`;

  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Auto-fill now";
  button.addEventListener("click", async () => {
    button.disabled = true;
    button.textContent = "Filling…";
    const results = await runAutofill(profile);
    renderResults(panel, results);
    button.disabled = false;
    button.textContent = "Run again";
  });

  const resultsList = document.createElement("ul");
  resultsList.className = "ats-autofill-panel__results";

  const closeButton = document.createElement("button");
  closeButton.className = "ats-autofill-panel__close";
  closeButton.type = "button";
  closeButton.textContent = "×";
  closeButton.title = "Hide panel";
  closeButton.addEventListener("click", () => panel.remove());

  panel.appendChild(closeButton);
  panel.appendChild(title);
  panel.appendChild(description);
  panel.appendChild(button);
  panel.appendChild(resultsList);
  return panel;
}

async function runAutofill(profile) {
  const results = [];
  for (const template of QUESTION_TEMPLATES) {
    const value = getAnswer(profile, template.slug);
    if (!value && value !== false) {
      results.push({ slug: template.slug, prompt: template.prompt, status: "missing" });
      continue;
    }
    const field = findField(template);
    if (!field) {
      results.push({ slug: template.slug, prompt: template.prompt, status: "not_found" });
      continue;
    }
    try {
      applyValue(field, template.type, value);
      results.push({ slug: template.slug, prompt: template.prompt, status: "filled" });
    } catch (error) {
      console.error("ATS Autofill error", error);
      results.push({ slug: template.slug, prompt: template.prompt, status: "error" });
    }
  }
  return results;
}

function findField(template) {
  if (template.selectors) {
    for (const selector of template.selectors) {
      const element = document.querySelector(selector);
      if (element) {
        return element;
      }
    }
  }
  if (template.labelKeywords) {
    for (const keywordList of template.labelKeywords) {
      const element = findByLabelKeywords(keywordList);
      if (element) {
        return element;
      }
    }
  }
  if (template.attributeKeywords) {
    for (const keywordList of template.attributeKeywords) {
      const element = findByAttributeKeywords(keywordList);
      if (element) {
        return element;
      }
    }
  }
  return null;
}

function findByLabelKeywords(keywords) {
  const lowered = keywords.map((word) => word.toLowerCase());
  const labels = document.querySelectorAll("label");
  for (const label of labels) {
    const text = label.textContent?.trim().toLowerCase() ?? "";
    if (!lowered.every((keyword) => text.includes(keyword))) {
      continue;
    }
    const forId = label.getAttribute("for");
    if (forId) {
      const element = document.getElementById(forId);
      if (element) {
        return element;
      }
    }
    const nested = label.querySelector("input,textarea,select");
    if (nested) {
      return nested;
    }
  }
  return null;
}

function findByAttributeKeywords(keywords) {
  const lowered = keywords.map((word) => word.toLowerCase());
  const candidates = document.querySelectorAll("input,textarea,select");
  for (const field of candidates) {
    const attributes = [
      field.getAttribute("name"),
      field.getAttribute("id"),
      field.getAttribute("placeholder"),
      field.getAttribute("aria-label"),
      field.closest("[data-automation-id]")?.getAttribute("data-automation-id")
    ]
      .filter(Boolean)
      .map((value) => value.toLowerCase());
    if (attributes.some((value) => lowered.every((keyword) => value.includes(keyword)))) {
      return field;
    }
  }
  return null;
}

function applyValue(element, type, value) {
  const tag = element.tagName.toLowerCase();
  const inputType = element.getAttribute?.("type")?.toLowerCase() ?? "";
  if (type === "checkbox" || (tag === "input" && inputType === "checkbox")) {
    element.checked = Boolean(value);
    element.dispatchEvent(new Event("change", { bubbles: true }));
    return;
  }
  if (tag === "select") {
    element.value = value;
    element.dispatchEvent(new Event("change", { bubbles: true }));
    return;
  }
  if (type === "date") {
    element.value = value;
    element.dispatchEvent(new Event("input", { bubbles: true }));
    return;
  }
  element.value = value;
  element.dispatchEvent(new Event("input", { bubbles: true }));
}

function renderResults(panel, results) {
  const list = panel.querySelector(".ats-autofill-panel__results");
  if (!list) {
    return;
  }
  list.innerHTML = "";
  results.forEach((result) => {
    const item = document.createElement("li");
    item.textContent = `${result.prompt}: ${result.status}`;
    if (result.status === "filled") {
      item.className = "ats-autofill-panel__result--filled";
    } else if (result.status === "missing") {
      item.className = "ats-autofill-panel__result--missing";
    } else if (result.status === "not_found") {
      item.className = "ats-autofill-panel__result--notfound";
    } else {
      item.className = "ats-autofill-panel__result--error";
    }
    list.appendChild(item);
  });
}

function injectStyles() {
  if (document.getElementById("ats-autofill-styles")) {
    return;
  }
  const style = document.createElement("style");
  style.id = "ats-autofill-styles";
  style.textContent = `
    .ats-autofill-panel {
      position: fixed;
      bottom: 24px;
      right: 24px;
      width: 280px;
      z-index: 99999;
      background: #111827;
      color: #f9fafb;
      border-radius: 12px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
      padding: 16px;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    .ats-autofill-panel__title {
      font-size: 16px;
      font-weight: 600;
      margin-bottom: 6px;
    }
    .ats-autofill-panel p {
      margin: 0 0 12px 0;
      font-size: 13px;
      color: #d1d5db;
    }
    .ats-autofill-panel button {
      background: #22c55e;
      color: #0b0f19;
      border: none;
      border-radius: 8px;
      padding: 8px 12px;
      font-size: 13px;
      cursor: pointer;
    }
    .ats-autofill-panel button:disabled {
      opacity: 0.6;
      cursor: progress;
    }
    .ats-autofill-panel__close {
      position: absolute;
      top: 8px;
      right: 10px;
      background: transparent;
      color: #9ca3af;
      font-size: 18px;
      padding: 0;
      cursor: pointer;
    }
    .ats-autofill-panel__results {
      list-style: none;
      padding: 0;
      margin: 12px 0 0 0;
      max-height: 200px;
      overflow-y: auto;
    }
    .ats-autofill-panel__results li {
      font-size: 12px;
      margin-bottom: 6px;
    }
    .ats-autofill-panel__result--filled {
      color: #a7f3d0;
    }
    .ats-autofill-panel__result--missing {
      color: #fbbf24;
    }
    .ats-autofill-panel__result--notfound,
    .ats-autofill-panel__result--error {
      color: #fca5a5;
    }
  `;
  document.head.appendChild(style);
}
