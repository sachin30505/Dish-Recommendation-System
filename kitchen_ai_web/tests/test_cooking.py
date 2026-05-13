import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.cooking_service import check_availability


def test_check_availability_returns_boolean():
    enough, result, missing = check_availability(1, 1, 2)
    assert isinstance(enough, bool)


def test_required_quantity_logic():
    enough, result, missing = check_availability(1, 1, 2)

    # Ensure result exists
    assert len(result) > 0

    # required value should equal quantity_per_person * people
    required = result[0]["required"]

    # since people = 2, required should be divisible by 2
    assert required % 2 == 0


def test_missing_structure():
    enough, result, missing = check_availability(1, 1, 2)
    assert isinstance(missing, list)