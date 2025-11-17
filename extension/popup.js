import { DEFAULT_PROFILE } from "./profileDefaults.js";

const textarea = document.getElementById("profileInput");
const statusEl = document.getElementById("status");
const saveButton = document.getElementById("saveButton");
const resetButton = document.getElementById("resetButton");

init();

async function init() {
  const profile = await fetchProfile();
  textarea.value = JSON.stringify(profile ?? DEFAULT_PROFILE, null, 2);
  saveButton.addEventListener("click", onSave);
  resetButton.addEventListener("click", onReset);
}

function fetchProfile() {
  return new Promise((resolve) => {
    chrome.runtime.sendMessage({ type: "getProfile" }, (response) => {
      if (chrome.runtime.lastError) {
        setStatus(chrome.runtime.lastError.message, true);
        resolve(null);
        return;
      }
      if (response?.error) {
        setStatus(response.error, true);
        resolve(null);
        return;
      }
      resolve(response?.profile ?? null);
    });
  });
}

function saveProfile(profile) {
  return new Promise((resolve) => {
    chrome.runtime.sendMessage({ type: "saveProfile", profile }, (response) => {
      if (chrome.runtime.lastError) {
        setStatus(chrome.runtime.lastError.message, true);
        resolve(false);
        return;
      }
      if (response?.error) {
        setStatus(response.error, true);
        resolve(false);
        return;
      }
      resolve(true);
    });
  });
}

async function onSave() {
  try {
    const profile = JSON.parse(textarea.value);
    const ok = await saveProfile(profile);
    if (ok) {
      setStatus("Profile saved.", false);
    }
  } catch (error) {
    setStatus(`Invalid JSON: ${error.message}`, true);
  }
}

function onReset() {
  textarea.value = JSON.stringify(DEFAULT_PROFILE, null, 2);
  setStatus("Loaded default profile. Click Save to apply.", false);
}

function setStatus(message, isError) {
  statusEl.textContent = message;
  statusEl.style.color = isError ? "#fca5a5" : "#bae6fd";
}
