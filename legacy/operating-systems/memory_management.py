import tkinter as tk
from tkinter import messagebox, simpledialog
import tkinter.ttk as ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class MemoryManagement:
    def __init__(self, total_size):
        self.total_size = total_size
        self.memory = [None] * total_size
        self.processes = {}
        self.allocation_attempts = 0
        self.successful_allocations = 0
        self.algorithm_efficiency = {}

    def display_memory(self):
        memory_status = "Memory Allocation:\n"
        for i in range(self.total_size):
            if self.memory[i] is None:
                memory_status += f"[{i}]: Free\n"
            else:
                memory_status += f"[{i}]: Process {self.memory[i]}\n"
        return memory_status

    def visualize_memory(self):
        data = ['Free' if x is None else f'P{x}' for x in self.memory]
        fig, ax = plt.subplots(figsize=(10, 2))
        ax.bar(range(self.total_size), [1] * self.total_size, color=['blue' if x == 'Free' else 'red' for x in data])
        ax.set_yticks([])
        ax.grid(False)
        ax.spines['top'].set_visible(False)
        for i, txt in enumerate(range(self.total_size)):
            ax.text(i, 0, str(txt), ha='center', va='bottom', fontsize=7, color='black')
        return fig

    def calculate_fragmentation(self):
        free_blocks = 0
        free_size = 0
        for i in range(self.total_size):
            if self.memory[i] is None:
                free_blocks += 1
                if free_blocks > 1:
                    free_size += 1
                else:
                    free_size = 1
            else:
                free_blocks = 0

        fragmentation = 0
        if self.total_size > 0:
            fragmentation = (free_size / self.total_size) * 100

        return fragmentation

class FixedSizePartitioning(MemoryManagement):
    def __init__(self, total_size, partition_size):
        super().__init__(total_size)
        self.partition_size = partition_size
        self.partitions = [None] * (total_size // partition_size)

    def allocate(self, process_id, size, strategy='first_fit'):
        if size > self.partition_size:
            messagebox.showerror("Error", f"Process {process_id} requires more memory than partition size.")
            return False

        if strategy == 'first_fit':
            for i in range(len(self.partitions)):
                if self.partitions[i] is None:
                    self.partitions[i] = process_id
                    start = i * self.partition_size
                    end = start + size
                    for j in range(start, end):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((start, end))
                    else:
                        self.processes[process_id] = [(start, end)]
                    return True
        elif strategy == 'best_fit':
            best_fit_index = -1
            best_fit_size = float('inf')
            for i in range(len(self.partitions)):
                if self.partitions[i] is None:
                    if self.partition_size - size < best_fit_size:
                        best_fit_size = self.partition_size - size
                        best_fit_index = i
            if best_fit_index != -1:
                self.partitions[best_fit_index] = process_id
                start = best_fit_index * self.partition_size
                end = start + size
                for j in range(start, end):
                    self.memory[j] = process_id
                if process_id in self.processes:
                    self.processes[process_id].append((start, end))
                else:
                    self.processes[process_id] = [(start, end)]
                return True
        elif strategy == 'next_fit':
            last_index = 0
            for i in range(last_index, len(self.partitions)):
                if self.partitions[i] is None:
                    self.partitions[i] = process_id
                    start = i * self.partition_size
                    end = start + size
                    for j in range(start, end):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((start, end))
                    else:
                        self.processes[process_id] = [(start, end)]
                    last_index = i
                    return True
            for i in range(0, last_index):
                if self.partitions[i] is None:
                    self.partitions[i] = process_id
                    start = i * self.partition_size
                    end = start + size
                    for j in range(start, end):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((start, end))
                    else:
                        self.processes[process_id] = [(start, end)]
                    last_index = i
                    return True

        messagebox.showerror("Error", f"Failed to allocate memory for Process {process_id}")
        return False

    def deallocate(self, process_id):
        if process_id in self.processes:
            allocations = self.processes.pop(process_id)
            for start, end in allocations:
                for j in range(start, end):
                    self.memory[j] = None
                partition_index = start // self.partition_size
                self.partitions[partition_index] = None
        else:
            messagebox.showerror("Error", f"Process {process_id} not found in memory.")

class UnequalSizePartitioning(MemoryManagement):
    def __init__(self, total_size, partition_sizes):
        super().__init__(total_size)
        self.partition_sizes = partition_sizes
        self.partitions = [None] * len(partition_sizes)
        self.partition_offsets = []
        offset = 0
        for size in partition_sizes:
            self.partition_offsets.append(offset)
            offset += size

    def allocate(self, process_id, size, strategy='first_fit'):
        if size > max(self.partition_sizes):
            messagebox.showerror("Error", f"Process {process_id} requires more memory than any partition size.")
            return False

        if strategy == 'first_fit':
            for i in range(len(self.partition_sizes)):
                if self.partitions[i] is None and size <= self.partition_sizes[i]:
                    self.partitions[i] = process_id
                    start = self.partition_offsets[i]
                    end = start + size
                    for j in range(start, end):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((start, end))
                    else:
                        self.processes[process_id] = [(start, end)]
                    return True
        elif strategy == 'best_fit':
            best_fit_index = -1
            best_fit_size = float('inf')
            for i in range(len(self.partition_sizes)):
                if self.partitions[i] is None and self.partition_sizes[i] >= size:
                    if self.partition_sizes[i] - size < best_fit_size:
                        best_fit_size = self.partition_sizes[i] - size
                        best_fit_index = i
            if best_fit_index != -1:
                self.partitions[best_fit_index] = process_id
                start = self.partition_offsets[best_fit_index]
                end = start + size
                for j in range(start, end):
                    self.memory[j] = process_id
                if process_id in self.processes:
                    self.processes[process_id].append((start, end))
                else:
                    self.processes[process_id] = [(start, end)]
                return True
        elif strategy == 'next_fit':
            last_index = 0
            for i in range(last_index, len(self.partition_sizes)):
                if self.partitions[i] is None and size <= self.partition_sizes[i]:
                    self.partitions[i] = process_id
                    start = self.partition_offsets[i]
                    end = start + size
                    for j in range(start, end):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((start, end))
                    else:
                        self.processes[process_id] = [(start, end)]
                    last_index = i
                    return True
            for i in range(0, last_index):
                if self.partitions[i] is None and size <= self.partition_sizes[i]:
                    self.partitions[i] = process_id
                    start = self.partition_offsets[i]
                    end = start + size
                    for j in range(start, end):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((start, end))
                    else:
                        self.processes[process_id] = [(start, end)]
                    last_index = i
                    return True

        messagebox.showerror("Error", f"Failed to allocate memory for Process {process_id}")
        return False

    def deallocate(self, process_id):
        if process_id in self.processes:
            allocations = self.processes.pop(process_id)
            for start, end in allocations:
                for j in range(start, end):
                    self.memory[j] = None
                partition_index = next(i for i, offset in enumerate(self.partition_offsets) if offset == start)
                self.partitions[partition_index] = None
        else:
            messagebox.showerror("Error", f"Process {process_id} not found in memory.")

class Paging(MemoryManagement):
    def __init__(self, total_size, page_size):
        super().__init__(total_size)
        self.page_size = page_size
        self.pages = [None] * (total_size // page_size)

    def allocate(self, process_id, size, strategy='first_fit'):
        num_pages = (size + self.page_size - 1) // self.page_size
        allocated_pages = []

        if strategy == 'first_fit':
            for i in range(len(self.pages)):
                if len(allocated_pages) == num_pages:
                    break
                if self.pages[i] is None:
                    self.pages[i] = process_id
                    allocated_pages.append(i)

        elif strategy == 'best_fit':
            free_pages = [i for i, x in enumerate(self.pages) if x is None]
            free_page_groups = []
            current_group = []

            for page in free_pages:
                if current_group and page != current_group[-1] + 1:
                    free_page_groups.append(current_group)
                    current_group = []
                current_group.append(page)
            if current_group:
                free_page_groups.append(current_group)

            best_fit_group = min([g for g in free_page_groups if len(g) >= num_pages], key=len, default=None)
            if best_fit_group:
                allocated_pages = best_fit_group[:num_pages]

        elif strategy == 'next_fit':
            last_index = 0
            for i in range(last_index, len(self.pages)):
                if len(allocated_pages) == num_pages:
                    break
                if self.pages[i] is None:
                    self.pages[i] = process_id
                    allocated_pages.append(i)
                    last_index = i

            if len(allocated_pages) < num_pages:
                for i in range(0, last_index):
                    if len(allocated_pages) == num_pages:
                        break
                    if self.pages[i] is None:
                        self.pages[i] = process_id
                        allocated_pages.append(i)
                        last_index = i

        if len(allocated_pages) == num_pages:
            for page in allocated_pages:
                start = page * self.page_size
                end = min(start + self.page_size, self.total_size)
                for j in range(start, end):
                    self.memory[j] = process_id
            if process_id in self.processes:
                self.processes[process_id].extend([(page * self.page_size, min((page + 1) * self.page_size, self.total_size)) for page in allocated_pages])
            else:
                self.processes[process_id] = [(page * self.page_size, min((page + 1) * self.page_size, self.total_size)) for page in allocated_pages]
            return True

        messagebox.showerror("Error", f"Failed to allocate memory for Process {process_id}")
        return False

    def deallocate(self, process_id):
        if process_id in self.processes:
            allocations = self.processes.pop(process_id)
            for start, end in allocations:
                for j in range(start, end):
                    self.memory[j] = None
                page_index = start // self.page_size
                self.pages[page_index] = None
        else:
            messagebox.showerror("Error", f"Process {process_id} not found in memory.")

class Segmentation(MemoryManagement):
    def __init__(self, total_size):
        super().__init__(total_size)

    def allocate(self, process_id, segment_sizes, strategy='first_fit'):
        allocated_segments = []
        for size in segment_sizes:
            allocated = False
            for i in range(self.total_size - size + 1):
                if all(x is None for x in self.memory[i:i+size]):
                    for j in range(i, i+size):
                        self.memory[j] = process_id
                    allocated_segments.append((i, i+size))
                    allocated = True
                    break
            if not allocated:
                for start, end in allocated_segments:
                    for j in range(start, end):
                        self.memory[j] = None
                messagebox.showerror("Error", f"Failed to allocate memory for Process {process_id}")
                return False

        if process_id in self.processes:
            self.processes[process_id].extend(allocated_segments)
        else:
            self.processes[process_id] = allocated_segments
        return True

    def deallocate(self, process_id):
        if process_id in self.processes:
            allocations = self.processes.pop(process_id)
            for start, end in allocations:
                for j in range(start, end):
                    self.memory[j] = None
        else:
            messagebox.showerror("Error", f"Process {process_id} not found in memory.")

class DynamicPartitioning(MemoryManagement):
    def __init__(self, total_size):
        super().__init__(total_size)

    def allocate(self, process_id, size, strategy='first_fit'):
        if size > self.total_size:
            messagebox.showerror("Error", f"Process {process_id} requires more memory than available.")
            return False

        if strategy == 'first_fit':
            for i in range(self.total_size - size + 1):
                if all(x is None for x in self.memory[i:i+size]):
                    for j in range(i, i+size):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((i, i+size))
                    else:
                        self.processes[process_id] = [(i, i+size)]
                    return True
        elif strategy == 'best_fit':
            best_fit_start = -1
            best_fit_size = float('inf')
            for i in range(self.total_size - size + 1):
                if all(x is None for x in self.memory[i:i+size]):
                    hole_size = len([x for x in self.memory[i:] if x is None])
                    if hole_size < best_fit_size:
                        best_fit_size = hole_size
                        best_fit_start = i
            if best_fit_start != -1:
                for j in range(best_fit_start, best_fit_start+size):
                    self.memory[j] = process_id
                if process_id in self.processes:
                    self.processes[process_id].append((best_fit_start, best_fit_start+size))
                else:
                    self.processes[process_id] = [(best_fit_start, best_fit_start+size)]
                return True
        elif strategy == 'next_fit':
            last_index = 0
            for i in range(last_index, self.total_size - size + 1):
                if all(x is None for x in self.memory[i:i+size]):
                    for j in range(i, i+size):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((i, i+size))
                    else:
                        self.processes[process_id] = [(i, i+size)]
                    last_index = i
                    return True
            for i in range(0, last_index):
                if all(x is None for x in self.memory[i:i+size]):
                    for j in range(i, i+size):
                        self.memory[j] = process_id
                    if process_id in self.processes:
                        self.processes[process_id].append((i, i+size))
                    else:
                        self.processes[process_id] = [(i, i+size)]
                    last_index = i
                    return True

        messagebox.showerror("Error", f"Failed to allocate memory for Process {process_id}")
        return False

    def deallocate(self, process_id):
        if process_id in self.processes:
            allocations = self.processes.pop(process_id)
            for start, end in allocations:
                for j in range(start, end):
                    self.memory[j] = None
        else:
            messagebox.showerror("Error", f"Process {process_id} not found in memory.")

class BuddySystem(MemoryManagement):
    def __init__(self, total_size):
        super().__init__(total_size)
        self.buddy_tree = {total_size: [None]}
        self.process_map = {}

    def allocate(self, process_id, size, strategy='first_fit'):
        actual_size = 2 ** ((size - 1).bit_length())
        if actual_size > self.total_size:
            messagebox.showerror("Error", f"Process {process_id} requires more memory than available.")
            return False

        allocation = self._allocate_buddy(actual_size, process_id)
        if allocation:
            start = allocation
            end = start + actual_size
            for i in range(start, end):
                self.memory[i] = process_id
            self.process_map[process_id] = (start, end)
            return True
        else:
            messagebox.showerror("Error", f"Failed to allocate memory for Process {process_id}")
            return False

    def _allocate_buddy(self, size, process_id):
        if size not in self.buddy_tree:
            self.buddy_tree[size] = []

        for i, block in enumerate(self.buddy_tree[size]):
            if block is None:
                self.buddy_tree[size][i] = process_id
                return i * size

        if size * 2 <= self.total_size:
            if size * 2 not in self.buddy_tree:
                self.buddy_tree[size * 2] = [None]
            parent_block = self._allocate_buddy(size * 2, process_id)
            if parent_block is not None:
                self.buddy_tree[size].extend([None, None])
                self.buddy_tree[size][parent_block // size] = process_id
                return parent_block
        return None

    def deallocate(self, process_id):
        if process_id in self.process_map:
            start, end = self.process_map.pop(process_id)
            size = end - start
            for i in range(start, end):
                self.memory[i] = None
            self._deallocate_buddy(size, process_id)
        else:
            messagebox.showerror("Error", f"Process {process_id} not found in memory.")

    def _deallocate_buddy(self, size, process_id):
        for i, block in enumerate(self.buddy_tree[size]):
            if block == process_id:
                self.buddy_tree[size][i] = None
                return

        if size * 2 <= self.total_size:
            self._deallocate_buddy(size * 2, process_id)

class MemoryManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Management Simulation")
        self.memory_manager = None

        self.setup_ui()

    def setup_ui(self):
        self.memory_type_var = tk.StringVar(value="Fixed-size Partitioning")
        self.strategy_var = tk.StringVar(value="first_fit")

        memory_type_label = tk.Label(self.root, text="Memory Management Type:")
        memory_type_label.pack()
        memory_type_menu = ttk.Combobox(self.root, textvariable=self.memory_type_var)
        memory_type_menu['values'] = ["Fixed-size Partitioning", "Unequal-size Partitioning", "Paging", "Segmentation", "Dynamic Partitioning", "Buddy System"]
        memory_type_menu.pack()

        strategy_label = tk.Label(self.root, text="Allocation Strategy:")
        strategy_label.pack()
        strategy_menu = ttk.Combobox(self.root, textvariable=self.strategy_var)
        strategy_menu['values'] = ["first_fit", "next_fit", "best_fit"]
        strategy_menu.pack()

        setup_button = tk.Button(self.root, text="Setup Memory", command=self.setup_memory)
        setup_button.pack()

        allocate_button = tk.Button(self.root, text="Allocate Memory", command=self.allocate_memory)
        allocate_button.pack()

        deallocate_button = tk.Button(self.root, text="Deallocate Memory", command=self.deallocate_memory)
        deallocate_button.pack()

        self.memory_display = tk.Text(self.root, height=20, width=50)
        self.memory_display.pack()

        visualize_button = tk.Button(self.root, text="Visualize Memory", command=self.visualize_memory)
        visualize_button.pack()

        self.memory_figure = None

    def setup_memory(self):
        memory_type = self.memory_type_var.get()
        total_size = simpledialog.askinteger("Input", "Enter total memory size:")
        if memory_type == "Fixed-size Partitioning":
            partition_size = simpledialog.askinteger("Input", "Enter partition size:")
            self.memory_manager = FixedSizePartitioning(total_size, partition_size)
        elif memory_type == "Unequal-size Partitioning":
            partition_sizes = simpledialog.askstring("Input", "Enter partition sizes (comma-separated):")
            partition_sizes = list(map(int, partition_sizes.split(',')))
            self.memory_manager = UnequalSizePartitioning(total_size, partition_sizes)
        elif memory_type == "Paging":
            page_size = simpledialog.askinteger("Input", "Enter page size:")
            self.memory_manager = Paging(total_size, page_size)
        elif memory_type == "Segmentation":
            self.memory_manager = Segmentation(total_size)
        elif memory_type == "Dynamic Partitioning":
            self.memory_manager = DynamicPartitioning(total_size)
        elif memory_type == "Buddy System":
            self.memory_manager = BuddySystem(total_size)

        self.update_memory_display()

    def allocate_memory(self):
        process_id = simpledialog.askinteger("Input", "Enter process ID:")
        memory_type = self.memory_type_var.get()
        strategy = self.strategy_var.get()

        if memory_type == "Fixed-size Partitioning" or memory_type == "Dynamic Partitioning":
            size = simpledialog.askinteger("Input", "Enter memory size:")
            self.memory_manager.allocate(process_id, size, strategy)
        elif memory_type == "Unequal-size Partitioning":
            size = simpledialog.askinteger("Input", "Enter memory size:")
            self.memory_manager.allocate(process_id, size, strategy)
        elif memory_type == "Paging":
            size = simpledialog.askinteger("Input", "Enter memory size:")
            self.memory_manager.allocate(process_id, size, strategy)
        elif memory_type == "Segmentation":
            segment_sizes = simpledialog.askstring("Input", "Enter segment sizes (comma-separated):")
            segment_sizes = list(map(int, segment_sizes.split(',')))
            self.memory_manager.allocate(process_id, segment_sizes, strategy)
        elif memory_type == "Buddy System":
            size = simpledialog.askinteger("Input", "Enter memory size:")
            self.memory_manager.allocate(process_id, size, strategy)

        self.update_memory_display()

    def deallocate_memory(self):
        process_id = simpledialog.askinteger("Input", "Enter process ID:")
        self.memory_manager.deallocate(process_id)
        self.update_memory_display()

    def update_memory_display(self):
        memory_status = self.memory_manager.display_memory()
        self.memory_display.delete(1.0, tk.END)
        self.memory_display.insert(tk.END, memory_status)

    def visualize_memory(self):
        if self.memory_figure:
            plt.close(self.memory_figure)

        self.memory_figure = self.memory_manager.visualize_memory()
        canvas = FigureCanvasTkAgg(self.memory_figure, master=self.root)
        canvas.draw()
        canvas.get_tk_widget().pack()

if __name__ == "__main__":
    root = tk.Tk()
    app = MemoryManagerApp(root)
    root.mainloop()
