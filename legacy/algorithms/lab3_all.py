import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import time
import random
import seaborn as sns
from typing import List, Tuple, Dict, Optional, Set
import pandas as pd
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from collections import defaultdict
import itertools

# Moved these functions outside the class to make them picklable
def sequential_quicksort(arr: List[int]) -> List[int]:
    """Sequential quicksort implementation."""
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr)//2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return sequential_quicksort(left) + middle + sequential_quicksort(right)

def merge(left: List[int], right: List[int]) -> List[int]:
    """Merge helper function for mergesort."""
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def sequential_mergesort(arr: List[int]) -> List[int]:
    """Sequential mergesort implementation."""
    if len(arr) <= 1:
        return arr
    
    mid = len(arr) // 2
    left = sequential_mergesort(arr[:mid])
    right = sequential_mergesort(arr[mid:])
    
    return merge(left, right)

def parallel_mergesort(arr: List[int]) -> List[int]:
    """Parallel mergesort implementation using ProcessPoolExecutor."""
    if len(arr) <= 1000:  # Use sequential for small arrays
        return sequential_mergesort(arr)
    
    mid = len(arr) // 2
    if len(arr) > 2000:  # Only parallelize for larger arrays
        with ProcessPoolExecutor() as executor:
            future_left = executor.submit(parallel_mergesort, arr[:mid])
            future_right = executor.submit(parallel_mergesort, arr[mid:])
            return merge(future_left.result(), future_right.result())
    else:
        left = sequential_mergesort(arr[:mid])
        right = sequential_mergesort(arr[mid:])
        return merge(left, right)
    
def parallel_quicksort(arr: List[int]) -> List[int]:
    """Parallel quicksort implementation using ProcessPoolExecutor."""
    if len(arr) <= 1000:  # Use sequential for small arrays
        return sequential_quicksort(arr)
    
    pivot = arr[len(arr)//2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    # Process larger partitions in parallel
    if len(left) > 1000 and len(right) > 1000:
        with ProcessPoolExecutor() as executor:
            future_left = executor.submit(parallel_quicksort, left)
            future_right = executor.submit(parallel_quicksort, right)
            sorted_left = future_left.result()
            sorted_right = future_right.result()
    else:
        # For smaller partitions, use sequential sorting
        sorted_left = sequential_quicksort(left)
        sorted_right = sequential_quicksort(right)
    
    return sorted_left + middle + sorted_right


class AlgorithmVisualizer:
    """
    A comprehensive visualization and implementation class for various algorithms.
    Includes performance analysis, complexity visualization, and step-by-step execution tracking.
    """
    
    def __init__(self):
        # Remove the problematic style.use line and set up with seaborn
        sns.set_theme()  # This will set up seaborn's style
        self.colors = sns.color_palette("husl", 10)
        self.step_delays = False  # Enable for educational step-by-step visualization
        
    def _create_comparison_plot(self, data: Dict[str, List[float]], title: str,
                              xlabel: str, ylabel: str, log_scale: bool = True) -> None:
        """Helper method to create standardized comparison plots."""
        plt.figure(figsize=(12, 6))
        for idx, (label, values) in enumerate(data.items()):
            plt.plot(range(len(values)), values, label=label, color=self.colors[idx])
        if log_scale:
            plt.yscale('log')
        plt.title(title)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        plt.legend()
        plt.grid(True)
        plt.show()

    def fibonacci_analysis(self, n: int = 15) -> Dict[str, List[int]]:
        """
        Comprehensive analysis of different Fibonacci implementations.
        
        Implementations include:
        1. Recursive (O(2^n))
        2. Dynamic Programming (O(n))
        3. Matrix Exponentiation (O(log n))
        4. Iterative (O(n))
        
        Returns:
            Dict containing results and execution times for each method
        """
        results = defaultdict(list)
        
        def fib_recursive(n: int) -> int:
            """Basic recursive implementation - O(2^n)"""
            if n <= 1:
                return n
            return fib_recursive(n-1) + fib_recursive(n-2)
        
        def fib_dynamic(n: int) -> int:
            """Dynamic programming implementation - O(n) time, O(n) space"""
            if n <= 1:
                return n
            dp = [0] * (n + 1)
            dp[1] = 1
            for i in range(2, n + 1):
                dp[i] = dp[i-1] + dp[i-2]
            return dp[n]
        
        def fib_matrix(n: int) -> int:
            """Matrix exponentiation implementation - O(log n)"""
            def matrix_multiply(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:
                return [[a[0][0]*b[0][0] + a[0][1]*b[1][0],
                        a[0][0]*b[0][1] + a[0][1]*b[1][1]],
                       [a[1][0]*b[0][0] + a[1][1]*b[1][0],
                        a[1][0]*b[0][1] + a[1][1]*b[1][1]]]
            
            def matrix_power(matrix: List[List[int]], power: int) -> List[List[int]]:
                if power == 0:
                    return [[1, 0], [0, 1]]
                if power == 1:
                    return matrix
                half = matrix_power(matrix, power // 2)
                if power % 2 == 0:
                    return matrix_multiply(half, half)
                return matrix_multiply(matrix_multiply(half, half), matrix)
            
            if n <= 1:
                return n
            base_matrix = [[1, 1], [1, 0]]
            result_matrix = matrix_power(base_matrix, n - 1)
            return result_matrix[0][0]
        
        # Compare implementations
        implementations = {
            'Recursive': fib_recursive,
            'Dynamic': fib_dynamic,
            'Matrix': fib_matrix
        }
        
        # Record execution times and values
        ns = range(5, n+1)
        execution_times = defaultdict(list)
        
        for i in ns:
            for name, impl in implementations.items():
                start = time.time()
                result = impl(i)
                execution_times[name].append(time.time() - start)
                results[name].append(result)
        
        # Visualization 1: Time Complexity
        plt.figure(figsize=(12, 6))
        for name, times in execution_times.items():
            plt.plot(ns, times, label=f'{name} Implementation', marker='o')
        plt.yscale('log')
        plt.xlabel('n')
        plt.ylabel('Time (seconds)')
        plt.title('Fibonacci Implementations: Time Complexity Comparison')
        plt.legend()
        plt.grid(True)
        plt.show()
        
        # Visualization 2: Value Growth
        plt.figure(figsize=(12, 6))
        plt.plot(ns, results['Dynamic'], 'g-', label='Fibonacci Sequence Growth')
        plt.yscale('log')
        plt.xlabel('n')
        plt.ylabel('Fibonacci Number (log scale)')
        plt.title('Fibonacci Sequence Growth')
        plt.legend()
        plt.grid(True)
        plt.show()
        
        return results

    def monte_carlo_methods(self, iterations: List[int] = [100, 1000, 10000, 100000]) -> None:
        """
        Comprehensive demonstration of Monte Carlo methods.
        
        Includes:
        1. Pi estimation
        2. Integration estimation
        3. Probability estimation
        4. Error convergence analysis
        """
        
        def estimate_pi(n: int) -> float:
            """Estimate π using Monte Carlo method."""
            inside = 0
            points_x = []
            points_y = []
            inside_x = []
            inside_y = []
            outside_x = []
            outside_y = []
            
            for _ in range(n):
                x = random.uniform(-1, 1)
                y = random.uniform(-1, 1)
                points_x.append(x)
                points_y.append(y)
                
                if x*x + y*y <= 1:
                    inside += 1
                    inside_x.append(x)
                    inside_y.append(y)
                else:
                    outside_x.append(x)
                    outside_y.append(y)
            
            return 4 * inside / n, inside_x, inside_y, outside_x, outside_y
        
        # Visualization 1: Convergence of Pi estimation
        pi_estimates = []
        errors = []
        
        for n in iterations:
            estimate, in_x, in_y, out_x, out_y = estimate_pi(n)
            pi_estimates.append(estimate)
            errors.append(abs(np.pi - estimate))
            
            # Plot point distribution for each iteration
            if n <= 10000:  # Only plot for smaller iterations to avoid overcrowding
                plt.figure(figsize=(10, 10))
                plt.scatter(in_x, in_y, c=self.colors[0], label='Inside', alpha=0.6)
                plt.scatter(out_x, out_y, c=self.colors[1], label='Outside', alpha=0.6)
                circle = plt.Circle((0, 0), 1, fill=False, color='black')
                plt.gca().add_artist(circle)
                plt.axis('equal')
                plt.title(f'Monte Carlo Pi Estimation (n={n})\nEstimated π = {estimate:.6f}')
                plt.legend()
                plt.show()
        
        # Visualization 2: Error Convergence
        plt.figure(figsize=(10, 6))
        plt.plot(iterations, errors, 'o-', color=self.colors[2])
        plt.xscale('log')
        plt.yscale('log')
        plt.xlabel('Number of Points (log scale)')
        plt.ylabel('Absolute Error (log scale)')
        plt.title('Monte Carlo Pi Estimation: Error Convergence')
        plt.grid(True)
        plt.show()
        
        # Additional Monte Carlo demonstration: Integration
        def monte_carlo_integrate(func, a: float, b: float, n: int) -> float:
            """Estimate definite integral using Monte Carlo method."""
            x = np.random.uniform(a, b, n)
            y = func(x)
            return (b - a) * np.mean(y)
        
        # Example function: x^2
        func = lambda x: x**2
        true_integral = 1/3  # integral of x^2 from 0 to 1
        
        integration_errors = []
        for n in iterations:
            estimate = monte_carlo_integrate(func, 0, 1, n)
            integration_errors.append(abs(true_integral - estimate))
        
        # Visualization 3: Integration Error Convergence
        plt.figure(figsize=(10, 6))
        plt.plot(iterations, integration_errors, 'o-', color=self.colors[3])
        plt.xscale('log')
        plt.yscale('log')
        plt.xlabel('Number of Points (log scale)')
        plt.ylabel('Absolute Error (log scale)')
        plt.title('Monte Carlo Integration: Error Convergence')
        plt.grid(True)
        plt.show()

    def las_vegas_algorithms(self, size: int = 1000) -> None:
        """
        Comprehensive demonstration of Las Vegas algorithms.
        
        Includes:
        1. Randomized Quicksort
        2. Randomized Binary Search Tree
        3. Performance analysis and comparison
        """
        
        class RandomizedBST:
            """Randomized Binary Search Tree implementation."""
            class Node:
                def __init__(self, key):
                    self.key = key
                    self.left = None
                    self.right = None
            
            def __init__(self):
                self.root = None
            
            def insert(self, key):
                """Randomized insertion into BST."""
                if random.random() < 0.5:
                    self.root = self._insert_left(self.root, key)
                else:
                    self.root = self._insert_right(self.root, key)
            
            def _insert_left(self, node, key):
                if not node:
                    return self.Node(key)
                if key < node.key:
                    node.left = self._insert_left(node.left, key)
                else:
                    node.right = self._insert_left(node.right, key)
                return node
            
            def _insert_right(self, node, key):
                if not node:
                    return self.Node(key)
                if key > node.key:
                    node.right = self._insert_right(node.right, key)
                else:
                    node.left = self._insert_right(node.left, key)
                return node
        
        def randomized_quicksort(arr: List[int]) -> List[int]:
            """Las Vegas Quicksort implementation."""
            if len(arr) <= 1:
                return arr
            pivot = random.choice(arr)
            left = [x for x in arr if x < pivot]
            middle = [x for x in arr if x == pivot]
            right = [x for x in arr if x > pivot]
            return randomized_quicksort(left) + middle + randomized_quicksort(right)
        
        # Compare different runs of quicksort
        arr = list(range(size))
        random.shuffle(arr)
        
        runs = 10
        quicksort_times = []
        bst_times = []
        
        for _ in range(runs):
            # Quicksort timing
            arr_copy = arr.copy()
            start = time.time()
            randomized_quicksort(arr_copy)
            quicksort_times.append(time.time() - start)
            
            # BST timing
            bst = RandomizedBST()
            start = time.time()
            for num in arr:
                bst.insert(num)
            bst_times.append(time.time() - start)
        
        # Visualization 1: Runtime Distribution
        plt.figure(figsize=(12, 6))
        plt.subplot(121)
        plt.boxplot(quicksort_times)
        plt.title('Randomized Quicksort\nRuntime Distribution')
        plt.ylabel('Time (seconds)')
        
        plt.subplot(122)
        plt.boxplot(bst_times)
        plt.title('Randomized BST\nRuntime Distribution')
        plt.ylabel('Time (seconds)')
        
        plt.tight_layout()
        plt.show()
        
        # Visualization 2: Convergence of running time
        sizes = [100, 500, 1000, 5000]
        avg_times_quicksort = []
        avg_times_bst = []
        
        for n in sizes:
            times_qs = []
            times_bst = []
            test_arr = list(range(n))
            random.shuffle(test_arr)
            
            for _ in range(5):
                # Quicksort
                arr_copy = test_arr.copy()
                start = time.time()
                randomized_quicksort(arr_copy)
                times_qs.append(time.time() - start)
                
                # BST
                bst = RandomizedBST()
                start = time.time()
                for num in test_arr:
                    bst.insert(num)
                times_bst.append(time.time() - start)
            
            avg_times_quicksort.append(np.mean(times_qs))
            avg_times_bst.append(np.mean(times_bst))
        
        plt.figure(figsize=(10, 6))
        plt.plot(sizes, avg_times_quicksort, 'o-', label='Quicksort', color=self.colors[0])
        plt.plot(sizes, avg_times_bst, 'o-', label='BST', color=self.colors[1])
        plt.xlabel('Input Size')
        plt.ylabel('Average Time (seconds)')
        plt.title('Las Vegas Algorithms: Scaling with Input Size')
        plt.legend()
        plt.grid(True)
        plt.show()

    def parallel_sorting(self, sizes: List[int] = [1000, 5000, 10000, 50000]) -> None:
        """
        Comprehensive implementation and analysis of parallel sorting algorithms.
        """
        # Performance comparison
        algorithms = {
            'Sequential Quicksort': sequential_quicksort,
            'Parallel Quicksort': parallel_quicksort,
            'Sequential Mergesort': sequential_mergesort,
            'Parallel Mergesort': parallel_mergesort
        }
        
        results = defaultdict(list)
        speedups = defaultdict(list)
        
        for size in sizes:
            print(f"Testing size {size}")
            test_array = list(range(size))
            random.shuffle(test_array)
            
            for name, algorithm in algorithms.items():
                times = []
                for _ in range(3):  # Run each test 3 times
                    arr_copy = test_array.copy()
                    start = time.time()
                    algorithm(arr_copy)
                    times.append(time.time() - start)
                results[name].append(np.mean(times))
        
        # Calculate speedups
        for size_idx, size in enumerate(sizes):
            seq_qs_time = results['Sequential Quicksort'][size_idx]
            seq_ms_time = results['Sequential Mergesort'][size_idx]
            
            speedups['Quicksort'].append(
                seq_qs_time / results['Parallel Quicksort'][size_idx]
            )
            speedups['Mergesort'].append(
                seq_ms_time / results['Parallel Mergesort'][size_idx]
            )
        
        # Visualization 1: Execution Times
        plt.figure(figsize=(12, 6))
        for name, times in results.items():
            plt.plot(sizes, times, 'o-', label=name)
        plt.xscale('log')
        plt.yscale('log')
        plt.xlabel('Input Size (log scale)')
        plt.ylabel('Time (seconds, log scale)')
        plt.title('Sorting Algorithms: Performance Comparison')
        plt.legend()
        plt.grid(True)
        plt.show()
        
        # Visualization 2: Speedup Analysis
        plt.figure(figsize=(12, 6))
        for name, speedup in speedups.items():
            plt.plot(sizes, speedup, 'o-', label=name)
        plt.xscale('log')
        plt.xlabel('Input Size (log scale)')
        plt.ylabel('Speedup (parallel/sequential)')
        plt.title('Parallel Sorting: Speedup Analysis')
        plt.legend()
        plt.grid(True)
        plt.show()

    def knapsack_problem(self, max_items: int = 15, max_weight: int = 50) -> None:
        """
        Comprehensive analysis of the Knapsack problem.
        
        Includes:
        1. Dynamic Programming solution
        2. Greedy approximation
        3. Branch and Bound solution
        4. Visualization of solution space
        5. Performance comparison
        """
        
        @dataclass
        class Item:
            weight: int
            value: int
            value_per_weight: float
            index: int
        
        def generate_items(n: int) -> List[Item]:
            """Generate random items for knapsack problem."""
            items = []
            for i in range(n):
                weight = random.randint(1, 20)
                value = random.randint(1, 50)
                items.append(Item(weight, value, value/weight, i))
            return items
        
        def dynamic_programming_knapsack(items: List[Item], capacity: int) -> Tuple[int, List[bool]]:
            """Dynamic programming solution - O(nW) time and space."""
            n = len(items)
            dp = [[0 for _ in range(capacity + 1)] for _ in range(n + 1)]
            selected = [[False for _ in range(capacity + 1)] for _ in range(n + 1)]
            
            for i in range(1, n + 1):
                for w in range(capacity + 1):
                    if items[i-1].weight <= w:
                        value_with_item = items[i-1].value + dp[i-1][w-items[i-1].weight]
                        if value_with_item > dp[i-1][w]:
                            dp[i][w] = value_with_item
                            selected[i][w] = True
                        else:
                            dp[i][w] = dp[i-1][w]
                    else:
                        dp[i][w] = dp[i-1][w]
            
            # Reconstruct solution
            solution = [False] * n
            w = capacity
            for i in range(n, 0, -1):
                if selected[i][w]:
                    solution[i-1] = True
                    w -= items[i-1].weight
            
            return dp[n][capacity], solution
        
        def greedy_knapsack(items: List[Item], capacity: int) -> Tuple[int, List[bool]]:
            """Greedy approximation solution."""
            sorted_items = sorted(items, key=lambda x: x.value_per_weight, reverse=True)
            solution = [False] * len(items)
            total_value = 0
            remaining_capacity = capacity
            
            for item in sorted_items:
                if item.weight <= remaining_capacity:
                    solution[item.index] = True
                    total_value += item.value
                    remaining_capacity -= item.weight
            
            return total_value, solution
        
        # Generate test cases
        test_sizes = [5, 10, 15]
        dp_times = []
        greedy_times = []
        dp_values = []
        greedy_values = []
        
        for size in test_sizes:
            items = generate_items(size)
            
            # Dynamic Programming
            start = time.time()
            dp_value, dp_solution = dynamic_programming_knapsack(items, max_weight)
            dp_times.append(time.time() - start)
            dp_values.append(dp_value)
            
            # Greedy
            start = time.time()
            greedy_value, greedy_solution = greedy_knapsack(items, max_weight)
            greedy_times.append(time.time() - start)
            greedy_values.append(greedy_value)
            
            # Visualize solution for this size
            plt.figure(figsize=(12, 6))
            
            # Plot items
            plt.subplot(121)
            plt.scatter([item.weight for item in items], 
                       [item.value for item in items],
                       c=['g' if selected else 'r' for selected in dp_solution],
                       label='Selected' if True in dp_solution else 'Not Selected')
            plt.xlabel('Weight')
            plt.ylabel('Value')
            plt.title(f'DP Solution (n={size})\nTotal Value: {dp_value}')
            
            plt.subplot(122)
            plt.scatter([item.weight for item in items],
                       [item.value for item in items],
                       c=['g' if selected else 'r' for selected in greedy_solution],
                       label='Selected' if True in greedy_solution else 'Not Selected')
            plt.xlabel('Weight')
            plt.ylabel('Value')
            plt.title(f'Greedy Solution (n={size})\nTotal Value: {greedy_value}')
            
            plt.tight_layout()
            plt.show()
        
        # Compare performance
        plt.figure(figsize=(12, 6))
        plt.subplot(121)
        plt.plot(test_sizes, dp_times, 'o-', label='Dynamic Programming')
        plt.plot(test_sizes, greedy_times, 'o-', label='Greedy')
        plt.xlabel('Number of Items')
        plt.ylabel('Time (seconds)')
        plt.title('Performance Comparison')
        plt.legend()
        
        plt.subplot(122)
        approximation_ratio = [g/d for g, d in zip(greedy_values, dp_values)]
        plt.plot(test_sizes, approximation_ratio, 'o-')
        plt.xlabel('Number of Items')
        plt.ylabel('Approximation Ratio\n(Greedy/Optimal)')
        plt.title('Solution Quality')
        
        plt.tight_layout()
        plt.show()

    def graph_algorithms(self, n_vertices: int = 10) -> None:
        """
        Comprehensive implementation of graph algorithms.
        
        Includes:
        1. Hamiltonian Cycle
        2. Clique Problem
        3. Traveling Salesman
        4. Visualizations and animations
        """
        
        def generate_random_graph(n: int, edge_probability: float = 0.5) -> nx.Graph:
            """Generate random connected graph with given number of vertices."""
            while True:
                G = nx.Graph()
                G.add_nodes_from(range(n))
                
                # Add random edges
                for i in range(n):
                    for j in range(i+1, n):
                        if random.random() < edge_probability:
                            weight = random.uniform(1, 10)
                            G.add_edge(i, j, weight=weight)
                
                # Check if graph is connected
                if nx.is_connected(G):
                    return G
                
                # If not connected, increase edge probability and try again
                edge_probability = min(1.0, edge_probability + 0.1)

        def find_hamiltonian_cycle(G: nx.Graph) -> Optional[List[int]]:
            """Find a Hamiltonian cycle using backtracking."""
            def backtrack(path: List[int], used: Set[int]) -> Optional[List[int]]:
                if len(path) == len(G) and path[0] in G[path[-1]]:
                    return path + [path[0]]
                
                for neighbor in G[path[-1]]:
                    if neighbor not in used:
                        used.add(neighbor)
                        result = backtrack(path + [neighbor], used)
                        if result:
                            return result
                        used.remove(neighbor)
                return None
            
            # Try starting from each vertex
            for start in G.nodes():
                cycle = backtrack([start], {start})
                if cycle:
                    return cycle
            return None

        def find_maximum_clique(G: nx.Graph) -> Set[int]:
            """Find maximum clique using Bron-Kerbosch algorithm."""
            def bron_kerbosch(R: Set[int], P: Set[int], X: Set[int]) -> List[Set[int]]:
                if not P and not X:
                    return [R]
                cliques = []
                pivot = max((len(set(G[v]) & P) for v in P | X), default=0)
                for v in list(P):
                    new_R = R | {v}
                    new_P = P & set(G[v])
                    new_X = X & set(G[v])
                    cliques.extend(bron_kerbosch(new_R, new_P, new_X))
                    P.remove(v)
                    X.add(v)
                return cliques
            
            cliques = bron_kerbosch(set(), set(G.nodes()), set())
            return max(cliques, key=len) if cliques else set()

        def nearest_neighbor_tsp(G: nx.Graph) -> List[int]:
            """Solve TSP using nearest neighbor heuristic."""
            if not nx.is_connected(G):
                raise ValueError("Graph must be connected for TSP")
                
            unvisited = set(G.nodes())
            current = random.choice(list(unvisited))
            path = [current]
            unvisited.remove(current)
            
            while unvisited:
                # Find the nearest unvisited neighbor
                next_vertex = min(
                    unvisited,
                    key=lambda x: G[current][x]['weight'] if x in G[current] else float('inf')
                )
                path.append(next_vertex)
                unvisited.remove(next_vertex)
                current = next_vertex
            
            return path + [path[0]]

        # Generate and analyze random graph
        G = generate_random_graph(n_vertices)
        pos = nx.spring_layout(G)
        
        # 1. Hamiltonian Cycle
        ham_cycle = find_hamiltonian_cycle(G)
        plt.figure(figsize=(12, 4))
        plt.subplot(131)
        nx.draw(G, pos, with_labels=True, node_color='lightblue')
        if ham_cycle:
            edges = list(zip(ham_cycle[:-1], ham_cycle[1:]))
            nx.draw_networkx_edges(G, pos, edgelist=edges, edge_color='r', width=2)
        plt.title('Hamiltonian Cycle')
        
        # 2. Maximum Clique
        max_clique = find_maximum_clique(G)
        plt.subplot(132)
        node_colors = ['red' if v in max_clique else 'lightblue' for v in G.nodes()]
        nx.draw(G, pos, with_labels=True, node_color=node_colors)
        plt.title(f'Maximum Clique\nSize: {len(max_clique)}')
        
        # 3. TSP
        try:
            tsp_path = nearest_neighbor_tsp(G)
            plt.subplot(133)
            nx.draw(G, pos, with_labels=True, node_color='lightblue')
            tsp_edges = list(zip(tsp_path[:-1], tsp_path[1:]))
            nx.draw_networkx_edges(G, pos, edgelist=tsp_edges, edge_color='g', width=2)
            plt.title('TSP Solution')
        except ValueError as e:
            print(f"TSP Error: {e}")
            plt.subplot(133)
            nx.draw(G, pos, with_labels=True, node_color='lightblue')
            plt.title('TSP\n(Graph not connected)')
        
        plt.tight_layout()
        plt.show()
        
        # Performance analysis
        sizes = [5, 10, 15, 20]
        results = {
            'Hamiltonian Cycle': [],
            'Maximum Clique': [],
            'TSP': []
        }
        
        for size in sizes:
            test_graph = generate_random_graph(size)
            
            # Time Hamiltonian Cycle
            start = time.time()
            find_hamiltonian_cycle(test_graph)
            results['Hamiltonian Cycle'].append(time.time() - start)
            
            # Time Maximum Clique
            start = time.time()
            find_maximum_clique(test_graph)
            results['Maximum Clique'].append(time.time() - start)
            
            # Time TSP
            start = time.time()
            try:
                nearest_neighbor_tsp(test_graph)
            except ValueError:
                pass
            results['TSP'].append(time.time() - start)
        
        # Plot performance comparison
        plt.figure(figsize=(10, 6))
        for algorithm, times in results.items():
            plt.plot(sizes, times, 'o-', label=algorithm)
            plt.xlabel('Number of Vertices')
            plt.ylabel('Time (seconds)')
            plt.title('Graph Algorithm Performance Comparison')
            plt.legend()
            plt.grid(True)
            plt.show()

    def prefix_sum_analysis(self, max_size: int = 1000000) -> None:
        """
        Comprehensive analysis of prefix sum algorithms.
        
        Includes:
        1. Sequential implementation
        2. Parallel implementation
        3. Various applications
        4. Performance analysis
        """
        
        def sequential_prefix_sum(arr: List[int]) -> List[int]:
            """Sequential prefix sum implementation."""
            result = [0] * len(arr)
            result[0] = arr[0]
            for i in range(1, len(arr)):
                result[i] = result[i-1] + arr[i]
            return result
        
        def parallel_prefix_sum(arr: List[int]) -> List[int]:
            """Parallel prefix sum using divide and conquer."""
            if len(arr) <= 1:
                return arr.copy()
            
            # Up-sweep phase
            temp = arr.copy()
            stride = 1
            while stride < len(temp):
                for i in range(stride, len(temp), stride * 2):
                    temp[i] += temp[i - stride]
                stride *= 2
            
            # Down-sweep phase
            stride = len(temp) // 2
            while stride > 0:
                for i in range(stride, len(temp), stride * 2):
                    temp[i] += temp[i - stride]
                stride //= 2
            
            return temp
        
        # Generate test cases
        sizes = [100, 1000, 10000, 100000, max_size]
        sequential_times = []
        parallel_times = []
        
        for size in sizes:
            arr = list(range(1, size + 1))
            
            # Time sequential implementation
            start = time.time()
            seq_result = sequential_prefix_sum(arr)
            sequential_times.append(time.time() - start)
            
            # Time parallel implementation
            start = time.time()
            par_result = parallel_prefix_sum(arr)
            parallel_times.append(time.time() - start)
            
            # Visualize small arrays
            if size <= 1000:
                plt.figure(figsize=(12, 6))
                
                plt.subplot(211)
                plt.plot(arr[:100], label='Original Array')
                plt.plot(seq_result[:100], label='Prefix Sum')
                plt.title(f'First 100 Elements (n={size})')
                plt.legend()
                
                plt.subplot(212)
                plt.plot(arr, alpha=0.5, label='Original Array')
                plt.plot(seq_result, alpha=0.5, label='Prefix Sum')
                plt.title('Full Array')
                plt.legend()
                
                plt.tight_layout()
                plt.show()
        
        # Performance comparison
        plt.figure(figsize=(10, 6))
        plt.plot(sizes, sequential_times, 'o-', label='Sequential')
        plt.plot(sizes, parallel_times, 'o-', label='Parallel')
        plt.xscale('log')
        plt.yscale('log')
        plt.xlabel('Array Size (log scale)')
        plt.ylabel('Time (seconds, log scale)')
        plt.title('Prefix Sum: Performance Comparison')
        plt.legend()
        plt.grid(True)
        plt.show()
        
        # Applications visualization
        def running_average(arr: List[float], window: int) -> List[float]:
            """Calculate running average using prefix sum."""
            prefix = sequential_prefix_sum(arr)
            result = []
            for i in range(window-1, len(arr)):
                if i >= window:
                    avg = (prefix[i] - prefix[i-window]) / window
                else:
                    avg = prefix[i] / (i + 1)
                result.append(avg)
            return result
        
        # Demonstrate running average
        data = [random.uniform(0, 100) for _ in range(100)]
        windows = [5, 10, 20]
        
        plt.figure(figsize=(12, 6))
        plt.plot(data, label='Original Data', alpha=0.5)
        for window in windows:
            avg = running_average(data, window)
            plt.plot(range(window-1, len(data)), avg, 
                    label=f'Running Average (window={window})')
        plt.title('Prefix Sum Application: Running Average')
        plt.legend()
        plt.grid(True)
        plt.show()

def main():
    """Main function to demonstrate all algorithms with sample inputs."""
    visualizer = AlgorithmVisualizer()
    
    print("1. Analyzing Fibonacci Implementations...")
    visualizer.fibonacci_analysis(20)
    
    print("\n2. Demonstrating Monte Carlo Methods...")
    visualizer.monte_carlo_methods()
    
    print("\n3. Analyzing Las Vegas Algorithms...")
    visualizer.las_vegas_algorithms()
    
    print("\n4. Comparing Parallel Sorting Algorithms...")
    visualizer.parallel_sorting()
    
    print("\n5. Analyzing Knapsack Problem...")
    visualizer.knapsack_problem()
    
    print("\n6. Demonstrating Graph Algorithms...")
    visualizer.graph_algorithms()
    
    print("\n7. Analyzing Prefix Sum Algorithms...")
    visualizer.prefix_sum_analysis()

if __name__ == "__main__":
    main()