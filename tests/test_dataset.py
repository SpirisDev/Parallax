"""Tests for the Dataset class."""

import pytest

from parallax.datasets.dataset import Dataset
from parallax.transforms import Rename, Remove, Derive


def make_ds():
    return Dataset([
        {"id": 1, "name": "alice", "score": 10.0, "group": "a"},
        {"id": 2, "name": "bob", "score": 20.0, "group": "b"},
        {"id": 3, "name": "carol", "score": 30.0, "group": "a"},
    ])


def test_count_first_last():
    ds = make_ds()
    assert ds.count() == 3
    assert ds.first()["id"] == 1
    assert ds.last()["id"] == 3


def test_indexing_and_slice():
    ds = make_ds()
    assert ds[0]["id"] == 1
    assert len(ds[0:2]) == 2


def test_iteration():
    ds = make_ds()
    ids = [r["id"] for r in ds]
    assert ids == [1, 2, 3]


def test_columns_select_pluck():
    ds = make_ds()
    assert "id" in ds.columns()
    sub = ds.select(["id", "name"])
    assert sub.first() == {"id": 1, "name": "alice"}
    assert ds.pluck("score") == [10.0, 20.0, 30.0]


def test_filter_map():
    ds = make_ds()
    filtered = ds.filter(lambda r: r["group"] == "a")
    assert filtered.count() == 2
    mapped = ds.map(lambda r: {**r, "score": r["score"] * 2})
    assert mapped.first()["score"] == 20.0


def test_sort():
    ds = make_ds()
    sorted_ds = ds.sort(key=lambda r: r["score"], reverse=True)
    assert sorted_ds.first()["score"] == 30.0


def test_group_by():
    ds = make_ds()
    groups = ds.group_by(lambda r: r["group"])
    assert set(groups.keys()) == {"a", "b"}
    assert groups["a"].count() == 2


def test_sample():
    ds = make_ds()
    s = ds.sample(2, seed=1)
    assert s.count() == 2


def test_unique_distinct():
    ds = make_ds()
    assert ds.distinct("group") == ["a", "b"] or ds.distinct("group") == ["b", "a"]
    uniq = ds.unique("group")
    assert uniq.count() == 2


def test_concat():
    ds1 = Dataset([{"id": 1}])
    ds2 = Dataset([{"id": 2}])
    combined = ds1.concat(ds2)
    assert combined.count() == 2


def test_statistics():
    ds = make_ds()
    stats = ds.statistics()
    assert "score" in stats
    assert stats["score"]["min"] == 10.0
    assert stats["score"]["max"] == 30.0


def test_copy():
    ds = make_ds()
    c = ds.copy()
    assert c.count() == 3
    c._records[0]["name"] = "changed"
    assert ds.first()["name"] == "alice"


def test_apply_transform():
    ds = make_ds()
    renamed = ds.apply(Rename({"name": "full_name"}))
    assert "full_name" in renamed.first()
    assert "name" not in renamed.first()


def test_empty_dataset():
    ds = Dataset([])
    assert ds.count() == 0
    assert ds.first() is None
    assert ds.statistics() == {}
