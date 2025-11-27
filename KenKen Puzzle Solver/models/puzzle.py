import numpy as np
import random
from typing import List, Tuple, Dict, Optional

class KenKenPuzzle:
    """Represents a KenKen puzzle with grid and cage constraints"""
    
    def __init__(self, size: int):
        self.size = size
        self.grid = np.zeros((size, size), dtype=int)
        self.cages = []
        self.solution = None
    
    def add_cage(self, cells: List[Tuple[int, int]], operation: str, target: int):
        """Add a cage to the puzzle"""
        self.cages.append({
            'cells': cells,
            'operation': operation,
            'target': target
        })
    
    def is_valid_number(self, row: int, col: int, num: int) -> bool:
        """Check if a number can be placed at (row, col)"""
        # Check row and column uniqueness
        if num in self.grid[row, :] or num in self.grid[:, col]:
            return False
        
        # Temporarily place the number to check cage constraints
        original_value = self.grid[row, col]
        self.grid[row, col] = num
        
        # Check all cages that contain this cell
        valid = self._check_cage_constraints(row, col)
        
        # Restore original value
        self.grid[row, col] = original_value
        
        return valid
    
    def _check_cage_constraints(self, row: int, col: int) -> bool:
        """Check cage constraints for cages containing (row, col)"""
        for cage in self.cages:
            if (row, col) in cage['cells']:
                if not self._is_cage_valid(cage):
                    return False
        return True
    
    def _is_cage_valid(self, cage: Dict) -> bool:
        """Check if a cage satisfies its constraints"""
        cells = cage['cells']
        operation = cage['operation']
        target = cage['target']
        
        # Get values in cage (ignore zeros - empty cells)
        values = [self.grid[r, c] for r, c in cells if self.grid[r, c] != 0]
        
        if not values:  # All cells empty
            return True
        
        if len(values) < len(cells):  # Cage not fully filled
            return self._is_partial_cage_valid(values, operation, target)
        
        # Cage fully filled - check exact match
        return self._evaluate_cage(values, operation) == target
    
    def _is_partial_cage_valid(self, values: List[int], operation: str, target: int) -> bool:
        """Check if partially filled cage could still be valid"""
        if operation == '+':
            return sum(values) <= target
        elif operation == '×':
            product = 1
            for v in values:
                product *= v
            return product <= target
        elif operation == '-':
            return len(values) <= 2  # Subtraction only works with 2 cells
        elif operation == '÷':
            return len(values) <= 2  # Division only works with 2 cells
        return True
    
    def _evaluate_cage(self, values: List[int], operation: str) -> int:
        """Evaluate a fully filled cage"""
        if operation == '+':
            return sum(values)
        elif operation == '×':
            product = 1
            for v in values:
                product *= v
            return product
        elif operation == '-':
            return abs(values[0] - values[1])
        elif operation == '÷':
            a, b = values[0], values[1]
            big, small = max(a, b), min(a, b)
            return big // small if small != 0 else 0
        return 0
    
    def is_complete(self) -> bool:
        """Check if puzzle is completely and correctly filled"""
        # Check all cells filled
        if 0 in self.grid:
            return False
        
        # Check all cages
        for cage in self.cages:
            if not self._is_cage_valid(cage):
                return False
        
        return True

    def __str__(self):
        """String representation of the puzzle"""
        return f"KenKen {self.size}x{self.size} with {len(self.cages)} cages"

class KenKenGenerator:
    """Generates random KenKen puzzles that are guaranteed to be solvable"""
    
    @staticmethod
    def generate_puzzle(size: int = 4) -> KenKenPuzzle:
        """Generate a random KenKen puzzle of given size"""
        puzzle = KenKenPuzzle(size)
        
        # First, create a solved Latin square (valid base grid)
        solved_grid = KenKenGenerator._generate_latin_square(size)
        
        # Then divide into random cages and determine operations
        cages = KenKenGenerator._generate_cages(size, solved_grid)
        
        # Add cages to puzzle
        for cage_cells, operation, target in cages:
            puzzle.add_cage(cage_cells, operation, target)
        
        # Store the solution for verification
        puzzle.solution = solved_grid
        
        # Clear the grid (start with empty puzzle for solving)
        puzzle.grid = np.zeros((size, size), dtype=int)
        
        return puzzle
    
    @staticmethod
    def _generate_latin_square(size: int) -> np.ndarray:
        """Generate a solved Latin square"""
        base = list(range(1, size + 1))
        square = []
        for i in range(size):
            # Create each row by shifting the base
            row = base[i:] + base[:i]
            square.append(row)
        return np.array(square)
    
    @staticmethod
    def _generate_cages(size: int, solved_grid: np.ndarray) -> List[Tuple[List[Tuple[int, int]], str, int]]:
        """Generate connected cages for the puzzle"""
        unassigned = {(i, j) for i in range(size) for j in range(size)}
        cages = []
        
        while unassigned:
            start_cell = random.choice(tuple(unassigned))
            unassigned.remove(start_cell)
            cage_cells = [start_cell]
            possible_size = min(4, len(unassigned) + 1)
            cage_size = random.randint(1, possible_size)
            
            while len(cage_cells) < cage_size:
                neighbors = []
                for cell in cage_cells:
                    for adj in KenKenGenerator._adjacent_cells(cell, size):
                        if adj in unassigned and adj not in cage_cells and adj not in neighbors:
                            neighbors.append(adj)
                if not neighbors:
                    break
                
                next_cell = random.choice(neighbors)
                unassigned.remove(next_cell)
                cage_cells.append(next_cell)
            
            cage_cells.sort()
            operation = KenKenGenerator._choose_operation(cage_cells, solved_grid)
            target = KenKenGenerator._calculate_cage_target(cage_cells, operation, solved_grid)
            cages.append((cage_cells, operation, target))
        
        return cages
    
    @staticmethod
    def _choose_operation(cage_cells: List[Tuple[int, int]], solved_grid: np.ndarray) -> str:
        """Choose a cage operation appropriate for the given cell values"""
        values = [solved_grid[r, c] for r, c in cage_cells]
        if len(cage_cells) == 1:
            return ''
        
        if len(cage_cells) == 2:
            ops = ['+', '×']
            if values[0] != values[1]:
                ops.append('-')
            big, small = max(values), min(values)
            if big % small == 0:
                ops.append('÷')
            return random.choice(ops)
        
        return random.choice(['+', '×'])
    
    @staticmethod
    def _adjacent_cells(cell: Tuple[int, int], size: int) -> List[Tuple[int, int]]:
        """Return orthogonally adjacent cells that remain on the board"""
        r, c = cell
        neighbors = []
        if r > 0:
            neighbors.append((r - 1, c))
        if r < size - 1:
            neighbors.append((r + 1, c))
        if c > 0:
            neighbors.append((r, c - 1))
        if c < size - 1:
            neighbors.append((r, c + 1))
        return neighbors
    
    @staticmethod
    def _calculate_cage_target(cells: List[Tuple[int, int]], operation: str, solved_grid: np.ndarray) -> int:
        """Calculate the target value for a cage based on the solved grid"""
        values = [solved_grid[r, c] for r, c in cells]
        
        if operation == '' or not operation:
            return values[0]
        if operation == '+':
            return sum(values)
        elif operation == '×':
            product = 1
            for v in values:
                product *= v
            return product
        elif operation == '-':
            # For subtraction, use the absolute difference of the two values
            return abs(values[0] - values[1])
        elif operation == '÷':
            # For division, use the result of dividing larger by smaller
            a, b = values[0], values[1]
            return max(a // b, b // a) if min(a, b) != 0 else 0
        return 0
    
    @staticmethod
    def generate_multiple_puzzles(count: int, size: int = 4) -> List[KenKenPuzzle]:
        """Generate multiple random puzzles"""
        puzzles = []
        for i in range(count):
            puzzle = KenKenGenerator.generate_puzzle(size)
            puzzles.append(puzzle)
        return puzzles

# Example usage and testing
if __name__ == "__main__":
    # Test the generator
    print("Testing KenKen Generator...")
    generator = KenKenGenerator()
    
    # Generate a random puzzle
    puzzle = KenKenGenerator.generate_puzzle(4)
    
    print(f"Generated {puzzle}")
    print(f"Number of cages: {len(puzzle.cages)}")
    print("Cages:")
    for i, cage in enumerate(puzzle.cages):
        print(f"  Cage {i}: cells={cage['cells']}, operation='{cage['operation']}', target={cage['target']}")
    
    print(f"Solution grid:\n{puzzle.solution}")