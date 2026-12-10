"""Contract tests for cross-tab screenshot capture in the service worker."""

from __future__ import annotations

import subprocess
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKGROUND_SCRIPT = REPOSITORY_ROOT / 'extension' / 'background.js'

NODE_TAB_CAPTURE_TEST = r"""
const assert = require('assert');
const fs = require('fs');
const vm = require('vm');

const events = [];
const messageListeners = [];
let capturedWindowId = null;
let captureCalls = 0;
let switchAwayDuringCapture = false;
let switchAwayAndBackDuringCapture = false;
const failActivationFor = new Set();
const activationListeners = [];

const tabs = [
  { id: 7, index: 0, windowId: 1, active: true, title: 'CRS', url: 'https://crs.gw.dfnld.nl/ticket' },
  { id: 8, index: 1, windowId: 1, active: false, title: 'Teams', url: 'https://teams.microsoft.com/l/chat' },
  { id: 9, index: 0, windowId: 2, active: true, title: 'Intranet', url: 'https://intranet.example/nl' },
  { id: 10, index: 2, windowId: 1, active: false, title: 'Instellingen', url: 'chrome://settings' },
  { id: 11, index: 3, windowId: 1, active: false, title: 'Zonder url', url: undefined },
];

global.chrome = {
  runtime: {
    onMessage: {
      addListener(listener) {
        messageListeners.push(listener);
      },
    },
    lastError: undefined,
  },
  storage: {
    session: {
      async get() {
        return {};
      },
      async set() {},
      async remove() {},
    },
  },
  tabs: {
    async query(queryInfo) {
      return tabs.filter((tab) => {
        if (queryInfo.active === true && tab.active !== true) return false;
        if (Number.isInteger(queryInfo.windowId) && tab.windowId !== queryInfo.windowId) return false;
        return true;
      });
    },
    async get(tabId) {
      const tab = tabs.find((entry) => entry.id === tabId);
      if (!tab) throw new Error('No tab with id ' + tabId);
      return tab;
    },
    async update(tabId, updateProperties) {
      events.push(['update', tabId, updateProperties]);
      if (failActivationFor.has(tabId)) throw new Error('Activation rejected.');
      const tab = tabs.find((entry) => entry.id === tabId);
      if (!tab) throw new Error('No tab with id ' + tabId);
      if (updateProperties.active === true) {
        tabs.forEach((entry) => {
          if (entry.windowId === tab.windowId) entry.active = entry.id === tabId;
        });
      }
      return tab;
    },
    async sendMessage(tabId, message) {
      events.push(['sendMessage', tabId, message]);
      if (tabId !== 7) throw new Error('Could not establish connection.');
      return undefined;
    },
    captureVisibleTab(windowId, options, callback) {
      captureCalls += 1;
      capturedWindowId = windowId;
      events.push(['captureVisibleTab', windowId]);
      if (switchAwayDuringCapture) {
        // Simulate the user switching tabs while the frame is being grabbed.
        tabs.forEach((entry) => {
          if (entry.windowId === windowId) entry.active = entry.id !== 8;
        });
      }
      if (switchAwayAndBackDuringCapture) {
        // Switch away and back inside the same shot: the start and end state are
        // identical, so only the activation events reveal the detour.
        tabs.forEach((entry) => {
          if (entry.windowId === windowId) entry.active = entry.id === 7;
        });
        activationListeners.slice().forEach((listener) => listener({ tabId: 7, windowId }));
        tabs.forEach((entry) => {
          if (entry.windowId === windowId) entry.active = entry.id === 8;
        });
        activationListeners.slice().forEach((listener) => listener({ tabId: 8, windowId }));
      }
      callback('data:image/png;base64,AAAA');
    },
    onActivated: {
      addListener(listener) {
        activationListeners.push(listener);
      },
      removeListener(listener) {
        const index = activationListeners.indexOf(listener);
        if (index >= 0) activationListeners.splice(index, 1);
      },
    },
    onRemoved: {
      addListener() {},
    },
  },
  windows: {
    async update(windowId, updateProperties) {
      events.push(['windows.update', windowId, updateProperties]);
      return { id: windowId };
    },
  },
};

vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'), {
  filename: process.argv[1],
});

const MESSAGE_TIMEOUT_MS = 5000;
const WATCHDOG_MS = 30000;

function sendMessage(message, senderTabId) {
  return new Promise((resolve, reject) => {
    // A handler that keeps the channel open but never answers would otherwise
    // resolve nothing, letting Node exit successfully on an empty event loop.
    const timeoutId = setTimeout(
      () => reject(new Error(`No response for ${message.type} within ${MESSAGE_TIMEOUT_MS} ms.`)),
      MESSAGE_TIMEOUT_MS,
    );
    const finish = (response) => {
      clearTimeout(timeoutId);
      resolve(response);
    };

    let keepsChannelOpen = false;
    for (const listener of messageListeners) {
      const result = listener(
        message,
        { tab: { id: senderTabId, windowId: 1, url: 'https://crs.gw.dfnld.nl/ticket' } },
        finish,
      );
      if (result === true) keepsChannelOpen = true;
    }
    if (keepsChannelOpen !== true) {
      clearTimeout(timeoutId);
      reject(new Error('The asynchronous response channel was not kept open.'));
    }
  });
}

// Keeps the process alive until the assertions finish and fails loudly if they
// never do; without this a hung handler looks like a passing test.
const watchdog = setTimeout(() => {
  console.error(`Watchdog: the capture test did not finish within ${WATCHDOG_MS} ms.`);
  process.exit(1);
}, WATCHDOG_MS);

async function runAssertions() {
  const list = await sendMessage({ type: 'template-helper:list-capture-tabs' }, 7);
  assert.strictEqual(list.ok, true);
  assert.deepStrictEqual(list.tabs.map((tab) => tab.id), [8, 9]);
  assert.strictEqual(list.tabs.find((tab) => tab.id === 8).otherWindow, false);
  assert.strictEqual(list.tabs.find((tab) => tab.id === 9).otherWindow, true);

  const rejectedSettings = await sendMessage(
    { type: 'template-helper:capture-tab', tabId: 10 },
    7,
  );
  assert.deepStrictEqual(rejectedSettings, { ok: false, errorCode: 'invalid-capture-context' });
  assert.strictEqual(captureCalls, 0);

  // Same window as the requesting sidebar: the host tab must become active again.
  const sameWindowCapture = await sendMessage(
    { type: 'template-helper:capture-tab', tabId: 8 },
    7,
  );
  assert.strictEqual(sameWindowCapture.ok, true);
  assert.match(sameWindowCapture.imageDataUrl, /^data:image\/png;base64,/);
  assert.strictEqual(capturedWindowId, 1);
  const sameWindowActivations = events
    .filter((event) => event[0] === 'update' && event[2].active === true)
    .map((event) => event[1]);
  assert.deepStrictEqual(sameWindowActivations, [8, 7]);
  const visibility = events
    .filter((event) => event[0] === 'sendMessage' && event[2].type === 'template-helper:sidebar-visibility')
    .map((event) => event[2].visible);
  assert.deepStrictEqual(visibility, [false, true], 'the target sidebar is hidden only during the shot');

  events.length = 0;
  // Another window: no tab switch back inside it, but the caller's window regains focus.
  const otherWindowCapture = await sendMessage(
    { type: 'template-helper:capture-tab', tabId: 9 },
    7,
  );
  assert.strictEqual(otherWindowCapture.ok, true);
  assert.strictEqual(capturedWindowId, 2);
  const focusCalls = events
    .filter((event) => event[0] === 'windows.update' && event[2].focused === true)
    .map((event) => event[1]);
  assert.deepStrictEqual(focusCalls, [2, 1]);
  assert.deepStrictEqual(tabs.find((tab) => tab.id === 9).active, true);

  const unknownTab = await sendMessage(
    { type: 'template-helper:capture-tab', tabId: 99 },
    7,
  );
  assert.deepStrictEqual(unknownTab, { ok: false, errorCode: 'invalid-capture-context' });

  // A tab switch during the capture must never send the wrong page to the draft.
  switchAwayDuringCapture = true;
  const interrupted = await sendMessage(
    { type: 'template-helper:capture-tab', tabId: 8 },
    7,
  );
  switchAwayDuringCapture = false;
  assert.deepStrictEqual(interrupted, { ok: false, errorCode: 'capture-failed' });

  // Switching away and back again must not pass the before/after sampling.
  switchAwayAndBackDuringCapture = true;
  const detour = await sendMessage(
    { type: 'template-helper:capture-tab', tabId: 8 },
    7,
  );
  switchAwayAndBackDuringCapture = false;
  assert.deepStrictEqual(detour, { ok: false, errorCode: 'capture-failed' });
  assert.strictEqual(
    activationListeners.length,
    0,
    'the activation listener must not leak between captures',
  );

  // A rejected activation aborts before any pixel is grabbed.
  failActivationFor.add(8);
  captureCalls = 0;
  const blocked = await sendMessage(
    { type: 'template-helper:capture-tab', tabId: 8 },
    7,
  );
  failActivationFor.delete(8);
  assert.deepStrictEqual(blocked, { ok: false, errorCode: 'capture-failed' });
  assert.strictEqual(captureCalls, 0, 'a failed activation must not capture anything');

  // Overlapping requests are serialized: only one activation/capture pair runs.
  const firstCapture = sendMessage({ type: 'template-helper:capture-tab', tabId: 8 }, 7);
  const overlapping = await sendMessage(
    { type: 'template-helper:capture-tab', tabId: 8 },
    7,
  );
  assert.deepStrictEqual(overlapping, { ok: false, errorCode: 'capture-in-progress' });
  assert.strictEqual((await firstCapture).ok, true);
}

runAssertions().then(
  () => clearTimeout(watchdog),
  (error) => {
    clearTimeout(watchdog);
    console.error(error);
    process.exitCode = 1;
  },
);
"""


def test_background_lists_capturable_tabs_and_restores_focus() -> None:
    result = subprocess.run(
        ['node', '-e', NODE_TAB_CAPTURE_TEST, str(BACKGROUND_SCRIPT)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
