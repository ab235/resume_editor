import { DEFAULT_PROFILE } from "./profileDefaults.js";

const STORAGE_KEY = "atsAutofillProfile";

async function ensureProfile() {
  const stored = await chrome.storage.local.get(STORAGE_KEY);
  if (!stored[STORAGE_KEY]) {
    await chrome.storage.local.set({ [STORAGE_KEY]: DEFAULT_PROFILE });
    return DEFAULT_PROFILE;
  }
  return stored[STORAGE_KEY];
}

chrome.runtime.onInstalled.addListener(async () => {
  await ensureProfile();
});

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message?.type === "getProfile") {
    ensureProfile().then((profile) => sendResponse({ profile })).catch((error) => {
      sendResponse({ error: error.message });
    });
    return true;
  }
  if (message?.type === "saveProfile") {
    chrome.storage.local
      .set({ [STORAGE_KEY]: message.profile })
      .then(() => sendResponse({ ok: true }))
      .catch((error) => sendResponse({ error: error.message }));
    return true;
  }
  return undefined;
});
