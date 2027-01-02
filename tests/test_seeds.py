import random

import numpy as np
import pytest

from four.core.seeds import set_seed


def test_reproducibility():
    python_state = random.getstate()
    numpy_state = np.random.get_state()

    def sample(seed):
        rng = set_seed(seed)
        return random.random(), np.random.random(), rng.random(5).tolist()

    try:
        assert sample(42) == sample(42)
        assert sample(42) != sample(43)
    finally:
        random.setstate(python_state)
        np.random.set_state(numpy_state)


@pytest.mark.parametrize("seed", [-1, 2**32, True, 1.5])
def test_invalid_seed(seed):
    with pytest.raises(ValueError):
        set_seed(seed)
