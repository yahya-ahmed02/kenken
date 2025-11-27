import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from solvers.kenken_solver import KenKenSolver
from utils.performance import PerformanceAnalyzer

class KenKenGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("KenKen Puzzle Solver")
        self.root.geometry("800x600")
        
        self.solver = KenKenSolver()
        self.current_puzzle = None
        self.size_var = tk.IntVar(value=4)
        self.displayed_solution_algorithm = None
        self.cell_text_ids = []
        self.cell_size = 0
        self.puzzle_canvas = None
        self.fitness_canvas = None
        self.fitness_canvas_widget = None
        self.comparison_canvas = None
        self.comparison_canvas_widget = None
        
        self.setup_gui()
    
    def setup_gui(self):
        """Create the GUI layout"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="KenKen Puzzle Solver", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Control buttons
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=1, column=0, columnspan=3, pady=10)
        
        ttk.Label(control_frame, text="Size:").pack(side=tk.LEFT, padx=(0, 5))
        size_selector = ttk.Spinbox(
            control_frame, from_=3, to=8, textvariable=self.size_var, width=4
        )
        size_selector.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(control_frame, text="Generate New Puzzle", 
                  command=self.generate_puzzle).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Solve with Backtracking", 
                  command=self.solve_backtracking).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Solve with Cultural Algorithm", 
                  command=self.solve_cultural).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Compare Both", 
                  command=self.compare_algorithms).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Show Known Solution", 
                  command=self.show_known_solution).pack(side=tk.LEFT, padx=5)
        
        # Puzzle info
        self.info_label = ttk.Label(main_frame, text="Click 'Generate New Puzzle' to start", 
                                   font=("Arial", 10))
        self.info_label.grid(row=2, column=0, columnspan=3, pady=5)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Puzzle tab
        puzzle_frame = ttk.Frame(notebook, padding="10")
        notebook.add(puzzle_frame, text="Puzzle")
        
        # Solutions tab
        solutions_frame = ttk.Frame(notebook, padding="10")
        notebook.add(solutions_frame, text="Solutions")
        
        # Results tab
        results_frame = ttk.Frame(notebook, padding="10")
        notebook.add(results_frame, text="Results")
        
        # Initialize display areas
        self.setup_puzzle_display(puzzle_frame)
        self.setup_solutions_display(solutions_frame)
        self.setup_results_display(results_frame)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
    
    def setup_puzzle_display(self, parent):
        """Setup puzzle grid display"""
        ttk.Label(parent, text="Current Puzzle:", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        
        # Canvas for puzzle grid
        board_container = ttk.Frame(parent)
        board_container.pack(pady=10, fill=tk.BOTH, expand=True)
        self.puzzle_canvas = tk.Canvas(
            board_container,
            bg="white",
            highlightthickness=0,
            width=480,
            height=480,
        )
        self.puzzle_canvas.pack(expand=True)
        
        # Info note
        ttk.Label(
            parent,
            text="Targets/operators appear in the top-left of each cage.",
            font=("Arial", 9),
        ).pack(anchor=tk.W)
    
    def setup_solutions_display(self, parent):
        """Setup solutions display"""
        # Backtracking solution
        ttk.Label(parent, text="Backtracking Solution:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W)
        self.bt_solution_text = tk.Text(parent, height=6, width=28, font=("Courier", 10))
        self.bt_solution_text.grid(row=1, column=0, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Cultural Algorithm solution
        ttk.Label(parent, text="Cultural Algorithm Solution:", font=("Arial", 10, "bold")).grid(row=0, column=1, sticky=tk.W)
        self.ca_solution_text = tk.Text(parent, height=6, width=28, font=("Courier", 10))
        self.ca_solution_text.grid(row=1, column=1, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Known solution
        ttk.Label(parent, text="Known Solution (Generator):", font=("Arial", 10, "bold")).grid(row=0, column=2, sticky=tk.W)
        self.generator_solution_text = tk.Text(parent, height=6, width=28, font=("Courier", 10))
        self.generator_solution_text.grid(row=1, column=2, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid
        for col in range(3):
            parent.columnconfigure(col, weight=1)
        parent.rowconfigure(1, weight=1)
    
    def setup_results_display(self, parent):
        """Setup results display"""
        # Text area container
        text_frame = ttk.Frame(parent)
        text_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Results text area
        self.results_text = tk.Text(text_frame, height=12, width=70, font=("Courier", 9))
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Scrollbar for results
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.results_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_text.configure(yscrollcommand=scrollbar.set)
        
        # Plot containers
        self.results_plot_frame = ttk.Frame(parent)
        self.results_plot_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=(0, 10))
        
        self.fitness_plot_container = ttk.LabelFrame(self.results_plot_frame, text="Fitness Progression")
        self.fitness_plot_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.comparison_plot_container = ttk.LabelFrame(self.results_plot_frame, text="Algorithm Comparison")
        self.comparison_plot_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.clear_plots()
    
    def generate_puzzle(self):
        """Generate a new random puzzle"""
        try:
            size = max(3, min(8, int(self.size_var.get())))
            self.size_var.set(size)
            self.solver.generate_random_puzzle(size)
            self.current_puzzle = self.solver.puzzle
            self.display_puzzle()
            self.clear_solutions()
            self.clear_plots()
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(
                tk.END, f"New {size}x{size} puzzle generated! Click solve buttons to start."
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate puzzle: {str(e)}")
    
    def display_puzzle(self):
        """Display the current puzzle"""
        if not self.current_puzzle or not self.puzzle_canvas:
            return
        
        size = self.current_puzzle.size
        cage_annotations = self._build_cage_annotations(self.current_puzzle)
        cage_map = self._build_cage_map(self.current_puzzle)
        
        max_board_size = 520
        self.cell_size = max(35, min(90, max_board_size // size))
        board_size = self.cell_size * size
        
        self.puzzle_canvas.config(width=board_size, height=board_size)
        self.puzzle_canvas.delete("all")
        self.cell_text_ids = [[None for _ in range(size)] for _ in range(size)]
        
        annotation_font = ("Arial", max(8, self.cell_size // 4), "bold")
        value_font = ("Arial", max(14, self.cell_size // 2), "bold")
        
        for i in range(size):
            for j in range(size):
                x0 = j * self.cell_size
                y0 = i * self.cell_size
                x1 = x0 + self.cell_size
                y1 = y0 + self.cell_size
                
                # Base cell
                self.puzzle_canvas.create_rectangle(
                    x0, y0, x1, y1, fill="white", outline="#d0d0d0", width=1
                )
                
                # Cage annotation
                annotation = cage_annotations.get((i, j))
                if annotation:
                    self.puzzle_canvas.create_text(
                        x0 + 4,
                        y0 + 8,
                        text=annotation,
                        font=annotation_font,
                        anchor="nw",
                        fill="#000000",
                    )
                
                # Placeholder for solution value
                text_id = self.puzzle_canvas.create_text(
                    (x0 + x1) / 2,
                    (y0 + y1) / 2 + 5,
                    text="",
                    font=value_font,
                    fill="#111111",
                )
                self.cell_text_ids[i][j] = text_id
        
        self._draw_cage_borders(cage_map)
        self.info_label.config(text=f"Generated {size}x{size} puzzle with {len(self.current_puzzle.cages)} cages")
    
    def _build_cage_annotations(self, puzzle):
        """Create mapping of cage anchor cells to annotation text"""
        annotations = {}
        if not puzzle:
            return annotations
        
        for cage in puzzle.cages:
            target = cage.get('target', '')
            operation = cage.get('operation', '')
            label = f"{target}{operation}" if operation else str(target)
            anchor_cell = min(cage['cells'], key=lambda cell: (cell[0], cell[1]))
            annotations[anchor_cell] = label
        
        return annotations
    
    def _build_cage_map(self, puzzle):
        """Map each cell to its cage index"""
        cage_map = {}
        if not puzzle:
            return cage_map
        
        for idx, cage in enumerate(puzzle.cages):
            for cell in cage['cells']:
                cage_map[cell] = idx
        return cage_map
    
    def clear_solutions(self):
        """Clear solution displays"""
        self.displayed_solution_algorithm = None
        self.bt_solution_text.delete(1.0, tk.END)
        self.bt_solution_text.insert(tk.END, "Not solved yet")
        self.ca_solution_text.delete(1.0, tk.END)
        self.ca_solution_text.insert(tk.END, "Not solved yet")
        self.generator_solution_text.delete(1.0, tk.END)
        self.generator_solution_text.insert(tk.END, "Click 'Show Known Solution'")
    
    def update_grid_with_solution(self, grid):
        """Update the puzzle grid display with numbers"""
        if not self.cell_text_ids or not self.puzzle_canvas:
            return
        for i, row in enumerate(grid):
            for j, value in enumerate(row):
                if (
                    i < len(self.cell_text_ids)
                    and j < len(self.cell_text_ids[i])
                    and self.cell_text_ids[i][j] is not None
                ):
                    self.puzzle_canvas.itemconfigure(self.cell_text_ids[i][j], text=str(value))
    
    def _draw_cage_borders(self, cage_map):
        """Add thick borders around cages"""
        if not self.puzzle_canvas or not self.current_puzzle:
            return
        
        size = self.current_puzzle.size
        width = 4
        for i in range(size):
            for j in range(size):
                cage_id = cage_map.get((i, j))
                if cage_id is None:
                    continue
                
                x0 = j * self.cell_size
                y0 = i * self.cell_size
                x1 = x0 + self.cell_size
                y1 = y0 + self.cell_size
                
                if i == 0 or cage_map.get((i - 1, j)) != cage_id:
                    self.puzzle_canvas.create_line(x0, y0, x1, y0, width=width)
                if i == size - 1 or cage_map.get((i + 1, j)) != cage_id:
                    self.puzzle_canvas.create_line(x0, y1, x1, y1, width=width)
                if j == 0 or cage_map.get((i, j - 1)) != cage_id:
                    self.puzzle_canvas.create_line(x0, y0, x0, y1, width=width)
                if j == size - 1 or cage_map.get((i, j + 1)) != cage_id:
                    self.puzzle_canvas.create_line(x1, y0, x1, y1, width=width)
    
    def solve_backtracking(self):
        """Solve using backtracking"""
        if not self.current_puzzle:
            messagebox.showwarning("Warning", "Please generate a puzzle first")
            return
        
        try:
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, "Solving with Backtracking...\n")
            self.root.update()
            
            results = self.solver.solve_with_backtracking()
            self.display_solution(results, "Backtracking", self.bt_solution_text)
            self.display_results(results, "Backtracking")
            
        except Exception as e:
            messagebox.showerror("Error", f"Backtracking failed: {str(e)}")
    
    def solve_cultural(self):
        """Solve using cultural algorithm"""
        if not self.current_puzzle:
            messagebox.showwarning("Warning", "Please generate a puzzle first")
            return
        
        try:
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, "Solving with Cultural Algorithm...\n")
            self.root.update()
            
            results = self.solver.solve_with_cultural_algorithm(population_size=50, generations=200)
            self.display_solution(results, "Cultural Algorithm", self.ca_solution_text)
            self.display_results(results, "Cultural Algorithm")
            self.show_fitness_plot(results)
            self.show_comparison_plot(None)
            
        except Exception as e:
            messagebox.showerror("Error", f"Cultural Algorithm failed: {str(e)}")
    
    def compare_algorithms(self):
        """Compare both algorithms"""
        if not self.current_puzzle:
            messagebox.showwarning("Warning", "Please generate a puzzle first")
            return
        
        try:
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, "Comparing both algorithms...\n")
            self.root.update()
            
            results = self.solver.compare_algorithms()
            
            # Display both solutions
            self.display_solution(results['backtracking'], "Backtracking", self.bt_solution_text)
            self.display_solution(results['cultural_algorithm'], "Cultural Algorithm", self.ca_solution_text)
            
            # Display comparison results
            self.display_comparison_results(results)
            self.show_fitness_plot(results['cultural_algorithm'])
            self.show_comparison_plot(results)
            
        except Exception as e:
            messagebox.showerror("Error", f"Comparison failed: {str(e)}")
    
    def display_solution(self, results, algorithm_name, text_widget):
        """Display a solution in the text widget"""
        text_widget.delete(1.0, tk.END)
        
        if results['solved'] and results['solution'] is not None:
            solution_str = self.format_grid(results['solution'])
            text_widget.insert(tk.END, f"✅ {algorithm_name} Solution:\n\n")
            text_widget.insert(tk.END, solution_str)
            text_widget.insert(tk.END, f"\nTime: {results['execution_time']:.4f}s")
            
            if 'steps' in results:
                text_widget.insert(tk.END, f"\nSteps: {results['steps']}")
            if 'generations' in results:
                text_widget.insert(tk.END, f"\nGenerations: {results['generations']}")
            
            verification = None
            if hasattr(self.solver, "verify_solution"):
                verification = self.solver.verify_solution(results['solution'])
            
            if verification is True:
                text_widget.insert(tk.END, "\nVerification: ✅ matches generator solution")
            elif verification is False:
                text_widget.insert(tk.END, "\nVerification: ⚠️ differs from generator solution")
            else:
                text_widget.insert(tk.END, "\nVerification: Not available")
            
            self.update_grid_with_solution(results['solution'])
            self.displayed_solution_algorithm = algorithm_name
        else:
            text_widget.insert(tk.END, f"❌ {algorithm_name} failed to solve\n")
            if 'best_fitness' in results:
                text_widget.insert(tk.END, f"Best fitness: {results['best_fitness']:.4f}")
    
    def display_results(self, results, algorithm_name):
        """Display results in the results text area"""
        self.results_text.insert(tk.END, f"\n{algorithm_name} Results:\n")
        self.results_text.insert(tk.END, "-" * 40 + "\n")
        
        for key, value in results.items():
            if key != 'solution':  # Don't show the full solution grid
                if isinstance(value, float):
                    self.results_text.insert(tk.END, f"{key}: {value:.4f}\n")
                else:
                    self.results_text.insert(tk.END, f"{key}: {value}\n")
        
        self.results_text.insert(tk.END, "\n")
    
    def display_comparison_results(self, results):
        """Display comparison results"""
        bt = results['backtracking']
        ca = results['cultural_algorithm']
        
        self.results_text.insert(tk.END, "COMPARISON RESULTS:\n")
        self.results_text.insert(tk.END, "=" * 50 + "\n")
        
        self.results_text.insert(tk.END, f"Backtracking Solved: {bt['solved']}\n")
        self.results_text.insert(tk.END, f"Cultural Algorithm Solved: {ca['solved']}\n")
        self.results_text.insert(tk.END, f"Backtracking Time: {bt['execution_time']:.4f}s\n")
        self.results_text.insert(tk.END, f"Cultural Algorithm Time: {ca['execution_time']:.4f}s\n")
        
        if bt['solved'] and ca['solved']:
            if bt['execution_time'] < ca['execution_time']:
                winner = "Backtracking (Faster)"
            else:
                winner = "Cultural Algorithm (Faster)"
        elif bt['solved']:
            winner = "Backtracking (Only reliable solver)"
        elif ca['solved']:
            winner = "Cultural Algorithm (Only reliable solver)"
        else:
            winner = "No algorithm solved the puzzle"
        
        self.results_text.insert(tk.END, f"\n🏆 Result: {winner}\n")
    
    def show_known_solution(self):
        """Display the known solution from the generator"""
        if not self.current_puzzle:
            messagebox.showwarning("Warning", "Please generate a puzzle first")
            return
        
        solution = getattr(self.current_puzzle, 'solution', None)
        if solution is None:
            messagebox.showinfo("Info", "No reference solution stored for this puzzle")
            return
        
        self.generator_solution_text.delete(1.0, tk.END)
        self.generator_solution_text.insert(tk.END, f"📋 Reference Solution:\n\n")
        self.generator_solution_text.insert(tk.END, self.format_grid(solution))
        self.update_grid_with_solution(solution)
        self.displayed_solution_algorithm = "Generator"
    
    def clear_plots(self):
        """Remove any embedded matplotlib plots"""
        self._destroy_fitness_canvas()
        self._destroy_comparison_canvas()
        self._show_placeholder(self.fitness_plot_container, "No fitness data yet")
        self._show_placeholder(self.comparison_plot_container, "No comparison data yet")
    
    def show_fitness_plot(self, ca_results):
        """Render the fitness progression plot inside the GUI"""
        self._destroy_fitness_canvas()
        if not ca_results or not ca_results.get('fitness_history'):
            self._show_placeholder(self.fitness_plot_container, "No fitness data yet")
            return
        
        fig = PerformanceAnalyzer.plot_fitness_progression(ca_results)
        if fig:
            self.fitness_canvas, self.fitness_canvas_widget = self._embed_plot(
                fig, self.fitness_plot_container
            )
        else:
            self._show_placeholder(self.fitness_plot_container, "Unable to plot fitness data")
    
    def show_comparison_plot(self, results):
        """Render the comparison plot inside the GUI"""
        self._destroy_comparison_canvas()
        if not results:
            self._show_placeholder(self.comparison_plot_container, "Run comparison to view plot")
            return
        
        fig = PerformanceAnalyzer.plot_comparison(results)
        if fig:
            self.comparison_canvas, self.comparison_canvas_widget = self._embed_plot(
                fig, self.comparison_plot_container
            )
        else:
            self._show_placeholder(self.comparison_plot_container, "Unable to plot comparison")
    
    def _embed_plot(self, figure, container):
        """Embed a matplotlib figure into the given container"""
        for child in container.winfo_children():
            child.destroy()
        canvas = FigureCanvasTkAgg(figure, master=container)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.pack(fill=tk.BOTH, expand=True)
        plt.close(figure)
        return canvas, widget
    
    def _destroy_fitness_canvas(self):
        if self.fitness_canvas_widget:
            self.fitness_canvas_widget.destroy()
            self.fitness_canvas_widget = None
        self.fitness_canvas = None
    
    def _destroy_comparison_canvas(self):
        if self.comparison_canvas_widget:
            self.comparison_canvas_widget.destroy()
            self.comparison_canvas_widget = None
        self.comparison_canvas = None
    
    def _show_placeholder(self, container, message):
        """Display a placeholder message inside a container"""
        for child in container.winfo_children():
            child.destroy()
        ttk.Label(container, text=message, anchor=tk.CENTER).pack(
            fill=tk.BOTH, expand=True, padx=5, pady=5
        )
    
    def format_grid(self, grid):
        """Format a numpy grid as a string"""
        array = np.array(grid)
        return "\n".join([" ".join(map(str, row)) for row in array])
    
    def run(self):
        """Start the GUI"""
        self.root.mainloop()

# Simple function to run the GUI
def main():
    gui = KenKenGUI()
    gui.run()

if __name__ == "__main__":
    main()