"""Pruebas de MILP, Greedy, Lazy Greedy, búsqueda local y genético."""

import numpy as np
import pytest

from mclp.algorithms.brute_force import solve_brute_force
from mclp.algorithms.genetic import solve_genetic
from mclp.algorithms.greedy import solve_greedy, solve_lazy_greedy
from mclp.algorithms.local_search import solve_swap_local_search
from mclp.algorithms.milp import solve_milp
from mclp.evaluation import evaluate
from mclp.generators import UniformInstanceSpec, generate_dataset
from mclp.instance import MCLPInstance

SMALL = generate_dataset(UniformInstanceSpec(40, 12, 3, 0.2), 12, "test", base_seed=5)
MEDIUM = generate_dataset(UniformInstanceSpec(150, 60, 8, 0.12), 8, "test", base_seed=6)


# ---------------------------------------------------------------- MILP


def test_milp_toy_optimum(toy_instance):
    out = solve_milp(toy_instance)
    assert out.is_optimal
    assert sorted(out.sites.tolist()) == [0, 2]
    assert evaluate(toy_instance, out.sites).objective == 330.0
    assert out.info["upper_bound"] == pytest.approx(330.0)


@pytest.mark.parametrize("inst", SMALL, ids=lambda i: i.name)
def test_milp_matches_brute_force(inst):
    milp = solve_milp(inst)
    brute = solve_brute_force(inst)
    assert milp.is_optimal
    assert evaluate(inst, milp.sites).feasible
    assert evaluate(inst, milp.sites).objective == pytest.approx(brute.claimed_objective)


def test_milp_binary_y_same_value():
    inst = SMALL[0]
    a = evaluate(inst, solve_milp(inst).sites).objective
    b = evaluate(inst, solve_milp(inst, binary_y=True).sites).objective
    assert a == pytest.approx(b)


# ---------------------------------------------------------------- Greedy


def test_greedy_toy_takes_the_myopic_path(toy_instance):
    """En la instancia de juguete el greedy abre primero el sitio 1 y queda en 290 (óptimo 330)."""
    out = solve_greedy(toy_instance)
    assert out.info["order"] == [1, 0]
    assert evaluate(toy_instance, out.sites).objective == 290.0


@pytest.mark.parametrize("inst", SMALL + MEDIUM, ids=lambda i: i.name)
def test_lazy_greedy_identical_to_greedy(inst):
    g, lg = solve_greedy(inst), solve_lazy_greedy(inst)
    assert g.info["order"] == lg.info["order"]
    assert g.claimed_objective == pytest.approx(lg.claimed_objective)


@pytest.mark.parametrize("inst", SMALL, ids=lambda i: i.name)
def test_greedy_approximation_guarantee(inst):
    opt = solve_brute_force(inst).claimed_objective
    value = evaluate(inst, solve_greedy(inst).sites).objective
    assert value >= (1 - 1 / np.e) * opt - 1e-9


def test_greedy_claimed_value_is_correct():
    for inst in MEDIUM:
        out = solve_greedy(inst)
        assert out.claimed_objective == pytest.approx(evaluate(inst, out.sites).objective)


def test_greedy_fills_p_sites_even_with_zero_gain():
    inst = MCLPInstance(np.array([5.0]), np.array([[True, False, False, False]]), p=3)
    for solver in (solve_greedy, solve_lazy_greedy):
        out = solver(inst)
        assert evaluate(inst, out.sites).feasible
        assert out.sites.tolist() == [0, 1, 2]


# ---------------------------------------------------------------- Búsqueda local


def test_local_search_escapes_greedy_trap(toy_instance):
    out = solve_swap_local_search(toy_instance)
    assert sorted(out.sites.tolist()) == [0, 2]
    assert out.claimed_objective == 330.0


@pytest.mark.parametrize("inst", SMALL + MEDIUM, ids=lambda i: i.name)
def test_local_search_never_worse_and_feasible(inst):
    start = solve_greedy(inst)
    out = solve_swap_local_search(inst, initial_sites=start.sites)
    ev = evaluate(inst, out.sites)
    assert ev.feasible
    assert ev.objective >= evaluate(inst, start.sites).objective - 1e-9
    assert out.claimed_objective == pytest.approx(ev.objective)


@pytest.mark.parametrize("inst", SMALL[:4], ids=lambda i: i.name)
def test_local_search_returns_local_optimum(inst):
    """Ningún intercambio de un sitio mejora la solución entregada (verificado por enumeración)."""
    out = solve_swap_local_search(inst)
    value = evaluate(inst, out.sites).objective
    current = set(out.sites.tolist())
    for j in current:
        for k in set(range(inst.n_sites)) - current:
            neighbor = sorted((current - {j}) | {k})
            assert evaluate(inst, neighbor).objective <= value + 1e-9


def test_local_search_rejects_bad_start(toy_instance):
    with pytest.raises(ValueError):
        solve_swap_local_search(toy_instance, initial_sites=np.array([0, 0]))


# ---------------------------------------------------------------- Genético


def test_genetic_feasible_reproducible_and_bounded():
    inst = SMALL[1]
    opt = solve_brute_force(inst).claimed_objective
    a = solve_genetic(inst, np.random.default_rng(1), generations=30)
    b = solve_genetic(inst, np.random.default_rng(1), generations=30)
    np.testing.assert_array_equal(a.sites, b.sites)
    ev = evaluate(inst, a.sites)
    assert ev.feasible and ev.objective <= opt + 1e-9
    assert a.claimed_objective == pytest.approx(ev.objective)


def test_genetic_elitism_never_loses_best():
    history = solve_genetic(MEDIUM[0], np.random.default_rng(2), generations=40).info[
        "best_by_generation"
    ]
    assert all(b >= a - 1e-9 for a, b in zip(history, history[1:], strict=False))
