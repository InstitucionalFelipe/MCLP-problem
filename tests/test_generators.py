"""Pruebas de reproducibilidad y separación de conjuntos de las instancias sintéticas."""

import numpy as np
import pytest

from mclp.generators import (
    UniformInstanceSpec,
    generate_dataset,
    generate_uniform_instance,
    instance_rng,
)

SPEC = UniformInstanceSpec(n_demand=25, n_sites=10, p=3, radius=0.2, weight_low=5, weight_high=9)


def _fingerprint(inst):
    return (inst.demand_xy.tobytes(), inst.site_xy.tobytes(), inst.weights.tobytes())


def test_same_seed_same_dataset():
    a = generate_dataset(SPEC, 4, "train", base_seed=42)
    b = generate_dataset(SPEC, 4, "train", base_seed=42)
    assert [_fingerprint(x) for x in a] == [_fingerprint(x) for x in b]


def test_different_seed_different_dataset():
    a = generate_dataset(SPEC, 3, "train", base_seed=1)
    b = generate_dataset(SPEC, 3, "train", base_seed=2)
    assert {_fingerprint(x) for x in a}.isdisjoint({_fingerprint(x) for x in b})


def test_splits_do_not_overlap():
    """Sin contaminación: train, val y test no comparten instancias con la misma semilla base."""
    prints = {
        split: {_fingerprint(x) for x in generate_dataset(SPEC, 50, split, base_seed=42)}
        for split in ("train", "val", "test")
    }
    assert prints["train"].isdisjoint(prints["val"])
    assert prints["train"].isdisjoint(prints["test"])
    assert prints["val"].isdisjoint(prints["test"])


def test_single_instance_can_be_regenerated():
    dataset = generate_dataset(SPEC, 6, "val", base_seed=9)
    alone = generate_uniform_instance(SPEC, instance_rng(9, "val", 5), name="val_00005")
    assert _fingerprint(alone) == _fingerprint(dataset[5])
    assert dataset[5].name == "val_00005"


def test_generated_values_respect_spec():
    inst = generate_dataset(SPEC, 1, "test", base_seed=0)[0]
    assert inst.n_demand == 25 and inst.n_sites == 10 and inst.p == 3
    assert np.all((inst.demand_xy >= 0) & (inst.demand_xy < 1))
    assert np.all((inst.weights >= 5) & (inst.weights <= 9))
    assert inst.radius == pytest.approx(0.2)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"n_demand": 0, "n_sites": 5, "p": 1, "radius": 0.1},
        {"n_demand": 5, "n_sites": 5, "p": 6, "radius": 0.1},
        {"n_demand": 5, "n_sites": 5, "p": 1, "radius": -0.1},
        {"n_demand": 5, "n_sites": 5, "p": 1, "radius": 0.1, "weight_low": 9, "weight_high": 1},
    ],
)
def test_invalid_spec(kwargs):
    with pytest.raises(ValueError):
        UniformInstanceSpec(**kwargs)


def test_unknown_split():
    with pytest.raises(ValueError):
        instance_rng(0, "holdout", 0)
