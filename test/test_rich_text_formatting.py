"""Browser-level coverage for rich-text tables and screenshots."""

from __future__ import annotations

import json

from test_screenshot_removal import SCREENSHOT_DATA_URL, DevToolsPage, template_page


RICH_TEXT_FIELD_IDS = (
    'klantvraag',
    'vastloper',
    'uitkomst',
    'antwoord',
    'bron',
    'vervolgstap',
    'tccNotitie',
    'tccScreenshots',
    'tccNogControleren',
    'tccAanvullen',
)

SAFE_TABLE_HTML = (
    '<table style="border-collapse: collapse; border-spacing: 8px; table-layout: fixed; background-color: #f4f6f8">'
    '<colgroup><col span="1" style="width: 52px; color: #005a9e"></colgroup>'
    '<thead><tr><th style="border: 1px solid #606060; padding: 4px">Vraag</th>'
    '<th style="border: 1px solid #606060; padding: 4px">Antwoord</th></tr></thead>'
    '<tbody><tr><td rowspan="2" style="text-align: left">Internet</td>'
    '<td style="color: #005a9e; background-color: #ffbf47; border: 1px solid #606060; padding: 4px; text-decoration: underline #005a9e">Geen signaal</td></tr>'
    '<tr><td colspan="1">Controleer verbinding</td></tr></tbody></table>'
)

WIDE_TABLE_HTML = (
    '<table style="width: 1200px; border-collapse: collapse"><thead><tr>'
    + ''.join(
        f'<th style="border: 1px solid #606060; padding: 4px">Kolom {column}</th>'
        for column in range(1, 13)
    )
    + '</tr></thead><tbody><tr>'
    + ''.join(
        f'<td style="border: 1px solid #606060; padding: 4px">Waarde {column}</td>'
        for column in range(1, 13)
    )
    + '</tr></tbody></table>'
)


def test_all_rich_text_fields_preserve_table_layout_and_strip_pasted_colors(
    template_page: DevToolsPage,
) -> None:
    result = template_page.evaluate(
        f"""
        (() => {{
          const fieldIds = {json.dumps(RICH_TEXT_FIELD_IDS)};
          const tableHtml = {json.dumps(SAFE_TABLE_HTML)};
          const fieldModes = {{
            klantvraag: ['va', 'vraag'],
            vastloper: ['va', 'vraag'],
            uitkomst: ['va', 'vraag'],
            antwoord: ['va', 'antwoord'],
            bron: ['va', 'antwoord'],
            vervolgstap: ['va', 'antwoord'],
            tccNotitie: ['tcc', 'vraag'],
            tccScreenshots: ['tcc', 'vraag'],
            tccNogControleren: ['tcc', 'antwoord'],
            tccAanvullen: ['tcc', 'antwoord'],
          }};
          const results = {{}};

          for (const fieldId of fieldIds) {{
            const [domain, template] = fieldModes[fieldId];
            setDomainMode(domain, false);
            setTemplateMode(template, false);
            const field = document.getElementById(fieldId);
            field.innerHTML = '';
            field.focus();
            const selection = window.getSelection();
            const range = document.createRange();
            range.selectNodeContents(field);
            range.collapse(false);
            selection.removeAllRanges();
            selection.addRange(range);

            const clipboardData = new DataTransfer();
            clipboardData.setData('text/html',
              tableHtml + '<script>window.__pasteXss = true;</script>' +
              '<a href="javascript:alert(1)" onclick="window.__pasteXss = true">Unsafe</a>' +
              '<a href="https://example.test/review">External review</a>' +
              '<a href="mailto:moderator@example.test">E-mail moderator</a>' +
              '<span style="color: #005a9e; background-color: #ffbf47">Tekst zonder opmaak</span>' +
              '<strong>Vet zonder opmaak</strong><em>Cursief zonder opmaak</em>' +
              '<img src="https://example.test/unsafe.png" onerror="window.__pasteXss = true">'
            );
            clipboardData.setData('text/plain', 'Internet Geen signaal Controleer verbinding');
            field.dispatchEvent(new ClipboardEvent('paste', {{
              bubbles: true,
              cancelable: true,
              clipboardData,
            }}));

            const table = field.querySelector('table');
            const firstCell = field.querySelector('td');
            const coloredCell = firstCell?.nextElementSibling;
            const sanitized = sanitizeDraftHTML(
              tableHtml + '<span style="color: #005a9e; background-color: #ffbf47">Tekst zonder opmaak</span>'
            );
            const sanitizedTemplate = document.createElement('template');
            sanitizedTemplate.innerHTML = sanitized;
            const sanitizedCell = sanitizedTemplate.content.querySelector('td:nth-child(2)');
            const sanitizedCol = sanitizedTemplate.content.querySelector('col');
            results[fieldId] = {{
              tableCount: field.querySelectorAll('table').length,
              headerCount: field.querySelectorAll('th').length,
              cellCount: field.querySelectorAll('td').length,
              rowSpan: firstCell?.getAttribute('rowspan') || '',
              hasCollapsedBorders: table ? getComputedStyle(table).borderCollapse === 'collapse' : false,
              hasFixedLayout: table?.style.tableLayout === 'fixed',
              hasColWidth: sanitizedCol?.style.width === '52px',
              hasTableBackground: table?.style.backgroundColor !== '',
              hasCellColor: coloredCell?.style.color !== '',
              hasCellBackground: coloredCell?.style.backgroundColor !== '',
              hasCellBorder: coloredCell?.style.borderTopStyle === 'solid' && coloredCell?.style.borderTopWidth === '1px',
              hasPastedColor: field.innerHTML.includes('#005a9e') || field.innerHTML.includes('#ffbf47'),
              hasPastedInlineFormatting: field.querySelector('strong, em') !== null,
              hasSafeLinkUrl: field.innerText.includes('https://example.test/review'),
              hasLinkLabel: field.innerText.includes('External review'),
              hasUnsafeLinkUrl: field.innerText.includes('javascript:alert(1)') ||
                field.innerText.includes('mailto:moderator@example.test'),
              hasSanitizedCellBorder: sanitizedCell?.style.borderStyle === 'solid' && sanitizedCell?.style.borderWidth === '1px',
              hasSanitizedCellPadding: sanitizedCell?.style.padding === '4px',
              hasSanitizedColor: /color/.test(sanitizedCell?.getAttribute('style') || '') || /color/.test(sanitizedCol?.getAttribute('style') || ''),
              hasSanitizedDecorationLine: sanitizedCell?.style.textDecorationLine === 'underline',
              hasSanitizedDecorationColor: sanitizedCell?.style.textDecorationColor !== '',
              hasSanitizedTextStyle: sanitized.includes('<span style='),
              scripts: field.querySelectorAll('script').length,
              activeLinks: field.querySelectorAll('a[href]').length,
              externalImages: field.querySelectorAll('img[src^="https:"]').length,
              eventAttributes: [...field.querySelectorAll('*')].some((node) =>
                [...node.attributes].some((attribute) => attribute.name.startsWith('on'))
              ),
            }};
          }}

          return results;
        }})()
        """
    )

    for field_id, field_result in result.items():
        assert field_result == {
            'tableCount': 1,
            'headerCount': 2,
            'cellCount': 3,
            'rowSpan': '2',
            'hasCollapsedBorders': True,
            'hasFixedLayout': True,
            'hasColWidth': True,
            'hasTableBackground': False,
            'hasCellColor': False,
            'hasCellBackground': False,
            'hasCellBorder': True,
            'hasPastedColor': False,
            'hasPastedInlineFormatting': True,
            'hasSafeLinkUrl': True,
            'hasLinkLabel': False,
            'hasUnsafeLinkUrl': False,
            'hasSanitizedCellBorder': True,
            'hasSanitizedCellPadding': True,
            'hasSanitizedColor': False,
            'hasSanitizedDecorationLine': True,
            'hasSanitizedDecorationColor': False,
            'hasSanitizedTextStyle': False,
            'scripts': 0,
            'activeLinks': 0,
            'externalImages': 1,
            'eventAttributes': False,
        }, field_id


def test_wide_preview_table_scrolls_without_overflowing_the_preview_or_export(
    template_page: DevToolsPage,
) -> None:
    result = template_page.evaluate(
        f"""
        (() => {{
          setDomainMode('va', false);
          setTemplateMode('antwoord', false);
          const field = document.getElementById('antwoord');
          field.innerHTML = {json.dumps(WIDE_TABLE_HTML)};

          const exported = buildMessageHTML();
          updatePreview();

          const preview = document.getElementById('preview');
          const tableContainer = preview.querySelector('.preview-table-container');
          const table = tableContainer?.querySelector('table');

          return {{
            preview: {{
              tableContainers: preview.querySelectorAll('.preview-table-container').length,
              overflowX: tableContainer ? getComputedStyle(tableContainer).overflowX : '',
              isScrollable: tableContainer
                ? tableContainer.scrollWidth > tableContainer.clientWidth
                : false,
              previewOverflows: preview.scrollWidth > preview.clientWidth,
              pageOverflows: document.documentElement.scrollWidth > document.documentElement.clientWidth,
              tableWidth: table ? Math.round(table.getBoundingClientRect().width) : 0,
              containerWidth: tableContainer?.clientWidth || 0,
            }},
            export: {{
              hasTable: exported.includes('<table'),
              headerCount: (exported.match(/<th(?:\\s|>)/g) || []).length,
              hasPreviewWrapper: exported.includes('preview-table-container'),
            }},
          }};
        }})()
        """
    )

    assert result['preview']['tableContainers'] == 1
    assert result['preview']['overflowX'] == 'auto'
    assert result['preview']['isScrollable'] is True
    assert result['preview']['previewOverflows'] is False
    assert result['preview']['pageOverflows'] is False
    assert result['preview']['tableWidth'] > result['preview']['containerWidth']
    assert result['export'] == {
        'hasTable': True,
        'headerCount': 12,
        'hasPreviewWrapper': False,
    }


def test_all_rich_text_fields_have_screenshot_buttons_and_clean_separators(
    template_page: DevToolsPage,
) -> None:
    result = template_page.evaluate(
        f"""
        (() => {{
          const fieldIds = {json.dumps(RICH_TEXT_FIELD_IDS)};
          const dataUrl = {json.dumps(SCREENSHOT_DATA_URL)};
          const results = {{}};

          for (const fieldId of fieldIds) {{
            const field = document.getElementById(fieldId);
            const button = field.closest('.form-group')
              ?.querySelector(`[data-screenshot-target="${{fieldId}}"]`);
            field.innerHTML = 'Voorafgaande inhoud<br>';
            const appended = appendScreenshotToField(fieldId, dataUrl);
            const afterAppend = {{
              screenshotCount: field.querySelectorAll('.screenshot-item').length,
              brCount: field.querySelectorAll('br').length,
              firstNode: field.firstChild?.nodeName || '',
              lastNode: field.lastChild?.nodeName || '',
            }};
            field.querySelector('.screenshot-remove')?.click();

            results[fieldId] = {{
              hasButton: button?.classList.contains('btn-capture-screenshot') || false,
              appended,
              afterAppend,
              afterRemove: {{
                html: field.innerHTML,
                brCount: field.querySelectorAll('br').length,
                screenshotCount: field.querySelectorAll('.screenshot-item').length,
              }},
            }};
          }}

          return {{
            targetFields: screenshotTargetFields,
            results,
          }};
        }})()
        """
    )

    assert set(result['targetFields']) == set(RICH_TEXT_FIELD_IDS)
    assert len(result['targetFields']) == len(RICH_TEXT_FIELD_IDS)

    for field_id, field_result in result['results'].items():
        assert field_result == {
            'hasButton': True,
            'appended': True,
            'afterAppend': {
                'screenshotCount': 1,
                'brCount': 1,
                'firstNode': '#text',
                'lastNode': 'SPAN',
            },
            'afterRemove': {
                'html': 'Voorafgaande inhoud<br>',
                'brCount': 1,
                'screenshotCount': 0,
            },
        }, field_id


def test_screenshot_separators_remain_single_and_exported_tables_keep_layout(
    template_page: DevToolsPage,
) -> None:
    result = template_page.evaluate(
        f"""
        (() => {{
          setDomainMode('va', false);
          setTemplateMode('antwoord', false);
          const field = document.getElementById('antwoord');
          const dataUrl = {json.dumps(SCREENSHOT_DATA_URL)};
          field.innerHTML = {json.dumps(SAFE_TABLE_HTML)};
          appendScreenshotToField('antwoord', dataUrl);
          appendScreenshotToField('antwoord', dataUrl);

          const exported = buildMessageHTML();
          document.querySelectorAll('#antwoord .screenshot-remove')[0].click();

          return {{
            afterFirstRemoval: {{
              screenshotCount: field.querySelectorAll('.screenshot-item').length,
              brCount: field.querySelectorAll('br').length,
              firstNode: field.firstChild?.nodeName || '',
              lastNode: field.lastChild?.nodeName || '',
            }},
            exported: {{
              tableCount: (exported.match(/<table/g) || []).length,
              hasBackground: exported.includes('background-color: rgb(244, 246, 248);'),
              hasCellColor: exported.includes('color: rgb(0, 90, 158);'),
              hasCellBorder: exported.includes('border-style: solid;') && exported.includes('border-width: 1px;'),
              hasScreenshot: exported.includes(dataUrl),
              hasScreenshotControl: exported.includes('screenshot-remove'),
              hasSeparatorMetadata: exported.includes('data-screenshot-separator'),
            }},
          }};
        }})()
        """
    )

    assert result['afterFirstRemoval'] == {
        'screenshotCount': 1,
        'brCount': 1,
        'firstNode': 'TABLE',
        'lastNode': 'SPAN',
    }
    assert result['exported'] == {
        'tableCount': 1,
        'hasBackground': False,
        'hasCellColor': False,
        'hasCellBorder': True,
        'hasScreenshot': True,
        'hasScreenshotControl': False,
        'hasSeparatorMetadata': False,
    }


def test_pasted_screenshot_controls_are_bound_for_removal(
    template_page: DevToolsPage,
) -> None:
    result = template_page.evaluate(
        f"""
        (() => {{
          setDomainMode('va', false);
          setTemplateMode('antwoord', false);
          const field = document.getElementById('antwoord');
          field.innerHTML = '';
          field.focus();
          const selection = window.getSelection();
          const range = document.createRange();
          range.selectNodeContents(field);
          range.collapse(false);
          selection.removeAllRanges();
          selection.addRange(range);

          const clipboardData = new DataTransfer();
          clipboardData.setData('text/html',
            '<span class="screenshot-item" contenteditable="false" onclick="window.__pasteXss = true">' +
            '<img src="{SCREENSHOT_DATA_URL}" alt="Screenshot">' +
            '<button class="screenshot-remove" type="button" onmouseover="window.__pasteXss = true">×</button>' +
            '</span>'
          );
          clipboardData.setData('text/plain', 'Screenshot');
          field.dispatchEvent(new ClipboardEvent('paste', {{
            bubbles: true,
            cancelable: true,
            clipboardData,
          }}));

          const removeButton = field.querySelector('.screenshot-remove');
          const beforeRemoval = field.querySelectorAll('.screenshot-item').length;
          const eventAttributesBeforeRemoval = [...field.querySelectorAll('*')].some((node) =>
            [...node.attributes].some((attribute) => attribute.name.startsWith('on'))
          );
          removeButton?.click();

          return {{
            removeButtons: field.querySelectorAll('.screenshot-remove').length,
            beforeRemoval,
            afterRemoval: field.querySelectorAll('.screenshot-item').length,
            eventAttributesBeforeRemoval,
          }};
        }})()
        """
    )

    assert result == {
        'removeButtons': 0,
        'beforeRemoval': 1,
        'afterRemoval': 0,
        'eventAttributesBeforeRemoval': False,
    }


def test_pasted_content_keeps_formatting_and_images_and_only_drops_color(
    template_page: DevToolsPage,
) -> None:
    jpeg_data_url = (
        'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkS'
        'Ew8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAAAA'
        'AAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q=='
    )

    result = template_page.evaluate(
        f"""
        (() => {{
          setDomainMode('va', false);
          setTemplateMode('antwoord', false);
          const field = document.getElementById('antwoord');
          field.innerHTML = '';
          field.focus();
          const selection = window.getSelection();
          const range = document.createRange();
          range.selectNodeContents(field);
          range.collapse(false);
          selection.removeAllRanges();
          selection.addRange(range);

          const clipboardData = new DataTransfer();
          clipboardData.setData('text/html',
            '<div style="color: #ff0000; background-color: #ffff00; font-family: Segoe UI; font-size: 13px">' +
            '<b>Vet</b> <i>Cursief</i> <u>Onderstreept</u>' +
            '<img src="{SCREENSHOT_DATA_URL}" alt="png" onerror="window.__pasteXss = true">' +
            '<img src="{jpeg_data_url}" alt="jpg">' +
            '<img src="https://example.test/shot.png" width="400" height="220">' +
            '<img src="blob:https://crs.gw.dfnld.nl/abc123" alt="blob">' +
            '<img src="data:text/html,<script>alert(1)</script>">' +
            '<a href="https://example.test/review">External review</a>' +
            '<a href="javascript:alert(1)">Unsafe</a>' +
            '<table style="border-collapse: collapse; background-color: #f4f6f8">' +
            '<tr><td style="padding: 4px; border: 1px solid #606060; color: #005a9e">Cel</td></tr></table>' +
            '</div>'
          );
          clipboardData.setData('text/plain', 'Vet Cursief Onderstreept');
          field.dispatchEvent(new ClipboardEvent('paste', {{
            bubbles: true,
            cancelable: true,
            clipboardData,
          }}));

          updatePreview();
          const exported = buildMessageHTML();
          const cell = field.querySelector('td');
          const imageSources = [...field.querySelectorAll('img')].map((node) => node.getAttribute('src') || '');
          const probe = document.createElement('div');
          probe.innerHTML = sanitizeDraftHTML(
            '<table><tr><td style="padding: 4px; border: 1px solid #606060; color: #005a9e; ' +
            'background-color: #ffbf47; text-decoration: underline #005a9e">Cel</td></tr></table>'
          );
          const probeCell = probe.querySelector('td');
          const listProbe = document.createElement('div');
          listProbe.innerHTML = sanitizeDraftHTML(
            '<ol start="3"><li>Een</li><li>Twee</li></ol><ol reversed><li>Drie</li></ol>'
          );
          const plainList = listProbe.querySelector('ol:not([reversed])');
          const reversedList = listProbe.querySelector('ol[reversed]');

          return {{
            images: imageSources.length,
            hasPngImage: imageSources.some((source) => source.startsWith('data:image/png;base64,')),
            hasJpegImage: imageSources.some((source) => source.startsWith('data:image/jpeg;base64,')),
            hasRemoteImage: imageSources.includes('https://example.test/shot.png'),
            hasBlobImage: imageSources.some((source) => source.startsWith('blob:')),
            hasMarkupImage: imageSources.some((source) => source.startsWith('data:text/html')),
            imageWidth: field.querySelector('img[src="https://example.test/shot.png"]')?.getAttribute('width') || '',
            boldTags: field.querySelectorAll('b').length,
            italicTags: field.querySelectorAll('i').length,
            underlineTags: field.querySelectorAll('u').length,
            hasColor: /color/i.test(field.innerHTML),
            hasOnerror: [...field.querySelectorAll('*')].some((node) => node.hasAttribute('onerror')),
            hasEventAttributes: [...field.querySelectorAll('*')].some((node) =>
              [...node.attributes].some((attribute) => attribute.name.startsWith('on'))
            ),
            activeLinks: field.querySelectorAll('a[href]').length,
            hasSafeLinkUrl: field.innerText.includes('https://example.test/review'),
            hasUnsafeLinkScheme: field.innerText.includes('javascript:alert(1)'),
            cellBorderStyle: cell?.style.borderStyle || '',
            cellBorderWidth: cell?.style.borderWidth || '',
            cellColor: cell?.style.color || '',
            tableBackground: field.querySelector('table')?.style.backgroundColor || '',
            sanitizedPadding: probeCell?.style.padding || '',
            sanitizedBorderStyle: probeCell?.style.borderStyle || '',
            sanitizedBorderWidth: probeCell?.style.borderWidth || '',
            sanitizedDecorationLine: probeCell?.style.textDecorationLine || '',
            sanitizedColor: probeCell?.style.color || '',
            sanitizedBackground: probeCell?.style.backgroundColor || '',
            sanitizedHasColor: /color/i.test(probeCell?.getAttribute('style') || ''),
            plainListStart: plainList?.getAttribute('start') || '',
            plainListReversed: plainList?.hasAttribute('reversed') || false,
            reversedListCount: listProbe.querySelectorAll('ol[reversed]').length,
            previewImages: document.getElementById('preview').querySelectorAll('img').length,
            exportedImages: (exported.match(/<img/g) || []).length,
            exportedBold: (exported.match(/<b>/g) || []).length,
            exportedHasColor: /color/i.test(exported),
          }};
        }})()
        """
    )

    assert result == {
        'images': 3,
        'hasPngImage': True,
        'hasJpegImage': True,
        'hasRemoteImage': True,
        'hasBlobImage': False,
        'hasMarkupImage': False,
        'imageWidth': '400',
        'boldTags': 1,
        'italicTags': 1,
        'underlineTags': 1,
        'hasColor': False,
        'hasOnerror': False,
        'hasEventAttributes': False,
        'activeLinks': 0,
        'hasSafeLinkUrl': True,
        'hasUnsafeLinkScheme': False,
        'cellBorderStyle': 'solid',
        'cellBorderWidth': '1px',
        'cellColor': '',
        'tableBackground': '',
        'sanitizedPadding': '4px',
        'sanitizedBorderStyle': 'solid',
        'sanitizedBorderWidth': '1px',
        'sanitizedDecorationLine': 'underline',
        'sanitizedColor': '',
        'sanitizedBackground': '',
        'sanitizedHasColor': False,
        'plainListStart': '3',
        'plainListReversed': False,
        'reversedListCount': 1,
        'previewImages': 3,
        'exportedImages': 3,
        'exportedBold': 2,
        'exportedHasColor': False,
    }
