"""Algoritmo genético (línea base del paper de ReCovNet).

Parámetros tomados de ReCovNet (Zhong et al., 2024): población 50, 200 generaciones,
probabilidad de cruce 0,4 y de mutación 0,1. **El paper no describe los operadores**,
así que el diseño siguiente es propio (documentado en ``docs/reproduccion-recovnet.md``):

- **Codificación:** conjunto de p sitios distintos (siempre factible).
- **Población inicial:** p sitios al azar por individuo.
- **Aptitud:** demanda cubierta.
- **Selección:** torneo binario.
- **Cruce** (prob. 0,4): el hijo toma p sitios al azar de la unión de los dos padres;
  así hereda sitios de ambos y sigue siendo factible sin reparación. Sin cruce, el hijo
  es copia del primer padre.
- **Mutación** (prob. 0,1 por individuo): reemplaza un sitio por uno no seleccionado.
- **Elitismo:** el mejor individuo pasa intacto a la siguiente generación.
"""

from __future__ import annotations

import numpy as np

from mclp.algorithms import SolverOutput
from mclp.instance import MCLPInstance


def _fitness(cov_csc, w: np.ndarray, sites: np.ndarray) -> float:
    covered = np.asarray(cov_csc[:, sites].sum(axis=1)).ravel() > 0
    return float(w[covered].sum())


def solve_genetic(
    instance: MCLPInstance,
    rng: np.random.Generator,
    population_size: int = 50,
    generations: int = 200,
    crossover_prob: float = 0.4,
    mutation_prob: float = 0.1,
    elitism: int = 1,
) -> SolverOutput:
    """Algoritmo genético con los parámetros de ReCovNet y operadores propios."""
    m, p = instance.n_sites, instance.p
    cov = instance.coverage_csc
    w = instance.weights.astype(float)

    population = [np.sort(rng.choice(m, size=p, replace=False)) for _ in range(population_size)]
    fitness = np.array([_fitness(cov, w, ind) for ind in population])
    history = [float(fitness.max())]

    def tournament() -> np.ndarray:
        a, b = rng.integers(population_size, size=2)
        return population[a] if fitness[a] >= fitness[b] else population[b]

    for _ in range(generations):
        order = np.argsort(-fitness, kind="stable")
        new_pop = [population[i].copy() for i in order[:elitism]]
        while len(new_pop) < population_size:
            parent1, parent2 = tournament(), tournament()
            if rng.random() < crossover_prob:
                union = np.union1d(parent1, parent2)
                child = rng.choice(union, size=p, replace=False)
            else:
                child = parent1.copy()
            if rng.random() < mutation_prob and p < m:
                outside = np.setdiff1d(np.arange(m), child, assume_unique=True)
                child[rng.integers(p)] = rng.choice(outside)
            new_pop.append(np.sort(child))
        population = new_pop
        fitness = np.array([_fitness(cov, w, ind) for ind in population])
        history.append(float(fitness.max()))

    best = int(np.argmax(fitness))
    return SolverOutput(
        sites=population[best].astype(np.int64),
        claimed_objective=float(fitness[best]),
        info={"best_by_generation": history},
    )
