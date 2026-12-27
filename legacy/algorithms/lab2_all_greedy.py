import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import heapq
import random
import time
import seaborn as sns
import pandas as pd
from matplotlib.patches import Patch
from collections import defaultdict

class AdvancedAlgorithms:
    @staticmethod
    def activity_selection(start, finish):
        """Greedy Activity Selection Problem"""
        n = len(start)
        activities = sorted(zip(start, finish), key=lambda x: x[1])
        selected = [activities[0]]
        last_finish = activities[0][1]
        for i in range(1, n):
            if activities[i][0] >= last_finish:
                selected.append(activities[i])
                last_finish = activities[i][1]
        return selected

    @staticmethod
    def huffman_coding(freq):
        """Huffman Coding Algorithm"""
        class Node:
            def __init__(self, char, freq):
                self.char, self.freq = char, freq
                self.left = self.right = None
            def __lt__(self, other): return self.freq < other.freq
        
        heap = [Node(char, freq) for char, freq in freq.items()]
        heapq.heapify(heap)
        while len(heap) > 1:
            left, right = heapq.heappop(heap), heapq.heappop(heap)
            merged = Node(None, left.freq + right.freq)
            merged.left, merged.right = left, right
            heapq.heappush(heap, merged)
        return heap[0]

    @staticmethod
    def dijkstra(graph, start):
        """Dijkstra's Shortest Path Algorithm with Path Tracking"""
        distances = {node: float('inf') for node in graph}
        distances[start] = 0
        previous = {node: None for node in graph} # track predecessor for path
        pq = [(0, start)]
        while pq:
            current_dist, current_node = heapq.heappop(pq)
            if current_dist > distances[current_node]: continue
            for neighbor, weight in graph[current_node].items():
                distance = current_dist + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous[neighbor] = current_node
                    heapq.heappush(pq, (distance, neighbor))
        return distances, previous

    @staticmethod
    def prim_mst(graph):
        """Prim's Minimum Spanning Tree Algorithm"""
        start_node = list(graph.keys())[0]
        mst, visited = {}, {start_node}
        edges = [(cost, start_node, to) for to, cost in graph[start_node].items()]
        heapq.heapify(edges)
        while edges:
            cost, frm, to = heapq.heappop(edges)
            if to not in visited:
                visited.add(to)
                mst[frm] = to
                for next_node, next_cost in graph[to].items():
                    if next_node not in visited:
                        heapq.heappush(edges, (next_cost, to, next_node))
        return mst

    @staticmethod
    def kruskal_mst(graph):
        """Kruskal's Minimum Spanning Tree Algorithm"""
        def find(parent, i): return i if parent[i] == i else find(parent, parent[i])
        def union(parent, rank, x, y):
            xroot, yroot = find(parent, x), find(parent, y)
            if rank[xroot] < rank[yroot]: parent[xroot] = yroot
            elif rank[xroot] > rank[yroot]: parent[yroot] = xroot
            else: parent[yroot] = xroot; rank[xroot] += 1
        
        edges = []
        for node in graph:
            for v, weight in graph[node].items():
                if v > node:
                    edges.append((weight, node, v))
        edges.sort()
        
        nodes, parent, rank = list(graph), {node: node for node in graph}, {node: 0 for node in graph}
        mst = []
        for weight, u, v in edges:
            if find(parent, u) != find(parent, v):
                mst.append((u, v, weight))
                union(parent, rank, u, v)
        return mst

def visualize_algorithms():
    sizes = [10, 20, 30, 40, 50, 60, 100, 200, 500]
    num_runs = 5

    # 1. Dijkstra's Algorithm Visualization
    plt.figure(figsize=(12, 8)) # Adjusted figure size
    graph = {i: {j: random.randint(1, 40) for j in range(i + 1, 10)} for i in range(10)}  # Smaller graph, clearer visualization
    G = nx.Graph()
    for node, neighbors in graph.items():
        for neighbor, weight in neighbors.items():
            G.add_edge(node, neighbor, weight=weight)
    start, end = 0, 9 # Adjusted start and end nodes
    distances, previous = AdvancedAlgorithms.dijkstra(graph, start)
    path = []
    current = end
    while current is not None:
        path.insert(0, current)
        current = previous[current]
    
    pos = nx.spring_layout(G, seed=42)
    edge_labels = nx.get_edge_attributes(G, 'weight')
    nx.draw(G, pos, with_labels=True, node_color='lightblue', edge_color='gray', width=2, node_size=700)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=10)
    path_edges = list(zip(path, path[1:]))
    nx.draw_networkx_nodes(G, pos, nodelist=path, node_color='red', node_size=700)
    nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=3)
    plt.title(f'Shortest Path from {start} to {end} (Dijkstra\'s)', fontsize=16)

    # 2. Activity Selection Visualization
    plt.figure(figsize=(12, 6))
    start_times = [5, 1, 3, 0, 6, 5, 3, 8, 5, 2]
    end_times = [9, 2, 4, 6, 7, 8, 5, 11, 7, 4]
    df = pd.DataFrame({'start': start_times, 'end': end_times})
    selected = AdvancedAlgorithms.activity_selection(start_times, end_times)
    df['selected'] = df.apply(lambda row: (row['start'], row['end']) in selected, axis=1)
    for i, row in df.iterrows():
        color = 'green' if row['selected'] else 'gray'
        plt.hlines(y=i, xmin=row['start'], xmax=row['end'], color=color, linewidth=5)  # Y-axis now represents each activity
    legend_elements = [Patch(facecolor='green', label='Selected Activities'),
                       Patch(facecolor='gray', label='Unselected Activities')]
    plt.legend(handles=legend_elements, fontsize=12)
    plt.yticks(range(len(df)), [f"Activity {i+1}" for i in range(len(df))])  # Clearer y-axis ticks
    plt.xlabel('Time', fontsize=14)
    plt.title('Activity Selection (Greedy)', fontsize=16)

    # 3. Huffman Coding Visualization
    plt.figure(figsize=(12, 7))
    freq = {'a': 5, 'b': 9, 'c': 12, 'd': 13, 'e': 16, 'f': 45}
    root = AdvancedAlgorithms.huffman_coding(freq)

    def visualize_tree(node, x=0, y=0, level=0):
        if not node.left and not node.right:
            plt.text(x, y, f"{node.char}({node.freq})", ha='center', va='center', fontsize=12,
                     bbox=dict(facecolor='lightblue', edgecolor='black', boxstyle='round,pad=0.2'))
            return x, y, level
        left_x, left_y, left_l = visualize_tree(node.left, x - (2 ** (4- level)), y - 1, level+1)
        right_x, right_y, right_l = visualize_tree(node.right, x + (2 ** (4 - level)), y - 1, level + 1)

        plt.plot([left_x, right_x], [left_y, right_y], 'k-')
        plt.text((left_x + right_x)/2, y, f"{node.freq}", ha='center', va = 'center', fontsize = 10) # Adding root node frequency

        return (left_x + right_x) / 2, y, max(left_l, right_l)

    visualize_tree(root)
    plt.title('Huffman Coding Tree', fontsize=16)
    plt.gca().invert_yaxis()

    # 4. Algorithm Performance Comparison (Measured and Theoretical Side-by-Side)
    fig, axes = plt.subplots(1, 2, figsize=(20, 8))  # 1 row, 2 columns of subplots

    algos = [
        ('Dijkstra', AdvancedAlgorithms.dijkstra, lambda n: n**2),
        ('Prim MST', AdvancedAlgorithms.prim_mst, lambda n: n**2),
        ('Kruskal MST', AdvancedAlgorithms.kruskal_mst, lambda n: n * np.log(n))
    ]
    sizes = [10, 20, 30, 40, 50, 60, 100, 200, 500, 1000, 2000]
    num_runs = 5
    results_measured = defaultdict(list)
    results_theoretical = defaultdict(list)

    for name, algo, complexity_func in algos:
        for size in sizes:
            all_times = []
            for _ in range(num_runs):
                graph = {i: {j: random.randint(1, 100) for j in range(i + 1, size)} for i in range(size)}
                start_time = time.time()
                if name == 'Dijkstra':
                    algo(graph, 0)
                else:
                    algo(graph)
                time_taken = time.time() - start_time
                all_times.append(time_taken)
            avg_time = np.mean(all_times)
            results_measured[name].append(avg_time)

            theoretical_time = complexity_func(size) / (size**2 if name != 'Kruskal MST' else (size * np.log(size))) * avg_time
            results_theoretical[name].append(theoretical_time)

    df_measured = pd.DataFrame(results_measured, index=sizes)
    df_theoretical = pd.DataFrame(results_theoretical, index=sizes)

    # Plotting measured times (bar plot)
    df_measured.plot(kind='bar', rot=0, alpha=0.7, ax=axes[0])  # Plot on the first subplot
    axes[0].set_title("Measured Algorithm Performance", fontsize=16)
    axes[0].set_xlabel("Input Size", fontsize=14)
    axes[0].set_ylabel("Average Time (Seconds)", fontsize=14)
    axes[0].grid(axis='y', linestyle='--')



    # Plotting theoretical times (line plot)
    df_theoretical.plot(linestyle='--', marker='o', ax=axes[1])  # Plot on the second subplot
    axes[1].set_title('Theoretical Time Complexity (Scaled)', fontsize=16)
    axes[1].set_xlabel('Input Size', fontsize=14)
    axes[1].set_ylabel('Scaled Time (Seconds)', fontsize=14)
    axes[1].set_xscale('log')
    axes[1].set_yscale('log')
    axes[1].grid(True, which='both', linestyle='--', linewidth=0.5)

    plt.tight_layout() # handles layout for subplots


    #5. MST comparison
    plt.figure(figsize=(14, 8))
    graph = {i: {j: random.randint(1, 40) for j in range(i + 1, 20)} for i in range(20)}
    
    # Prim MST visualization
    mst_prim = AdvancedAlgorithms.prim_mst(graph)
    mst_graph_prim = nx.Graph()
    for u, v in mst_prim.items():
        mst_graph_prim.add_edge(u,v)
    
    # Kruskal MST visualization
    mst_kruskal = AdvancedAlgorithms.kruskal_mst(graph)
    mst_graph_kruskal = nx.Graph()
    for u, v, w in mst_kruskal:
        mst_graph_kruskal.add_edge(u,v)

    pos = nx.spring_layout(nx.Graph(graph), seed=42)

    plt.subplot(1, 2, 1)
    nx.draw(mst_graph_prim, pos, with_labels=True, node_color='lightblue', edge_color='green', width=2, node_size=700)
    edge_labels_prim = nx.get_edge_attributes(mst_graph_prim, 'weight') # Extract edge weights
    nx.draw_networkx_edge_labels(mst_graph_prim, pos, edge_labels = edge_labels_prim, font_size = 8) # display edge weights
    plt.title('Prim MST', fontsize=16)

    plt.subplot(1, 2, 2)
    nx.draw(mst_graph_kruskal, pos, with_labels=True, node_color='lightblue', edge_color='purple', width=2, node_size=700)
    edge_labels_kruskal = nx.get_edge_attributes(mst_graph_kruskal, 'weight') # Extract edge weights
    nx.draw_networkx_edge_labels(mst_graph_kruskal, pos, edge_labels = edge_labels_kruskal, font_size = 8) # display edge weights
    plt.title('Kruskal MST', fontsize=16)


    # 6. Detailed Time Comparison (Bar Plots with Error Bars)
    plt.figure(figsize=(14, 8))
    algos_for_comparison = [('Dijkstra', AdvancedAlgorithms.dijkstra),
                            ('Prim MST', AdvancedAlgorithms.prim_mst),
                            ('Kruskal MST', AdvancedAlgorithms.kruskal_mst)]
    sizes_for_comparison = [10, 50, 100, 200, 300]
    all_times = defaultdict(list)

    for name, algo in algos_for_comparison:
        for size in sizes_for_comparison:
            for _ in range(10):  # Multiple runs for each size
                graph = {i: {j: random.randint(1, 100) for j in range(i + 1, size)} for i in range(size)}
                start_time = time.time()
                if name == 'Dijkstra':
                    algo(graph, 0)
                else:
                    algo(graph)
                all_times[f"{name}-{size}"].append(time.time() - start_time)

    # Data processing for bar plot with error bars
    labels = []
    means = []
    std_devs = []

    for key, times in all_times.items():
        labels.append(key)
        means.append(np.mean(times))
        std_devs.append(np.std(times))


    x_pos = np.arange(len(labels))  # X positions for the bars

    # Plotting bar plot with error bars
    plt.bar(x_pos, means, yerr=std_devs, align='center', alpha=0.7, capsize=10) # Error bars added
    plt.title('Time Comparison (Bar Plots with Error Bars)', fontsize=16)
    plt.xlabel('Algorithm and Input Size', fontsize=14)
    plt.ylabel('Average Time (seconds)', fontsize=14)
    plt.xticks(x_pos, labels, rotation=45, ha='right')  # Rotate x-axis labels for better readability
    plt.tight_layout()  # Adjust layout for better label visibility


    plt.show()

    #7 Algorithm Performance Comparison
    plt.figure(figsize=(14, 8))
    algos = [
    ('Dijkstra', AdvancedAlgorithms.dijkstra, lambda n: n**2),  # Theoretical complexity: O(n^2)
    ('Prim MST', AdvancedAlgorithms.prim_mst, lambda n: n**2),  # Theoretical complexity: O(n^2)
    ('Kruskal MST', AdvancedAlgorithms.kruskal_mst, lambda n: n * np.log(n))  # Theoretical complexity: O(n log n)
    ]


    sizes = np.linspace(10, 500, 20, dtype=int)
    results = defaultdict(list)  # Use defaultdict for easier data collection


    for name, algo, complexity_func in algos:
        for size in sizes:
            for _ in range(5): # multiple runs to collect statistical data for box plot
                graph = {i: {j: random.randint(1, 100) for j in range(i+1, size)} for i in range(size)}

                start_time = time.time()
                if name == 'Dijkstra': algo(graph, 0)  # Start from node 0
                else: algo(graph)

                time_taken = time.time() - start_time
                results[name].append((size, time_taken))


    df = pd.DataFrame(results)  # Create DataFrame to simplify analysis and visualization
    sns.lineplot(x=df.index.get_level_values(0), y="Dijkstra", data=df, marker='o', label="Measured Dijkstra's") # line plot for better visual data
    sns.lineplot(x=df.index.get_level_values(0), y="Prim MST", data=df, marker='o', label="Measured Prim's MST")
    sns.lineplot(x=df.index.get_level_values(0), y="Kruskal MST", data=df, marker='o', label="Measured Kruskal's MST")
    plt.title("Algorithm Performance Comparison", fontsize=16)
    plt.xlabel("Input Size", fontsize=14)
    plt.ylabel("Time (Seconds)", fontsize=14)
    plt.legend()
    plt.grid(True)


    plt.figure(figsize=(14, 8)) # Visualization for theoretical plots only for cleaner results
    for name, _, complexity_func in algos:
        theoretical_times = [complexity_func(n) / 10000 for n in sizes] # Scaling factor for better visualization
        plt.plot(sizes, theoretical_times, linestyle='--', label=f"Theoretical {name}")

    plt.title('Theoretical Time Complexity Comparison', fontsize=16)
    plt.xlabel('Input Size', fontsize=14)
    plt.ylabel('Scaled Time', fontsize=14)  # Note: Scaled time due to the scaling factor
    plt.xscale('log')
    plt.yscale('log')
    plt.legend(fontsize=12)
    plt.grid(True, which='both', linestyle='--', linewidth=0.5)


    plt.show()



def main():
    visualize_algorithms()

if __name__ == "__main__":
    main()