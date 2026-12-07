"""Stub unpickler for Phase 1 result pickles.

The pickles reference v37_4.Agent, observer.Observer and jax arrays. None of
those classes feed the primary metric, so they can be stubbed.
"""
from __future__ import annotations

import pickle
from pathlib import Path


class Stub:
    def __init__(self, *a, **k):
        pass

    def __setstate__(self, s):
        if isinstance(s, dict):
            self.__dict__.update(s)
        else:
            self.__dict__["_state"] = s


def _recon(*a):
    fun, args, arr_state, aval = a
    arr = fun(*args)
    arr.__setstate__(arr_state)
    return arr


class U(pickle.Unpickler):
    def find_class(self, m, n):
        if m == "jax._src.array" and n == "_reconstruct_array":
            return _recon
        try:
            return super().find_class(m, n)
        except Exception:
            return type(n, (Stub,), {})


def load_pickle(path):
    with open(path, "rb") as f:
        return U(f).load()
