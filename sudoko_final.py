


import tkinter as tk
from tkinter import ttk
import random
import copy
from tkinter import messagebox

class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Game")
        self.current_board = None
        self.solved_board = None
        self.cells = {}
        self.selected_cell = None
        
        # Configure style
        self.style = ttk.Style()
        self.style.configure('Bold.TLabel', font=('Helvetica', 12, 'bold'))
        self.style.configure('Normal.TLabel', font=('Helvetica', 12))
        
        # Main frame
        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Difficulty selection
        self.difficulty_frame = ttk.Frame(self.main_frame)
        self.difficulty_frame.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        ttk.Label(self.difficulty_frame, text="Difficulty:", style='Bold.TLabel').grid(row=0, column=0, padx=5)
        self.difficulty_var = tk.StringVar(value='medium')
        difficulties = ['easy', 'medium', 'hard', 'expert']
        self.difficulty_menu = ttk.Combobox(self.difficulty_frame, textvariable=self.difficulty_var, values=difficulties, state='readonly', width=10)
        self.difficulty_menu.grid(row=0, column=1, padx=5)
        
        # Game board frame
        self.board_frame = ttk.Frame(self.main_frame)
        self.board_frame.grid(row=1, column=0, padx=10)
        
        # Create the 9x9 grid of entry widgets
        self.create_board()
        
        # Buttons frame
        self.button_frame = ttk.Frame(self.main_frame)
        self.button_frame.grid(row=1, column=1, padx=10)
        
        # Number buttons (1-9)
        self.numbers_frame = ttk.Frame(self.button_frame)
        self.numbers_frame.pack(pady=10)
        
        # Create number buttons in a 3x3 grid
        for i in range(9):
            row, col = divmod(i, 3)
            btn = ttk.Button(self.numbers_frame, text=str(i + 1),
                           command=lambda x=i+1: self.enter_number(x))
            btn.grid(row=row, column=col, padx=2, pady=2)
        
        # Control buttons
        ttk.Button(self.button_frame, text="New Game", command=self.new_game).pack(pady=5)
        ttk.Button(self.button_frame, text="Check Solution", command=self.check_solution).pack(pady=5)
        ttk.Button(self.button_frame, text="Show Solution", command=self.show_solution).pack(pady=5)
        ttk.Button(self.button_frame, text="Clear Board", command=self.clear_board).pack(pady=5)
        
        # Start new game
        self.new_game()

    def create_board(self):
        """Create the 9x9 grid of cells"""
        for i in range(9):
            for j in range(9):
                cell_frame = ttk.Frame(
                    self.board_frame,
                    borderwidth=1,
                    relief='solid'
                )
                cell_frame.grid(row=i, column=j, padx=1, pady=1, sticky="nsew")
                cell_frame.grid_propagate(False)
                cell_frame.configure(width=50, height=50)
                
                cell = ttk.Label(
                    cell_frame,
                    text="",
                    style='Normal.TLabel',
                    anchor="center",
                    background='white'
                )
                cell.grid(row=0, column=0, sticky="nsew")
                cell_frame.grid_columnconfigure(0, weight=1)
                cell_frame.grid_rowconfigure(0, weight=1)
                
                # Bind click event
                cell.bind('<Button-1>', lambda e, row=i, col=j: self.cell_clicked(row, col))
                
                # Add thick borders for 3x3 boxes
                if i % 3 == 0 and i != 0:
                    cell_frame.grid(pady=(3, 1))
                if j % 3 == 0 and j != 0:
                    cell_frame.grid(padx=(3, 1))
                
                self.cells[(i, j)] = cell

    def cell_clicked(self, row, col):
        """Handle cell click event"""
        # Deselect previously selected cell
        if self.selected_cell is not None:
            old_row, old_col = self.selected_cell
            self.cells[(old_row, old_col)].configure(background='white')
        
        # Select new cell
        self.selected_cell = (row, col)
        self.cells[(row, col)].configure(background='lightblue')

    def enter_number(self, number):
        """Enter a number in the selected cell"""
        if self.selected_cell is None:
            return
        
        row, col = self.selected_cell
        # Only allow editing of non-original cells
        if self.current_board[row][col] == 0:
            self.cells[(row, col)].configure(text=str(number))
            self.current_board[row][col] = number

    def new_game(self):
        """Start a new game with selected difficulty"""
        self.current_board, self.solved_board = generate_initial_board(self.difficulty_var.get())
        self.update_board_display()

    def update_board_display(self):
        """Update the display of the board"""
        for i in range(9):
            for j in range(9):
                value = self.current_board[i][j]
                cell = self.cells[(i, j)]
                if value != 0:
                    cell.configure(text=str(value), style='Bold.TLabel')
                else:
                    cell.configure(text="", style='Normal.TLabel')
                cell.configure(background='white')
        self.selected_cell = None

    def check_solution(self):
        """Check if the current board matches the solution"""
        for i in range(9):
            for j in range(9):
                if self.current_board[i][j] != self.solved_board[i][j]:
                    messagebox.showinfo("Result", "Not correct yet. Keep trying!")
                    return
        messagebox.showinfo("Congratulations!", "You solved the puzzle correctly!")

    def show_solution(self):
        """Show the solution"""
        response = messagebox.askyesno("Show Solution", "Are you sure you want to see the solution?")
        if response:
            self.current_board = copy.deepcopy(self.solved_board)
            self.update_board_display()

    def clear_board(self):
        """Clear all user-entered numbers"""
        self.current_board = [[0 if self.current_board[i][j] != self.solved_board[i][j] 
                             else self.current_board[i][j] for j in range(9)] for i in range(9)]
        self.update_board_display()

# Your existing Sudoku logic functions go here
def find_empty(board):
    """Find an empty cell in the board (represented by 0)"""
    for i in range(len(board)):
        for j in range(len(board[0])):
            if board[i][j] == 0:
                return (i, j)
    return None

def is_valid(board, num, pos):
    """Check if the number can be placed in the given position"""
    # Check row
    for j in range(len(board[0])):
        if board[pos[0]][j] == num and pos[1] != j:
            return False
    
    # Check column
    for i in range(len(board)):
        if board[i][pos[1]] == num and pos[0] != i:
            return False
    
    # Check 3x3 box
    box_x = pos[1] // 3
    box_y = pos[0] // 3
    
    for i in range(box_y * 3, box_y * 3 + 3):
        for j in range(box_x * 3, box_x * 3 + 3):
            if board[i][j] == num and (i, j) != pos:
                return False
    
    return True

def solve(board):
    """Solve the Sudoku board using backtracking"""
    empty = find_empty(board)
    if not empty:
        return True
    
    row, col = empty
    
    for num in range(1, 10):
        if is_valid(board, num, (row, col)):
            board[row][col] = num
            
            if solve(board):
                return True
            
            board[row][col] = 0
    
    return False

def generate_initial_board(difficulty='medium'):
    """Generate a random initial Sudoku board with specified difficulty"""
    cells_to_remove = {
        'easy': 40,
        'medium': 45,
        'hard': 50,
        'expert': 55
    }.get(difficulty, 45)
    
    board = [[0 for _ in range(9)] for _ in range(9)]
    
    # Fill diagonal 3x3 boxes
    for i in range(0, 9, 3):
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        for row in range(3):
            for col in range(3):
                board[row + i][col + i] = numbers[row * 3 + col]
    
    solve(board)
    solved_board = copy.deepcopy(board)
    
    # Remove cells to create the puzzle
    positions = [(i, j) for i in range(9) for j in range(9)]
    cells_to_remove = min(cells_to_remove, len(positions))
    cells_to_remove_positions = random.sample(positions, cells_to_remove)
    
    for pos in cells_to_remove_positions:
        board[pos[0]][pos[1]] = 0
    
    return board, solved_board

def main():
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()


