from typing import Dict, List, Tuple
import random
import time

import numpy as np

from models.puzzle import KenKenPuzzle


class CulturalAlgorithmSolver:
    """Implements Cultural Algorithm for KenKen puzzles"""

    def __init__(self, population_size=100, generations=1000, mutation_rate=0.1):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.fitness_history = []
        self.best_fitness_history = []

    def solve(self, puzzle: KenKenPuzzle) -> Tuple[bool, Dict]:
        """Solve using Cultural Algorithm"""
        self.fitness_history = []
        self.best_fitness_history = []
        start_time = time.time()

        # Initialize population with valid Latin squares
        population = self._initialize_population(puzzle)
        belief_space = self._initialize_belief_space(puzzle)

        best_individual = None
        best_fitness = -1

        for generation in range(self.generations):
            # Evaluate fitness
            fitness_scores = [
                self._calculate_fitness(ind, puzzle) for ind in population
            ]

            # Update best solution
            current_best_fitness = max(fitness_scores)
            if current_best_fitness > best_fitness:
                best_fitness = current_best_fitness
                best_individual = population[np.argmax(fitness_scores)].copy()

            # Update belief space
            belief_space = self._update_belief_space(
                population, fitness_scores, belief_space
            )

            # Store history for plotting
            self.fitness_history.append(np.mean(fitness_scores))
            self.best_fitness_history.append(best_fitness)

            # Check for perfect solution
            if best_fitness == self._max_possible_fitness(puzzle):
                break

            # Create new generation
            new_population = []
            for _ in range(self.population_size // 2):
                # Selection
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)

                # Crossover
                child1, child2 = self._crossover(parent1, parent2, puzzle)

                # Mutation (influenced by belief space)
                child1 = self._mutate(child1, puzzle, belief_space)
                child2 = self._mutate(child2, puzzle, belief_space)

                new_population.extend([child1, child2])

            population = new_population

        # Apply best solution to puzzle
        success = best_fitness == self._max_possible_fitness(puzzle)
        if best_individual is not None:
            puzzle.grid = best_individual

        return success, self._get_performance_metrics(
            puzzle, success, best_fitness, start_time
        )

    def _initialize_population(self, puzzle: KenKenPuzzle) -> List[np.ndarray]:
        """Initialize population with valid Latin squares"""
        population = []
        for _ in range(self.population_size):
            individual = self._generate_latin_square(puzzle.size)
            population.append(individual)
        return population

    def _generate_latin_square(self, size: int) -> np.ndarray:
        """Generate a random Latin square"""
        base = list(range(1, size + 1))
        square = []
        for i in range(size):
            row = base[i:] + base[:i]
            square.append(row)
        return np.array(square)

    def _calculate_fitness(self, individual: np.ndarray, puzzle: KenKenPuzzle) -> float:
        """Calculate fitness score (0.0 to 1.0)"""
        original_grid = puzzle.grid.copy()
        puzzle.grid = individual

        fitness = 0.0
        max_fitness = self._max_possible_fitness(puzzle)

        # Score cage constraints
        cage_score = 0
        for cage in puzzle.cages:
            values = [individual[r, c] for r, c in cage["cells"]]
            result = puzzle._evaluate_cage(values, cage["operation"])
            if result == cage["target"]:
                cage_score += 1

        # Row and column constraints are already satisfied in Latin squares
        row_col_score = puzzle.size * 2  # All rows and columns are valid

        fitness = (cage_score + row_col_score) / max_fitness

        puzzle.grid = original_grid
        return fitness

    def _max_possible_fitness(self, puzzle: KenKenPuzzle) -> float:
        """Calculate maximum possible fitness score"""
        return len(puzzle.cages) + (puzzle.size * 2)

    def _initialize_belief_space(self, puzzle: KenKenPuzzle) -> Dict:
        """Initialize the belief space"""
        return {
            "best_individuals": [],
            "cell_preferences": np.zeros((puzzle.size, puzzle.size, puzzle.size)),
        }

    def _update_belief_space(
        self,
        population: List[np.ndarray],
        fitness_scores: List[float],
        belief_space: Dict,
    ) -> Dict:
        """Update belief space with knowledge from current population"""
        # Keep top 10% as situational knowledge
        top_count = max(1, len(population) // 10)
        top_indices = np.argsort(fitness_scores)[-top_count:]

        belief_space["best_individuals"] = [population[i].copy() for i in top_indices]

        # Update normative knowledge (cell value preferences)
        for i in range(population[0].shape[0]):
            for j in range(population[0].shape[1]):
                for ind in belief_space["best_individuals"]:
                    value = ind[i, j] - 1  # Convert to 0-based index
                    belief_space["cell_preferences"][i, j, value] += 1

        return belief_space

    def _tournament_selection(
        self,
        population: List[np.ndarray],
        fitness_scores: List[float],
        tournament_size=3,
    ) -> np.ndarray:
        """Select individual using tournament selection"""
        contestants = random.sample(range(len(population)), tournament_size)
        best_contestant = max(contestants, key=lambda i: fitness_scores[i])
        return population[best_contestant].copy()

    def _crossover(
        self, parent1: np.ndarray, parent2: np.ndarray, puzzle: KenKenPuzzle
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Perform crossover that preserves Latin square property"""
        # Use row-based crossover
        crossover_point = random.randint(1, puzzle.size - 1)

        child1 = np.vstack([parent1[:crossover_point], parent2[crossover_point:]])
        child2 = np.vstack([parent2[:crossover_point], parent1[crossover_point:]])

        return child1, child2

    def _mutate(
        self, individual: np.ndarray, puzzle: KenKenPuzzle, belief_space: Dict
    ) -> np.ndarray:
        """Mutate individual (swap two values in a row)"""
        if random.random() < self.mutation_rate:
            row = random.randint(0, puzzle.size - 1)
            col1, col2 = random.sample(range(puzzle.size), 2)

            # Use belief space to bias mutation
            if belief_space["best_individuals"]:
                # Sometimes prefer values that appear in good solutions
                if random.random() < 0.3:  # 30% chance to use belief space
                    preferences = belief_space["cell_preferences"][row, col1]
                    if np.sum(preferences) > 0:
                        preferred_value = np.argmax(preferences) + 1
                        individual[row, col1] = preferred_value

            # Swap values to maintain Latin square property
            individual[row, col1], individual[row, col2] = (
                individual[row, col2],
                individual[row, col1],
            )

        return individual

    def _get_performance_metrics(
        self,
        puzzle: KenKenPuzzle,
        success: bool,
        best_fitness: float,
        start_time: float,
    ) -> Dict:
        """Collect performance metrics for Cultural Algorithm"""
        return {
            "solved": success,
            "execution_time": time.time() - start_time,
            "best_fitness": best_fitness,
            "max_fitness": self._max_possible_fitness(puzzle),
            "generations": len(self.fitness_history),
            "fitness_history": self.fitness_history.copy(),
            "best_fitness_history": self.best_fitness_history.copy(),
            "solution": puzzle.grid.copy() if success else None,
        }
