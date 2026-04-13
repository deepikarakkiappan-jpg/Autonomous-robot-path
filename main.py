import tkinter as tk
import random
from agent import a_star_generator

CELL_SIZE = 25
COLS = 30
ROWS = 20

class RobotSimApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Autonomous Robot Pathfinding (A*)")
        self.root.configure(bg="#f0f0f0")
        
        self.header = tk.Label(root, text="Autonomous Robot A* Simulator", font=("Helvetica", 16, "bold"), bg="#f0f0f0")
        self.header.pack(pady=10)
        
        self.canvas = tk.Canvas(root, width=COLS*CELL_SIZE, height=ROWS*CELL_SIZE, bg="white", highlightthickness=1, highlightbackground="#ccc")
        self.canvas.pack(pady=5, padx=20)
        
        self.btn_frame = tk.Frame(root, bg="#f0f0f0")
        self.btn_frame.pack(pady=10)
        
        self.start_btn = tk.Button(self.btn_frame, text="Start Pathfinding", font=("Helvetica", 11), bg="#4CAF50", fg="white", command=self.start_pathfinding, width=15)
        self.start_btn.pack(side=tk.LEFT, padx=10)

        self.reset_btn = tk.Button(self.btn_frame, text="Generate New Maze", font=("Helvetica", 11), bg="#2196F3", fg="white", command=self.reset_grid, width=18)
        self.reset_btn.pack(side=tk.LEFT, padx=10)
        
        self.status = tk.Label(root, text="Status: Ready", font=("Helvetica", 10), bg="#f0f0f0", fg="#333")
        self.status.pack(pady=5)

        self.reset_grid()

    def reset_grid(self):
        self.canvas.delete("all")
        self.start = (1, 1)
        self.target = (COLS-2, ROWS-2)
        self.obstacles = set()
        
        # Generate random obstacles
        for i in range(COLS):
            for j in range(ROWS):
                if (i, j) != self.start and (i, j) != self.target:
                    # 25% chance of being an obstacle
                    if random.random() < 0.25:
                        self.obstacles.add((i, j))
                        
        self.draw_grid()
        self.status.config(text="Status: Maze Generated. Ready.", fg="black")
        self.start_btn.config(state=tk.NORMAL)

    def draw_grid(self):
        for i in range(COLS):
            for j in range(ROWS):
                x1 = i * CELL_SIZE
                y1 = j * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                
                color = "white"
                outline = "#eee"
                
                if (i, j) == self.start:
                    color = "#FF9800" # Robot (Start)
                elif (i, j) == self.target:
                    color = "#4CAF50" # Target (End)
                elif (i, j) in self.obstacles:
                    color = "#607D8B" # Obstacle (Wall)
                    
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=outline, tags=str((i,j)))
                
    def color_cell(self, cell, color):
        if cell != self.start and cell != self.target:
            x1 = cell[0] * CELL_SIZE
            y1 = cell[1] * CELL_SIZE
            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#eee", tags="path_viz")
            self.root.update_idletasks()
            
    def start_pathfinding(self):
        self.start_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.DISABLED)
        self.status.config(text="Status: Finding Path...", fg="blue")
        
        # Clear previous path visualization tags, keep base grid
        self.canvas.delete("path_viz")
        self.root.update_idletasks()
        
        # Set up generator
        generator = a_star_generator(COLS, ROWS, self.start, self.target, self.obstacles)
        self.process_step(generator)
        
    def process_step(self, generator):
        try:
            step = next(generator)
            if step['type'] == 'current':
                # Light blue for actively explored nodes
                self.color_cell(step['node'], "#B3E5FC")
                self.root.after(10, self.process_step, generator)
            elif step['type'] == 'open':
                # Light green for newly discovered nodes in the queue
                self.color_cell(step['node'], "#C8E6C9")
                self.root.after(0, self.process_step, generator)
            elif step['type'] == 'path':
                # Gold for the final found path
                for node in step['path']:
                    if node != self.start and node != self.target:
                        self.color_cell(node, "#FFD700")
                self.status.config(text="Status: Path Found! Target Reached.", fg="green")
                self.start_btn.config(state=tk.NORMAL)
                self.reset_btn.config(state=tk.NORMAL)
            elif step['type'] == 'no_path':
                self.status.config(text="Status: No Path Possible! Robot is blocked.", fg="red")
                self.start_btn.config(state=tk.NORMAL)
                self.reset_btn.config(state=tk.NORMAL)
        except StopIteration:
            pass

if __name__ == "__main__":
    root = tk.Tk()
    app = RobotSimApp(root)
    root.mainloop()
