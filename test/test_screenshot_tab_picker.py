"""Browser-level coverage for the screenshot tab picker in the template UI."""

from __future__ import annotations

import json

from test_screenshot_removal import SCREENSHOT_DATA_URL, DevToolsPage, template_page

PICKER_TABS = [
    {
        'id': 11,
        'title': 'Teams - chat met klant',
        'url': 'https://teams.microsoft.com/l/chat/0/0',
        'windowId': 1,
        'active': False,
        'otherWindow': False,
    },
    {
        'id': 12,
        'title': 'Intranet storingen',
        'url': 'https://intranet.example.nl/storingen?tab=actueel',
        'windowId': 2,
        'active': False,
        'otherWindow': True,
    },
]

UNSAFE_PICKER_TABS = [
    {'id': -5, 'title': 'negatief id', 'url': 'https://teams.microsoft.com', 'windowId': 1},
    {'id': 13, 'title': 42, 'url': 'https://example.com/zonder-titel', 'windowId': 'x'},
    {'id': 14},
    'geen object',
]


def test_tab_picker_renders_open_tabs_and_language_labels(template_page: DevToolsPage) -> None:
    payload = template_page.evaluate(
        f"""
        (() => {{
          const tabs = {json.dumps(PICKER_TABS)};
          const picker = renderCaptureTabPicker(tabs, 'tccScreenshots', null);
          const rows = [...picker.querySelectorAll('.capture-tab-picker-item')];
          const result = {{
            rowCount: rows.length,
            titles: rows.map((row) => row.querySelector('.capture-tab-picker-item-title').textContent),
            hosts: rows.map((row) => row.querySelector('.capture-tab-picker-item-host')?.textContent || ''),
            badges: rows.map((row) => row.querySelector('.capture-tab-picker-item-badge')?.textContent || ''),
            hint: picker.querySelector('.capture-tab-picker-hint').textContent,
            title: picker.querySelector('.capture-tab-picker-title').textContent,
            closeLabel: picker.querySelector('.capture-tab-picker-close').getAttribute('aria-label'),
            inBody: picker.parentElement === document.body
          }};
          closeCaptureTabPicker();
          result.removedAfterClose = document.querySelector('.capture-tab-picker') === null;
          return result;
        }})()
        """
    )

    assert payload['rowCount'] == 2
    assert payload['titles'] == ['Teams - chat met klant', 'Intranet storingen']
    assert payload['hosts'] == ['teams.microsoft.com', 'intranet.example.nl']
    assert payload['badges'] == ['', 'ander venster']
    assert payload['title'] == '📸 Screenshot van welke tab?'
    assert payload['closeLabel'] == 'Sluiten'
    assert payload['inBody'] is True
    assert payload['removedAfterClose'] is True


def test_tab_picker_ignores_unsafe_entries_and_rejects_unknown_target(
    template_page: DevToolsPage,
) -> None:
    payload = template_page.evaluate(
        f"""
        (() => {{
          const picker = renderCaptureTabPicker({json.dumps(UNSAFE_PICKER_TABS)}, 'tccScreenshots', null);
          const rows = [...picker.querySelectorAll('.capture-tab-picker-item')];
          const titles = rows.map((row) => row.querySelector('.capture-tab-picker-item-title').textContent);
          closeCaptureTabPicker();
          const rejected = renderCaptureTabPicker({json.dumps(PICKER_TABS)}, 'onbekendVeld', null);
          return {{ titles, rejectedIsNull: rejected === null, pickerAfterReject: document.querySelector('.capture-tab-picker') !== null }};
        }})()
        """
    )

    # A row without a usable title falls back to the tab URL.
    assert payload['titles'] == ['https://example.com/zonder-titel']
    assert payload['rejectedIsNull'] is True
    assert payload['pickerAfterReject'] is False


def test_capture_tab_messages_resolve_pending_requests(template_page: DevToolsPage) -> None:
    payload = template_page.evaluate(
        f"""
        (() => {{
          const resolved = {{}};
          window.__resolved = resolved;

          pendingCaptureTabListRequest = {{
            requestId: 'req-list-0001',
            timeoutId: 0,
            resolve: (value) => {{ resolved.list = value; }}
          }};
          handleCaptureTabMessage({{
            type: 'template-helper:capture-tab-list',
            requestId: 'req-list-0001',
            tabs: {json.dumps(PICKER_TABS)}
          }});

          pendingCaptureTabRequest = {{
            requestId: 'req-shot-0001',
            targetField: 'tccScreenshots',
            timeoutId: 0,
            resolve: (value) => {{ resolved.shot = value; }}
          }};
          handleCaptureTabMessage({{
            type: 'template-helper:capture-tab-result',
            requestId: 'req-shot-0001',
            imageDataUrl: {json.dumps(SCREENSHOT_DATA_URL)}
          }});

          pendingCaptureTabRequest = {{
            requestId: 'req-shot-0002',
            targetField: 'tccScreenshots',
            timeoutId: 0,
            resolve: (value) => {{ resolved.error = value; }}
          }};
          handleCaptureTabMessage({{
            type: 'template-helper:capture-tab-error',
            requestId: 'req-shot-0002',
            errorCode: 'capture-permission-denied'
          }});

          // Mismatched request ids and malformed payloads must not resolve anything.
          pendingCaptureTabRequest = {{
            requestId: 'req-shot-0003',
            targetField: 'tccScreenshots',
            timeoutId: 0,
            resolve: (value) => {{ resolved.unexpected = value; }}
          }};
          handleCaptureTabMessage({{
            type: 'template-helper:capture-tab-result',
            requestId: 'req-shot-9999',
            imageDataUrl: {json.dumps(SCREENSHOT_DATA_URL)}
          }});
          handleCaptureTabMessage({{
            type: 'template-helper:capture-tab-result',
            requestId: 'req-shot-0003',
            imageDataUrl: 'data:image/jpeg;base64,AAAA'
          }});

          // A failed tab list resolves with the error instead of an empty picker.
          pendingCaptureTabListRequest = {{
            requestId: 'req-list-0002',
            timeoutId: 0,
            resolve: (value) => {{ resolved.listError = value; }}
          }};
          handleCaptureTabMessage({{
            type: 'template-helper:capture-tab-list',
            requestId: 'req-list-0002',
            errorCode: 'capture-failed'
          }});

          return {{
            listTitles: (resolved.list?.tabs || []).map((tab) => tab.title),
            shotOk: resolved.shot?.ok === true,
            shotIsPng: typeof resolved.shot?.imageDataUrl === 'string' &&
              resolved.shot.imageDataUrl.startsWith('data:image/png;base64,'),
            errorCode: resolved.error?.errorCode || '',
            errorOk: resolved.error?.ok === false,
            listErrorOk: resolved.listError?.ok === false,
            listErrorCode: resolved.listError?.errorCode || '',
            unexpected: resolved.unexpected ?? null,
            pendingListCleared: pendingCaptureTabListRequest === null,
            pendingShotStillOpen: pendingCaptureTabRequest?.requestId === 'req-shot-0003'
          }};
        }})()
        """
    )

    assert payload['listTitles'] == ['Teams - chat met klant', 'Intranet storingen']
    assert payload['shotOk'] is True
    assert payload['shotIsPng'] is True
    assert payload['errorOk'] is True
    assert payload['errorCode'] == 'capture-permission-denied'
    assert payload['listErrorOk'] is True
    assert payload['listErrorCode'] == 'capture-failed'
    assert payload['unexpected'] is None
    assert payload['pendingListCleared'] is True
    assert payload['pendingShotStillOpen'] is True


def test_captured_tab_lands_in_the_requested_field(template_page: DevToolsPage) -> None:
    payload = template_page.evaluate(
        f"""
        (async () => {{
          const originalRequest = window.requestCaptureTab;
          const field = document.getElementById('tccScreenshots');
          field.innerHTML = '';
          const buttons = [...document.querySelectorAll('.btn-capture-screenshot')];
          let disabledWhileCapturing = false;

          window.requestCaptureTab = async () => {{
            disabledWhileCapturing = buttons.every((button) => button.disabled);
            return {{ ok: true, imageDataUrl: {json.dumps(SCREENSHOT_DATA_URL)} }};
          }};
          await captureSelectedTab(11, 'tccScreenshots');
          const afterValid = field.querySelectorAll('.screenshot-item').length;

          window.requestCaptureTab = async () => ({{ ok: true, imageDataUrl: 'data:image/jpeg;base64,AAAA' }});
          await captureSelectedTab(12, 'tccScreenshots');
          const afterInvalid = field.querySelectorAll('.screenshot-item').length;

          window.requestCaptureTab = async () => ({{ ok: false, errorCode: 'capture-permission-denied' }});
          await captureSelectedTab(12, 'tccScreenshots');
          const afterError = field.querySelectorAll('.screenshot-item').length;

          window.requestCaptureTab = originalRequest;
          const result = {{
            afterValid,
            afterInvalid,
            afterError,
            disabledWhileCapturing,
            buttonsEnabledAfter: buttons.every((button) => !button.disabled),
            removeButtonsBound: field.querySelectorAll('.screenshot-remove').length
          }};
          field.innerHTML = '';
          return result;
        }})()
        """
    )

    assert payload['afterValid'] == 1
    assert payload['afterInvalid'] == 1
    assert payload['afterError'] == 1
    assert payload['disabledWhileCapturing'] is True
    assert payload['buttonsEnabledAfter'] is True
    assert payload['removeButtonsBound'] > 0


def test_long_press_opens_tab_picker_and_swallows_the_following_click(
    template_page: DevToolsPage,
) -> None:
    payload = template_page.evaluate(
        f"""
        (async () => {{
          const button = document.querySelector('.btn-capture-screenshot[data-screenshot-target="tccScreenshots"]');
          window.requestCaptureTabList = async () => ({{ ok: true, tabs: {json.dumps(PICKER_TABS)} }});
          window.__posted = [];
          const originalPostMessage = window.postMessage.bind(window);
          window.postMessage = (data) => {{ window.__posted.push(data); }};

          // A short click must still reach the normal capture path; in this
          // top-level page that path stops at the "only from CRS" toast.
          const toasts = [];
          const originalToast = window.showStatusToast;
          window.showStatusToast = (message) => {{ toasts.push(message); }};

          button.click();
          const toastsAfterShortClick = toasts.length;

          // Hold well beyond the long-press threshold: the release click of this
          // very press must stay suppressed no matter how long the hold lasts.
          button.dispatchEvent(new PointerEvent('pointerdown', {{ bubbles: true, button: 0, clientX: 5, clientY: 5 }}));
          await new Promise((resolve) => setTimeout(resolve, 2000));
          const pickerOpen = document.querySelector('.capture-tab-picker') !== null;
          const pressMarked = captureTabPressTriggeredPicker === true;

          // Releasing the long press fires a click on the button itself; it must
          // neither close the picker nor start a CRS capture.
          button.click();
          const pickerStillOpenAfterRelease = document.querySelector('.capture-tab-picker') !== null;
          const toastsAfterSuppressedClick = toasts.length;
          const pressCleared = captureTabPressTriggeredPicker === false;

          // After the picker closes, a normal click works again.
          closeCaptureTabPicker();
          button.click();
          const toastsAfterLaterClick = toasts.length;

          window.postMessage = originalPostMessage;
          window.showStatusToast = originalToast;
          const postedTypes = window.__posted.map((message) => message.type);
          return {{
            toastsAfterShortClick,
            pickerOpen,
            pressMarked,
            pickerStillOpenAfterRelease,
            toastsAfterSuppressedClick,
            pressCleared,
            toastsAfterLaterClick,
            postedCaptureRequests: postedTypes.filter((type) => type === 'template-helper:screenshot-request').length
          }};
        }})()
        """
    )

    assert payload['toastsAfterShortClick'] == 1
    assert payload['pickerOpen'] is True
    assert payload['pressMarked'] is True
    assert payload['pickerStillOpenAfterRelease'] is True
    assert payload['toastsAfterSuppressedClick'] == 1
    assert payload['pressCleared'] is True
    assert payload['toastsAfterLaterClick'] == 2
    assert payload['postedCaptureRequests'] == 0
