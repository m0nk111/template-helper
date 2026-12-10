"""Contract tests for extension-owned per-tab state in the service worker."""

from __future__ import annotations

import subprocess
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKGROUND_SCRIPT = REPOSITORY_ROOT / 'extension' / 'background.js'

NODE_TAB_STATE_TEST = r"""
const assert = require('assert');
const fs = require('fs');
const vm = require('vm');

const storedValues = {};
const messageListeners = [];
let tabRemovedListener;

global.chrome = {
  runtime: {
    onMessage: {
      addListener(listener) {
        messageListeners.push(listener);
      },
    },
  },
  storage: {
    session: {
      async get(key) {
        return { [key]: storedValues[key] };
      },
      async set(values) {
        Object.assign(storedValues, values);
      },
      async remove(key) {
        delete storedValues[key];
      },
    },
  },
  tabs: {
    captureVisibleTab() {
      throw new Error('Screenshot capture is outside this test.');
    },
    onRemoved: {
      addListener(listener) {
        tabRemovedListener = listener;
      },
    },
  },
};

const backgroundPath = process.argv[1];
vm.runInThisContext(fs.readFileSync(backgroundPath, 'utf8'), {
  filename: backgroundPath,
});

const MESSAGE_TIMEOUT_MS = 5000;
const WATCHDOG_MS = 30000;

function sendMessage(message, tabId) {
  return new Promise((resolve, reject) => {
    // A listener that never answers must fail the test instead of letting Node
    // exit successfully on an empty event loop.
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
        {
          tab: {
            id: tabId,
            active: true,
            url: 'https://crs.gw.dfnld.nl/',
            windowId: 1,
          },
        },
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

const watchdog = setTimeout(() => {
  console.error(`Watchdog: the tab state test did not finish within ${WATCHDOG_MS} ms.`);
  process.exit(1);
}, WATCHDOG_MS);

async function runAssertions() {
  const firstState = await sendMessage(
    { type: 'template-helper:get-tab-state' },
    41,
  );
  assert.strictEqual(firstState.ok, true);
  assert.strictEqual(firstState.tabState.isOpen, false);
  assert.match(firstState.tabState.draftId, /^[A-Za-z0-9_-]{8,128}$/);

  await sendMessage(
    { type: 'template-helper:set-tab-state', isOpen: true },
    41,
  );
  const restoredState = await sendMessage(
    { type: 'template-helper:get-tab-state' },
    41,
  );
  assert.deepStrictEqual(restoredState.tabState, {
    draftId: firstState.tabState.draftId,
    isOpen: true,
  });

  const otherTabState = await sendMessage(
    { type: 'template-helper:get-tab-state' },
    42,
  );
  assert.notStrictEqual(
    otherTabState.tabState.draftId,
    firstState.tabState.draftId,
  );
  assert.strictEqual(otherTabState.tabState.isOpen, false);

  tabRemovedListener(41);
  await Promise.resolve();
  const replacementState = await sendMessage(
    { type: 'template-helper:get-tab-state' },
    41,
  );
  assert.notStrictEqual(
    replacementState.tabState.draftId,
    firstState.tabState.draftId,
  );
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


def test_background_preserves_and_isolates_extension_tab_state() -> None:
    result = subprocess.run(
        ['node', '-e', NODE_TAB_STATE_TEST, str(BACKGROUND_SCRIPT)],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
