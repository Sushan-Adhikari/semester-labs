import networkx as nx
import matplotlib.pyplot as plt
import heapq
from collections import Counter
import random

# Helper function for plotting a graph
def plot_graph(graph, title, node_colors=None, edge_colors=None, pos=None):
    if pos is None:
        pos = nx.spring_layout(graph)  # Use spring layout for consistency
    plt.figure(figsize=(10, 6))
    nx.draw(
        graph,
        pos,
        with_labels=True,
        node_color=node_colors or "lightblue",
        edge_color=edge_colors or "gray",
        font_weight="bold",
        node_size=500,
    )
    plt.title(title)
    plt.show()
    return pos

# 1. Random Graph and Shortest Path Visualization
def shortest_path_visualization(max_nodes=10, max_length=40):
    num_nodes = random.randint(5, max_nodes)
    graph = nx.Graph()
    for _ in range(max_length):
        u, v = random.sample(range(num_nodes), 2)
        weight = random.randint(1, 20)
        graph.add_edge(u, v, weight=weight)

    pos = plot_graph(graph, "Initial Random Graph")
    source, target = random.sample(graph.nodes, 2)

    # Dijkstra's Algorithm
    def dijkstra(graph, start):
        distances = {node: float('inf') for node in graph.nodes}
        distances[start] = 0
        priority_queue = [(0, start)]
        while priority_queue:
            current_distance, current_node = heapq.heappop(priority_queue)
            if current_distance > distances[current_node]:
                continue
            for neighbor, attributes in graph[current_node].items():
                weight = attributes['weight']
                distance = current_distance + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    heapq.heappush(priority_queue, (distance, neighbor))
        return distances

    distances = dijkstra(graph, source)
    path = nx.shortest_path(graph, source=source, target=target, weight="weight")
    edge_colors = ["red" if (u, v) in zip(path, path[1:]) else "gray" for u, v in graph.edges]
    plot_graph(graph, f"Shortest Path from {source} to {target}", pos=pos, edge_colors=edge_colors)

# 2. Activity Selection Visualization
def activity_selection_visualization(max_activities=30):
    num_activities = random.randint(10, max_activities)
    activities = [(random.randint(0, 50), random.randint(51, 100)) for _ in range(num_activities)]
    activities = sorted(activities, key=lambda x: x[1])
    selected = []
    end_time = 0

    for start, end in activities:
        if start >= end_time:
            selected.append((start, end))
            end_time = end

    # Visualization
    plt.figure(figsize=(10, 6))
    for i, (start, end) in enumerate(activities):
        plt.plot([start, end], [i, i], label="Activity", color="gray", linewidth=1)
    for i, (start, end) in enumerate(selected):
        plt.plot([start, end], [i, i], label="Selected Activity", color="green", linewidth=3)
    plt.title("Activity Selection")
    plt.xlabel("Time")
    plt.ylabel("Activities")
    plt.show()

# 3. Huffman Coding Visualization
class HuffmanNode:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.freq < other.freq

def huffman_coding_visualization(text="example text for huffman coding"):
    freq = Counter(text)
    heap = [HuffmanNode(char, freq[char]) for char in freq]
    heapq.heapify(heap)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = HuffmanNode(None, left.freq + right.freq)
        merged.left = left
        merged.right = right
        heapq.heappush(heap, merged)

    root = heap[0]

    def plot_huffman_tree(node, x=0, y=0, level=1):
        if node:
            plt.text(x, y, f"{node.char or ''}\n{node.freq}", ha='center')
            if node.left:
                plt.plot([x, x-1], [y, y-1], color="black")
                plot_huffman_tree(node.left, x - 1, y - 1, level + 1)
            if node.right:
                plt.plot([x, x+1], [y, y-1], color="black")
                plot_huffman_tree(node.right, x + 1, y - 1, level + 1)

    plt.figure(figsize=(12, 8))
    plt.title("Huffman Tree")
    plot_huffman_tree(root)
    plt.axis("off")
    plt.show()

# 4. Compare Time Complexities
def compare_time_complexities():
    algorithms = ["Shortest Path", "Activity Selection", "Huffman Coding"]
    complexities = ["O(E + V log V)", "O(N log N)", "O(n log n)"]
    plt.barh(algorithms, [5, 3, 4], color="orange")
    plt.xlabel("Estimated Complexity")
    plt.title("Comparison of Time Complexities")
    plt.show()

# Run all visualizations
shortest_path_visualization()
activity_selection_visualization()
huffman_coding_visualization()
compare_time_complexities()
