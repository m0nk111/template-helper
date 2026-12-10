'use strict';

const CAPTURE_SCREENSHOT_MESSAGE_TYPE = 'template-helper:capture-screenshot';
const LIST_CAPTURE_TABS_MESSAGE_TYPE = 'template-helper:list-capture-tabs';
const CAPTURE_TAB_MESSAGE_TYPE = 'template-helper:capture-tab';
const SIDEBAR_VISIBILITY_MESSAGE_TYPE = 'template-helper:sidebar-visibility';
const GET_TAB_STATE_MESSAGE_TYPE = 'template-helper:get-tab-state';
const SET_TAB_STATE_MESSAGE_TYPE = 'template-helper:set-tab-state';
const CRS_URL_PREFIX = 'https://crs.gw.dfnld.nl/';
const MAX_SCREENSHOT_DATA_URL_LENGTH = 20 * 1024 * 1024;
const MAX_CAPTURE_TAB_TITLE_LENGTH = 120;
const MAX_CAPTURE_TAB_URL_LENGTH = 2048;
const CAPTURE_TAB_LIST_LIMIT = 60;
const CAPTURE_TAB_SETTLE_MS = 400;
const CAPTURE_TAB_MAX_ATTEMPTS = 3;
const CAPTURE_TAB_ATTEMPT_DELAY_MS = 150;
const CAPTURE_TAB_ACTIVATION_SETTLE_MS = 60;
const TAB_STATE_STORAGE_PREFIX = 'template-helper:tab-state:';

let captureTabInFlight = false;

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function isValidDraftId(draftId) {
  return typeof draftId === 'string' && /^[A-Za-z0-9_-]{8,128}$/.test(draftId);
}

function createDraftId() {
  return crypto.randomUUID();
}

function getTabStateStorageKey(tabId) {
  return `${TAB_STATE_STORAGE_PREFIX}${tabId}`;
}

function isValidTabState(tabState) {
  return !!tabState && typeof tabState === 'object' &&
    isValidDraftId(tabState.draftId) && typeof tabState.isOpen === 'boolean';
}

async function getOrCreateTabState(tabId) {
  const storageKey = getTabStateStorageKey(tabId);
  const storedValues = await chrome.storage.session.get(storageKey);
  const storedState = storedValues[storageKey];
  if (isValidTabState(storedState)) return storedState;

  const tabState = { draftId: createDraftId(), isOpen: false };
  await chrome.storage.session.set({ [storageKey]: tabState });
  return tabState;
}

async function setTabOpenState(tabId, isOpen) {
  const storageKey = getTabStateStorageKey(tabId);
  const currentState = await getOrCreateTabState(tabId);
  await chrome.storage.session.set({
    [storageKey]: { ...currentState, isOpen }
  });
}

function isCrsUrl(url) {
  return typeof url === 'string' && url.startsWith(CRS_URL_PREFIX);
}

function isCaptureRequest(message) {
  return !!message && typeof message === 'object' && !Array.isArray(message) &&
    Object.keys(message).length === 1 && message.type === CAPTURE_SCREENSHOT_MESSAGE_TYPE;
}

function isListCaptureTabsRequest(message) {
  return !!message && typeof message === 'object' && !Array.isArray(message) &&
    Object.keys(message).length === 1 && message.type === LIST_CAPTURE_TABS_MESSAGE_TYPE;
}

function isCaptureTabRequest(message) {
  return !!message && typeof message === 'object' && !Array.isArray(message) &&
    Object.keys(message).length === 2 &&
    message.type === CAPTURE_TAB_MESSAGE_TYPE &&
    Number.isInteger(message.tabId) && message.tabId >= 0;
}

function isCapturableTabUrl(url) {
  return typeof url === 'string' && /^(?:https?|file):/i.test(url);
}

function isCapturableTab(tab) {
  return !!tab && Number.isInteger(tab.id) && tab.id >= 0 &&
    Number.isInteger(tab.windowId) && tab.windowId >= 0 &&
    isCapturableTabUrl(tab.url);
}

async function listCaptureTabs(requesterTabId, requesterWindowId) {
  const tabs = await chrome.tabs.query({});
  return tabs
    .filter((tab) => isCapturableTab(tab) && tab.id !== requesterTabId)
    .sort((first, second) => (first.windowId - second.windowId) || (first.index - second.index))
    .slice(0, CAPTURE_TAB_LIST_LIMIT)
    .map((tab) => ({
      id: tab.id,
      title: String(tab.title || tab.url || '').slice(0, MAX_CAPTURE_TAB_TITLE_LENGTH),
      url: String(tab.url || '').slice(0, MAX_CAPTURE_TAB_URL_LENGTH),
      windowId: tab.windowId,
      active: tab.active === true,
      otherWindow: tab.windowId !== requesterWindowId
    }));
}

function captureVisibleTab(windowId) {
  return new Promise((resolve) => {
    chrome.tabs.captureVisibleTab(windowId, { format: 'png' }, (imageDataUrl) => {
      if (chrome.runtime.lastError || typeof imageDataUrl !== 'string') {
        resolve(null);
        return;
      }

      resolve(imageDataUrl);
    });
  });
}

async function setTargetSidebarVisibility(tabId, visible) {
  try {
    await chrome.tabs.sendMessage(
      tabId,
      { type: SIDEBAR_VISIBILITY_MESSAGE_TYPE, visible },
      { frameId: 0 }
    );
  } catch {
    // The target tab has no template sidebar, which is the normal case.
  }
}

async function getActiveTabId(windowId) {
  const [activeTab] = await chrome.tabs.query({ active: true, windowId }).catch(() => []);
  return Number.isInteger(activeTab?.id) ? activeTab.id : null;
}

// Captures the visible area of another tab. captureVisibleTab only reads the
// active tab of a window, so the tab is activated for the shot and the previous
// tab (plus the caller's window focus) is restored afterwards.
async function activateCaptureTab(tabId, windowId) {
  for (let attempt = 0; attempt < CAPTURE_TAB_MAX_ATTEMPTS; attempt += 1) {
    if (attempt > 0) await sleep(CAPTURE_TAB_ATTEMPT_DELAY_MS);
    try {
      await chrome.tabs.update(tabId, { active: true });
    } catch {
      return false;
    }
    if (await getActiveTabId(windowId) === tabId) return true;
  }

  return false;
}

// Grabs one frame and only accepts it when the selected tab stayed active for
// the whole shot. Sampling before and after is not enough: switching away and
// back between the two samples would otherwise let an unrelated page through.
async function captureVerifiedFrame(targetTabId, windowId) {
  const competingActivations = [];
  const trackActivation = (activeInfo) => {
    if (activeInfo.windowId === windowId && activeInfo.tabId !== targetTabId) {
      competingActivations.push(activeInfo.tabId);
    }
  };

  chrome.tabs.onActivated.addListener(trackActivation);
  try {
    if (await getActiveTabId(windowId) !== targetTabId) return null;

    const candidate = await captureVisibleTab(windowId);
    if (typeof candidate !== 'string') return null;

    // Let a queued activation event reach the listener before judging the shot.
    await sleep(CAPTURE_TAB_ACTIVATION_SETTLE_MS);
    if (competingActivations.length > 0) return null;
    if (await getActiveTabId(windowId) !== targetTabId) return null;

    return candidate;
  } finally {
    chrome.tabs.onActivated.removeListener(trackActivation);
  }
}

async function captureTabForTemplate(targetTabId, requesterWindowId) {
  const targetTab = await chrome.tabs.get(targetTabId).catch(() => null);
  if (!isCapturableTab(targetTab)) return { ok: false, errorCode: 'invalid-capture-context' };

  const previousActiveTabId = await getActiveTabId(targetTab.windowId);
  let imageDataUrl = null;

  try {
    await chrome.windows.update(targetTab.windowId, { focused: true }).catch(() => {});
    await setTargetSidebarVisibility(targetTab.id, false);

    // Without a confirmed activation the shot grabs whatever tab happens to be
    // active, so a failed activation aborts instead of capturing the wrong page.
    if (await activateCaptureTab(targetTab.id, targetTab.windowId)) {
      await sleep(CAPTURE_TAB_SETTLE_MS);

      for (let attempt = 0; attempt < CAPTURE_TAB_MAX_ATTEMPTS && !imageDataUrl; attempt += 1) {
        if (attempt > 0) await sleep(CAPTURE_TAB_ATTEMPT_DELAY_MS);
        imageDataUrl = await captureVerifiedFrame(targetTab.id, targetTab.windowId);
      }
    }
  } finally {
    await setTargetSidebarVisibility(targetTab.id, true);
    if (Number.isInteger(previousActiveTabId) && previousActiveTabId !== targetTab.id) {
      await chrome.tabs.update(previousActiveTabId, { active: true }).catch(() => {});
    }
    if (Number.isInteger(requesterWindowId)) {
      await chrome.windows.update(requesterWindowId, { focused: true }).catch(() => {});
    }
  }

  if (typeof imageDataUrl !== 'string' || imageDataUrl.length > MAX_SCREENSHOT_DATA_URL_LENGTH) {
    return { ok: false, errorCode: 'capture-failed' };
  }

  return { ok: true, imageDataUrl };
}

function getCaptureErrorCode() {
  const errorMessage = chrome.runtime.lastError?.message || '';
  return /permission/i.test(errorMessage) ? 'capture-permission-denied' : 'capture-failed';
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message?.type === GET_TAB_STATE_MESSAGE_TYPE || message?.type === SET_TAB_STATE_MESSAGE_TYPE) {
    const tabId = sender.tab?.id;
    if (!Number.isInteger(tabId) || tabId < 0) {
      sendResponse({ ok: false, errorCode: 'invalid-tab-context' });
      return;
    }

    if (message.type === SET_TAB_STATE_MESSAGE_TYPE && typeof message.isOpen !== 'boolean') {
      sendResponse({ ok: false, errorCode: 'invalid-tab-state' });
      return;
    }

    const operation = message.type === GET_TAB_STATE_MESSAGE_TYPE
      ? getOrCreateTabState(tabId).then((tabState) => ({ ok: true, tabState }))
      : setTabOpenState(tabId, message.isOpen).then(() => ({ ok: true }));

    operation
      .then(sendResponse)
      .catch(() => sendResponse({ ok: false, errorCode: 'tab-state-unavailable' }));
    return true;
  }

  if (!isCaptureRequest(message)) return;

  const senderTab = sender.tab;
  if (!senderTab || !senderTab.active || !isCrsUrl(senderTab.url) || typeof senderTab.windowId !== 'number') {
    sendResponse({ ok: false, errorCode: 'invalid-capture-context' });
    return;
  }

  chrome.tabs.captureVisibleTab(senderTab.windowId, { format: 'png' }, (imageDataUrl) => {
    if (chrome.runtime.lastError || typeof imageDataUrl !== 'string' || imageDataUrl.length > MAX_SCREENSHOT_DATA_URL_LENGTH) {
      sendResponse({ ok: false, errorCode: getCaptureErrorCode() });
      return;
    }

    sendResponse({ ok: true, imageDataUrl });
  });

  return true;
});

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  const isListRequest = isListCaptureTabsRequest(message);
  const isTabCaptureRequest = isCaptureTabRequest(message);
  if (!isListRequest && !isTabCaptureRequest) return;

  const senderTabId = sender.tab?.id;
  const senderWindowId = sender.tab?.windowId;
  if (!Number.isInteger(senderTabId) || senderTabId < 0) {
    sendResponse({ ok: false, errorCode: 'invalid-capture-context' });
    return;
  }

  // One capture at a time: two overlapping activations would each grab whatever
  // tab ends up active.
  if (isTabCaptureRequest) {
    if (captureTabInFlight) {
      sendResponse({ ok: false, errorCode: 'capture-in-progress' });
      return;
    }
    captureTabInFlight = true;
  }

  const operation = isListRequest
    ? listCaptureTabs(senderTabId, senderWindowId).then((tabs) => ({ ok: true, tabs }))
    : captureTabForTemplate(message.tabId, senderWindowId);

  // Release the in-flight lock before the response is delivered, otherwise a
  // directly following capture request still sees the previous one.
  const respond = (response) => {
    if (isTabCaptureRequest) captureTabInFlight = false;
    sendResponse(response);
  };

  operation
    .then(respond)
    .catch(() => respond({ ok: false, errorCode: 'capture-failed' }));
  return true;
});

chrome.tabs.onRemoved.addListener((tabId) => {
  if (!Number.isInteger(tabId) || tabId < 0) return;
  chrome.storage.session.remove(getTabStateStorageKey(tabId)).catch(() => {});
});
