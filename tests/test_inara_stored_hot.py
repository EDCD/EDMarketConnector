"""Inara must tolerate journal entries that no longer carry a `Hot` field."""
import importlib
from collections import defaultdict
import sys
from unittest.mock import MagicMock

import pytest

_STUBBED = (
    'tkinter', 'tkinter.ttk', 'killswitch', 'myNotebook', 'plug', 'timeout_session', 'companion',
    'config', 'EDMCLogging', 'monitor', 'ttkHyperlinkLabel', 'l10n', 'plugins.common_coreutils',
)


@pytest.fixture
def inara(monkeypatch):
    """Import plugins.inara with its GUI and app dependencies stubbed out."""
    for name in _STUBBED:
        monkeypatch.setitem(sys.modules, name, MagicMock())
    monkeypatch.delitem(sys.modules, 'plugins.inara', raising=False)
    module = importlib.import_module('plugins.inara')
    module.killswitch.check_killswitch.side_effect = lambda _name, data, _logger: (False, data)
    module.monitor.is_live_galaxy.return_value = True
    module.config.get_int.return_value = 1
    module.credentials = lambda _cmdr: 'apikey'
    module.new_add_event = MagicMock()
    module.this.fleet = None
    module.this.storedmodules = None
    module.this.newuser = False
    module.this.newsession = False
    yield module
    sys.modules.pop('plugins.inara', None)


STATE = {'FID': 'F1', 'Role': None, 'Reputation': {}, 'Engineers': {}, 'ShipID': None,
         'Rank': {}, 'Cargo': {}, 'Credits': 0, 'Loan': 0, 'Statistics': {},
         'Raw': {}, 'Manufactured': {}, 'Encoded': {}}


def _run(inara, entry):
    entry.setdefault('timestamp', '2026-12-12T00:42:11Z')
    return inara.journal_entry('Cmdr', False, 'Sol', 'Abraham Lincoln', entry, defaultdict(lambda: None, STATE))


def _sent(inara, name):
    return [c.args[2] for c in inara.new_add_event.call_args_list if c.args[0] == name]


def test_stored_ships_without_hot(inara):
    entry = {
        'event': 'StoredShips',
        'StarSystem': 'Sol', 'StationName': 'Abraham Lincoln', 'MarketID': 1,
        'ShipsHere': [{'ShipType': 'sidewinder', 'ShipID': 1}],
        'ShipsRemote': [{'ShipType': 'cobramkiii', 'ShipID': 2}],
    }
    assert _run(inara, entry) == ''
    sent = _sent(inara, 'setCommanderShip')
    assert [s['isHot'] for s in sent] == [False, False]


def test_stored_modules_without_hot(inara):
    entry = {
        'event': 'StoredModules',
        'StarSystem': 'Sol', 'StationName': 'Abraham Lincoln', 'MarketID': 1,
        'Items': [{'Name': 'int_engine_size2_class1', 'StorageSlot': 1, 'BuyPrice': 100}],
    }
    assert _run(inara, entry) == ''
    sent = _sent(inara, 'setCommanderStorageModules')
    assert [m['isHot'] for m in sent[0]] == [False]
