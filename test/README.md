# Browser Tests

The browser tests use isolated headless Chrome profiles. They validate the
template DOM, preview and Teams export behavior, as well as automatic collapsed
panel loading, extension-owned per-tab state after CRS clears `sessionStorage`,
Scripting/Ticket/Actions customer-code aliases, Ticketcontrole-to-CRS note synchronization,
the long-press tab picker for cross-tab screenshots, and customer-isolated draft
recovery across repeated CRS context switches. A service-worker contract test
covers the tab listing and the activate-capture-restore sequence.

Requirements:

- Google Chrome, available as `google-chrome`
- Python 3 with `pytest` and `websocket-client`

Run all tests from the repository root:

```sh
pytest -q
```

Install missing Python dependencies with:

```sh
python3 -m pip install --user pytest websocket-client
```
