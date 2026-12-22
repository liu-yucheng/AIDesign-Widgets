"""Random value helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import random


def rand_bool() -> bool:
    """Produce a random boolean value with equal probability for both values.

    Returns:
        bool: Random boolean value.
    """
    result = bool(random.randint(0, 1))
    return result
