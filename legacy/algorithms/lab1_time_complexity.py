import numpy as np
import matplotlib.pyplot as plt
import time
import random
import seaborn as sns

def selection_sort(arr):
    """Selection Sort Algorithm"""
    for i in range(len(arr)):
        min_idx = i
        for j in range(i+1, len(arr)):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr

def bubble_sort(arr):
    """Bubble Sort Algorithm"""
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr

def insertion_sort(arr):
    """Insertion Sort Algorithm"""
    for i in range(1, len(arr)):
        key = arr[i]
        j = i-1
        while j >= 0 and arr[j] > key:
            arr[j+1] = arr[j]
            j -= 1
        arr[j+1] = key
    return arr

def merge_sort(arr):
    """Merge Sort Algorithm"""
    if len(arr) <= 1:
        return arr
    
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    
    return merge(left, right)

def merge(left, right):
    """Helper function for merge sort"""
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

def heapify(arr, n, i):
    """Heapify function for Heap Sort"""
    largest = i
    left = 2 * i + 1
    right = 2 * i + 2

    if left < n and arr[left] > arr[largest]:
        largest = left

    if right < n and arr[right] > arr[largest]:
        largest = right

    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        heapify(arr, n, largest)

def heap_sort(arr):
    """Heap Sort Algorithm"""
    n = len(arr)
    
    # Build max heap
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)
    
    # Extract elements
    for i in range(n-1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        heapify(arr, i, 0)
    
    return arr

def quick_sort(arr):
    """Quick Sort Algorithm"""
    if len(arr) <= 1:
        return arr
    
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    return quick_sort(left) + middle + quick_sort(right)


def analyze_sorting_algorithms(input_sizes=[10000], num_trials=10):
    """
    Analyze time complexity of sorting algorithms
    """
    sorting_algorithms = {
        'Selection Sort': selection_sort,
        'Bubble Sort': bubble_sort,
        'Insertion Sort': insertion_sort,
        'Merge Sort': merge_sort,
        'Heap Sort': heap_sort,
        'Quick Sort': quick_sort
    }
    
    results = {name: [] for name in sorting_algorithms.keys()}
    
    for size in input_sizes:
        print(f"\nAnalyzing algorithms for input size: {size}")
        
        for name, algorithm in sorting_algorithms.items():
            trial_times = []
            
            for _ in range(num_trials):
                # Generate random array
                arr = [random.randint(0, 100000) for _ in range(size)]
                
                # Measure sorting time
                start_time = time.time()
                algorithm(arr.copy())
                end_time = time.time()
                
                trial_times.append(end_time - start_time)
            
            # Calculate average time and standard deviation
            avg_time = np.mean(trial_times)
            std_time = np.std(trial_times)
            results[name].append({
                'avg_time': avg_time, 
                'std_time': std_time, 
                'input_size': size,
                'trial_times': trial_times
            })
            print(f"{name}: {avg_time:.4f} ± {std_time:.4f} seconds")
    
    return results

def plot_time_complexity(results, input_sizes):
    """
    Create multiple visualizations for sorting algorithm performance
    """
    # 1. Log-scale Time Complexity Plot
    plt.figure(figsize=(10, 6))
    for name, data in results.items():
        times = [entry['avg_time'] for entry in data]
        plt.plot(input_sizes, times, marker='o', label=name)
    plt.title('Measured Time Complexity (Log Scale)')
    plt.xlabel('Input Size')
    plt.ylabel('Average Time (seconds)')
    plt.legend()
    plt.xscale('log')
    plt.yscale('log')
    plt.grid(True)
    plt.tight_layout()

    # 2. Bar Chart with Error Bars
    plt.figure(figsize=(10, 6))
    names = list(results.keys())
    times = [results[name][0]['avg_time'] for name in names]
    std_times = [results[name][0]['std_time'] for name in names]
    
    plt.bar(names, times, yerr=std_times, capsize=10)
    plt.title('Algorithm Performance Comparison')
    plt.xlabel('Algorithm')
    plt.ylabel('Average Time (seconds)')
    plt.xticks(rotation=45)
    plt.tight_layout()

    # 3. Violin Plot of Time Distributions
    plt.figure(figsize=(10, 6))
    violin_data = [
        results[name][0]['trial_times']
        for name in names
    ]
    plt.violinplot(violin_data, showmeans=True, showextrema=True, showmedians=True)
    plt.title('Time Distribution Across Trials')
    plt.xlabel('Algorithms')
    plt.ylabel('Execution Time (seconds)')
    plt.xticks(range(1, len(names)+1), names, rotation=45)
    plt.tight_layout()

    # 4. Heatmap of Time Complexities
    plt.figure(figsize=(10, 6))
    times_matrix = np.array([
        [results[name][i]['avg_time'] for i in range(len(input_sizes))]
        for name in names
    ])
    sns.heatmap(times_matrix, annot=True, cmap='YlGnBu', 
                xticklabels=input_sizes, yticklabels=names)
    plt.title('Time Complexity Heatmap')
    plt.xlabel('Input Size')
    plt.ylabel('Algorithms')
    plt.tight_layout()

    # 5. Theoretical vs Measured Time Complexity
    plt.figure(figsize=(12, 6))
    
    # Theoretical time complexities (worst case)
    theoretical_complexities = {
        'Selection Sort': lambda n: n**2,
        'Bubble Sort': lambda n: n**2,
        'Insertion Sort': lambda n: n**2,
        'Merge Sort': lambda n: n * np.log2(n),
        'Heap Sort': lambda n: n * np.log2(n),
        'Quick Sort': lambda n: n**2  # Worst case, average is n*log(n)
    }
    
    plt.subplot(1, 2, 1)
    for name, data in results.items():
        times = [entry['avg_time'] for entry in data]
        plt.plot(input_sizes, times, marker='o', label=f'Measured {name}')
    plt.title('Measured Time Complexity')
    plt.xlabel('Input Size')
    plt.ylabel('Average Time (seconds)')
    plt.legend()
    plt.xscale('log')
    plt.yscale('log')
    plt.grid(True)
    
    plt.subplot(1, 2, 2)
    for name, complexity_func in theoretical_complexities.items():
        theoretical_times = [complexity_func(n) / (10**5) for n in input_sizes]
        plt.plot(input_sizes, theoretical_times, marker='o', label=f'Theoretical {name}')
    plt.title('Theoretical Time Complexity')
    plt.xlabel('Input Size')
    plt.ylabel('Theoretical Complexity')
    plt.legend()
    plt.xscale('log')
    plt.yscale('log')
    plt.grid(True)
    
    plt.tight_layout()

    # 6. Comparative Performance Boxplot
    plt.figure(figsize=(10, 6))
    boxplot_data = [
        results[name][0]['trial_times']
        for name in names
    ]
    plt.boxplot(boxplot_data, tick_labels=names)
    plt.title('Performance Variability')
    plt.xlabel('Algorithms')
    plt.ylabel('Execution Time (seconds)')
    plt.xticks(rotation=45)
    plt.tight_layout()

    # Show all plots
    plt.show()

def main():
    # Test input sizes
    input_sizes = [1000, 5000, 10000, 20000, 30000]
    num_trials = 10
    
    # Analyze sorting algorithms
    results = analyze_sorting_algorithms(input_sizes, num_trials)
    
    # Plot results
    plot_time_complexity(results, input_sizes)

if __name__ == "__main__":
    main()