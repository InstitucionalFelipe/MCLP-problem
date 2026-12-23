"""Pruebas de los algoritmos de validación (fuerza bruta y aleatorio)."""

import numpy as np
import pytest

from mclp.algorithms.brute_force import solve_brute_force
from mclp.algorithms.random_baseline import solve_random
from mclp.evaluation import evaluate
from mclp.generators import UniformInstanceSpec, generate_uniform_instance
from mclp.instance import MCLPInstance


def test_brute_force_finds_known_optimum(toy_instance):
    out = solve_brute_force(toy_instance)
    assert sorted(out.sites.tolist()) == [0, 2]
    assert out.claimed_objective == 330.0
    assert evaluate(toy_instance, out.sites).objective == 330.0


def test_brute_force_p1(toy_instance):
    inst = MCLPInstance(toy_instance.weights, toy_instance.coverage, p=1)
    out = solve_brute_force(inst)
    assert out.sites.tolist() == [1]
    assert out.claimed_objective == 190.0


def test_brute_force_dominates_random_solutions():
    rng = np.random.default_rng(11)
    inst = generate_uniform_instance(UniformInstanceSpec(50, 14, 4, 0.2), rng)
    best = solve_brute_force(inst).claimed_objective
    for _ in range(300):
        value = evaluate(inst, solve_random(inst, rng).sites).objective
        assert value <= best + 1e-9


def test_brute_force_refuses_large_instances():
    inst = MCLPInstance(np.ones(3), np.ones((3, 40), dtype=bool), p=20)
    with pytest.raises(ValueError, match="combinaciones"):
        solve_brute_force(inst)


def test_random_solution_is_feasible_and_reproducible(toy_instance):
    a = solve_random(toy_instance, np.random.default_rng(3)).sites
    b = solve_random(toy_instance, np.random.default_rng(3)).sites
    assert evaluate(toy_instance, a).feasible
    np.testing.assert_array_equal(a, b)
