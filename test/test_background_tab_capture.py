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
      callback('data:image/png;base64,AAAA');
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

function sendMessage(message, senderTabId) {
  return new Promise((resolve, reject) => {
    let keepsChannelOpen = false;
    for (const listener of messageListeners) {
      const result = listener(
        message,
        { tab: { id: senderTabId, windowId: 1, url: 'https://crs.gw.dfnld.nl/ticket' } },
        resolve,
      );
      if (result === true) keepsChannelOpen = true;
    }
    if (keepsChannelOpen !== true) {
      reject(new Error('The asynchronous response channel was not kept open.'));
    }
  });
}

(async () => {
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
})();
"""


def test_background_lists_capturable_tabs_and_restores_focus() -> None:
    result = subprocess.run(
        ['node', '-e', NODE_TAB_CAPTURE_TEST, str(BACKGROUND_SCRIPT)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
