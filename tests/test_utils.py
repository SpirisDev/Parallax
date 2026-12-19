"""Tests for utility modules."""

import pytest

from parallax.utils.random import RandomContext
from parallax.utils.identifiers import generate_uuid, generate_ulid


def test_random_context_determinism():
    c1 = RandomContext(seed=5)
    c2 = RandomContext(seed=5)
    assert [c1.random() for _ in range(10)] == [c2.random() for _ in range(10)]


def test_random_context_independent():
    c1 = RandomContext(seed=5)
    c2 = RandomContext(seed=6)
    assert [c1.random() for _ in range(10)] != [c2.random() for _ in range(10)]


def test_random_context_methods():
    c = RandomContext(seed=1)
    assert 0.0 <= c.uniform(0, 1) <= 1
    assert 0 <= c.integer(1, 10) <= 10
    assert c.choice(["a", "b"]) in ["a", "b"]
    assert isinstance(c.boolean(), bool)
    assert len(c.random_digits(5)) == 5
    assert len(c.random_string(10)) == 10
    assert len(c.random_hex(8)) == 8


def test_random_context_distribution():
    c = RandomContext(seed=1)
    v = c.distribution("uniform", 0, 1)
    assert 0 <= v <= 1


def test_generate_uuid():
    u1 = generate_uuid(4)
    u2 = generate_uuid(4)
    assert u1 != u2
    assert len(u1) == 36


def test_generate_uuid_deterministic_ctx():
    c = RandomContext(seed=1)
    u1 = generate_uuid(4, ctx=c)
    c2 = RandomContext(seed=1)
    u2 = generate_uuid(4, ctx=c2)
    assert u1 == u2


def test_generate_ulid():
    u1 = generate_ulid()
    u2 = generate_ulid()
    assert len(u1) == 26
