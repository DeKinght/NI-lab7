"""
Testy funkcjonalne: B) Czarna lista najemców.

WYMAGANIA (dla osoby implementującej):
1. Nowy model w src/models.py:
       class BlacklistEntry(BaseModel):
           name: str      # imię i nazwisko
           reason: str    # powód dodania na listę
   z metodą statyczną from_json_file(file_path) -> list[BlacklistEntry]
   (tak jak Transfer/Bill - plik JSON zawiera LISTĘ obiektów {"name": ..., "reason": ...}).
2. Nowy plik danych data/blacklist.json (lista, może zawierać przykładowe wpisy).
3. Parameters ma nowe pole: blacklist_json_path: str = 'data/blacklist.json'
4. Manager wczytuje listę w load_data() do atrybutu manager.blacklist (list[BlacklistEntry]).
5. manager.is_on_blacklist(name: str) -> bool
       True, gdy osoba o tym imieniu i nazwisku jest na liście.
       Porównanie NIE zależy od wielkości liter ani spacji na początku/końcu
       ("  jan NOWAK " == "Jan Nowak").
6. manager.get_blacklist_reason(name: str) -> str | None
       Powód z listy albo None, gdy osoby nie ma na liście.
7. manager.find_blacklisted_tenants() -> list[str]
       Klucze najemców (np. 'tenant-1') z manager.tenants, którzy są na czarnej liście,
       w kolejności występowania w manager.tenants. Pusta lista, gdy nikogo.
"""
import json
import pytest

from src.manager import Manager
from src.models import Parameters, BlacklistEntry


@pytest.fixture
def manager(tmp_path):
    """Manager z własną czarną listą zapisaną w pliku tymczasowym (niezależnie od data/)."""
    blacklist_file = tmp_path / 'blacklist.json'
    blacklist_file.write_text(json.dumps([
        {"name": "Adam Kowalski", "reason": "Zniszczenie mieszkania"},
        {"name": "Zofia Nieuczciwa", "reason": "Zaległości w opłatach"},
    ]), encoding='utf-8')
    return Manager(Parameters(blacklist_json_path=str(blacklist_file)))


def test_blacklist_model():
    entry = BlacklistEntry(name="Jan Test", reason="Testowy powód")
    assert entry.name == "Jan Test"
    assert entry.reason == "Testowy powód"


def test_default_blacklist_file_loads():
    manager = Manager(Parameters())
    assert Parameters().blacklist_json_path == 'data/blacklist.json'
    assert isinstance(manager.blacklist, list)
    for entry in manager.blacklist:
        assert isinstance(entry, BlacklistEntry)


def test_blacklist_loaded_from_file(manager):
    assert len(manager.blacklist) == 2
    assert manager.blacklist[0].name == "Adam Kowalski"
    assert manager.blacklist[1].reason == "Zaległości w opłatach"


def test_is_on_blacklist(manager):
    assert manager.is_on_blacklist("Adam Kowalski") is True
    assert manager.is_on_blacklist("Zofia Nieuczciwa") is True
    assert manager.is_on_blacklist("Jan Nowak") is False
    assert manager.is_on_blacklist("") is False


def test_is_on_blacklist_ignores_case_and_spaces(manager):
    assert manager.is_on_blacklist("adam kowalski") is True
    assert manager.is_on_blacklist("  ADAM KOWALSKI  ") is True
    assert manager.is_on_blacklist("Adam Kowalsk") is False   # inne nazwisko


def test_blacklist_reason(manager):
    assert manager.get_blacklist_reason("Adam Kowalski") == "Zniszczenie mieszkania"
    assert manager.get_blacklist_reason("zofia nieuczciwa") == "Zaległości w opłatach"
    assert manager.get_blacklist_reason("Jan Nowak") is None


def test_find_blacklisted_tenants(manager):
    # w data/tenants.json: tenant-2 = Adam Kowalski (jest na liście)
    assert manager.find_blacklisted_tenants() == ['tenant-2']

    manager.tenants['tenant-3'].name = 'Zofia Nieuczciwa'
    assert manager.find_blacklisted_tenants() == ['tenant-2', 'tenant-3']

    manager.blacklist = []
    assert manager.find_blacklisted_tenants() == []