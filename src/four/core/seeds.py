"""Reproducible random streams for experiments and synthetic data."""
import random

import numpy as np


def set_seed(seed: int) -> np.random.Generator:
    """Reset Python and legacy NumPy streams and return a fresh generator."""
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("seed must be an integer between 0 and 2**32 - 1")
    random.seed(seed)
    np.random.seed(seed)
    return np.random.default_rng(seed)
