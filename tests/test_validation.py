import pytest

from src.manager import Manager
from src.models import Parameters, Transfer


def make_transfer(amount, tenant='tenant-1'):
    return Transfer(amount_pln=amount, date='2025-01-05',
                    settlement_year=2025, settlement_month=1, tenant=tenant)


def make_manager(amounts, min_pln=100.0, max_pln=5000.0):
    manager = Manager(Parameters(min_transfer_pln=min_pln, max_transfer_pln=max_pln))
    manager.transfers = [make_transfer(a) for a in amounts]
    return manager


def test_transfers_inside_limits_are_valid():
    manager = make_manager([500, 1500, 4999])
    assert manager.validate_transfers() == []


def test_transfer_below_minimum_is_reported():
    manager = make_manager([50, 500])
    invalid = manager.validate_transfers()
    assert [t.amount_pln for t in invalid] == [50]


def test_transfer_above_maximum_is_reported():
    manager = make_manager([500, 9000])
    invalid = manager.validate_transfers()
    assert [t.amount_pln for t in invalid] == [9000]


def test_limit_values_are_allowed():
    manager = make_manager([100, 5000])
    assert manager.validate_transfers() == []


def test_all_invalid_transfers_are_returned_in_original_order():
    manager = make_manager([9000, 500, 10, 5000.01])
    invalid = manager.validate_transfers()
    assert [t.amount_pln for t in invalid] == [9000, 10, 5000.01]


def test_validation_does_not_modify_transfers():
    manager = make_manager([50, 500, 9000])
    manager.validate_transfers()
    assert len(manager.transfers) == 3


def test_empty_transfers_list_gives_empty_result():
    manager = make_manager([])
    assert manager.validate_transfers() == []


def test_min_greater_than_max_is_rejected():
    with pytest.raises(ValueError):
        Manager(Parameters(min_transfer_pln=500.0, max_transfer_pln=100.0))