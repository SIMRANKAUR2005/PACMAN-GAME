import pygame
import sys
import random
from collections import deque
import heapq
import math

# Constants
TILE_SIZE = 24
ROWS = 15
COLS = 20
WIDTH = COLS * TILE_SIZE
HEIGHT = ROWS * TILE_SIZE

# Colors
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)

def generate_random_maze(rows, cols):
    """Generate a random maze using a modified depth-first search algorithm."""
    # Initialize maze with all walls
    maze = [['1' for _ in range(cols)] for _ in range(rows)]
    
    # Ensure outer walls remain intact
    for x in range(cols):
        maze[0][x] = '1'
        maze[rows-1][x] = '1'
    for y in range(rows):
        maze[y][0] = '1'
        maze[y][cols-1] = '1'
    
    # Starting position for Pacman (fixed to make sure it's accessible)
    start_y, start_x = 1, 1
    maze[start_y][start_x] = 'P'
    
    # Define the DFS starting point (different from Pacman for variety)
    start_cell = (random.randint(1, rows-2), random.randint(1, cols-2))
    if (start_cell[0], start_cell[1]) == (start_y, start_x):
        start_cell = (3, 3)  # Avoid starting on Pacman
    
    # Track visited cells
    visited = set([start_cell])
    stack = [start_cell]
    
    # DFS to carve paths
    while stack:
        current_y, current_x = stack[-1]
        
        # Get neighbors that haven't been visited
        neighbors = []
        for dy, dx in [(0, 2), (2, 0), (0, -2), (-2, 0)]:  # Check two cells away to create walls
            ny, nx = current_y + dy, current_x + dx
            if 1 <= ny < rows-1 and 1 <= nx < cols-1 and (ny, nx) not in visited:
                neighbors.append((ny, nx, dy//2, dx//2))
        
        if neighbors:
            # Choose a random neighbor
            next_y, next_x, wall_dy, wall_dx = random.choice(neighbors)
            
            # Remove the wall between current and next
            wall_y, wall_x = current_y + wall_dy, current_x + wall_dx
            maze[wall_y][wall_x] = '0'
            
            # Mark the next cell as path
            maze[next_y][next_x] = '0'
            
            # Add next cell to stack and visited
            stack.append((next_y, next_x))
            visited.add((next_y, next_x))
        else:
            # Backtrack
            stack.pop()
    
    # Ensure Pacman has a valid move
    maze[start_y][start_x+1] = '0'
    maze[start_y+1][start_x] = '0'
    
    # Add dots to all empty spaces 
    for y in range(rows):
        for x in range(cols):
            if maze[y][x] == '0':
                # 90% chance to be a regular dot, 10% chance to be empty
                if random.random() < 0.9:
                    maze[y][x] = 'D'  # Regular dots
                else:
                    maze[y][x] = '0'  # Empty space
    
    # Add power pellets at strategic locations
    power_pellet_count = random.randint(3, 6)  # Randomize number of power pellets
    
    # First add some at corners (if possible)
    corners = [(1, cols-2), (rows-2, 1), (rows-2, cols-2)]
    for y, x in corners:
        if maze[y][x] in ('0', 'D') and power_pellet_count > 0:
            maze[y][x] = '2'
            power_pellet_count -= 1
    
    # Then add remaining power pellets randomly
    attempts = 0
    while power_pellet_count > 0 and attempts < 100:
        y = random.randint(1, rows-2)
        x = random.randint(1, cols-2)
        if maze[y][x] in ('0', 'D') and (y != start_y or x != start_x):
            maze[y][x] = '2'
            power_pellet_count -= 1
        attempts += 1
    
    # Convert 2D list to strings for compatibility with existing code
    return [''.join(row) for row in maze]

# Generate the maze
MAZE = generate_random_maze(ROWS, COLS)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Random Pac-Man")
clock = pygame.time.Clock()

# Find Pac-Man start
pacman_x, pacman_y = 1, 1  # Default position
for y in range(ROWS):
    for x in range(COLS):
        if MAZE[y][x] == 'P':
            pacman_x, pacman_y = x, y
            break

pacman_dir = (0, 0)

# Track dots and score
dots = set()
score = 0
lives = 3

# Power pellets
power_pellets = set()
power_mode = False
power_timer = 0
POWER_MODE_DURATION = 7000  # 7 seconds of power mode

# Setup dots and power pellets
for y in range(ROWS):
    for x in range(COLS):
        if MAZE[y][x] == '2':
            power_pellets.add((x, y))
        elif MAZE[y][x] == 'D':
            dots.add((x, y))

def draw_maze():
    for y in range(ROWS):
        for x in range(COLS):
            if MAZE[y][x] == '1':
                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(screen, BLUE, rect)

def draw_pacman(x, y):
    center = (x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2)
    mouth_angle = 45  # Degrees
    start_angle = math.radians(mouth_angle)
    end_angle = math.radians(360 - mouth_angle)
    pygame.draw.arc(screen, YELLOW,
                    (center[0] - TILE_SIZE // 2, center[1] - TILE_SIZE // 2, TILE_SIZE, TILE_SIZE),
                    start_angle, end_angle, TILE_SIZE // 2)
    pygame.draw.circle(screen, YELLOW, center, TILE_SIZE // 2)

def is_wall(x, y):
    return MAZE[y][x] == '1'

def get_neighbors(x, y):
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    neighbors = []
    for dx, dy in directions:
        nx, ny = x + dx, y + dy
        if 0 <= nx < COLS and 0 <= ny < ROWS and not is_wall(nx, ny):
            neighbors.append((nx, ny))
    return neighbors

def heuristic(a, b):
    # Manhattan distance
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

class Ghost:
    def __init__(self, x, y, color, behavior):
        self.x = x
        self.y = y
        self.color = color
        self.behavior = behavior
        self.speed = 2 if behavior == "predict" else 1
        self.path = []
        self.frame_count = 0
        self.scatter_mode = False
        self.scatter_target = None
        self.scatter_counter = 0
        self.prev_dir = None  # Track previous direction
        # Initialize an empty path to prevent stopping
        if behavior in ["astar", "bfs", "predict"]:
            self.path = [(x, y)]

    def set_scatter_target(self):
        # Assign fixed scatter targets in the corners
        if self.color == RED:
            self.scatter_target = (COLS-2, 1)  # Top right
        elif self.color == (0, 255, 255):  # Cyan
            self.scatter_target = (1, 1)     # Top left
        elif self.color == (255, 105, 180):  # Pink
            self.scatter_target = (COLS-2, ROWS-2)  # Bottom right
        else:
            self.scatter_target = (1, ROWS-2)  # Bottom left

    def toggle_scatter_mode(self):
        self.scatter_mode = not self.scatter_mode
        if self.scatter_mode:
            self.set_scatter_target()
            self.scatter_counter = random.randint(20, 50)  # Stay in scatter for random duration

    def reverse_direction(self):
        """Reverse the ghost's direction by clearing path and setting new target"""
        self.path = []  # Clear current path to force recalculation

    def move(self, pacman_pos, pacman_dir=None):
        global power_mode
        
        self.frame_count += 1
        
        # Ghosts move more slowly in power mode
        if power_mode and self.frame_count % 3 != 0:
            return
        elif not power_mode and self.frame_count % self.speed != 0:
            return 

        # Manage scatter mode
        if self.scatter_mode:
            self.scatter_counter -= 1
            if self.scatter_counter <= 0:
                self.scatter_mode = False

        # Randomly enter scatter mode (5% chance per move if not already in scatter)
        if not self.scatter_mode and not power_mode and random.random() < 0.05:
            self.toggle_scatter_mode()

        # Determine target based on mode
        target = None
        
        if power_mode:
            # Run away from Pacman in power mode
            px, py = pacman_pos
            
            # Find opposite corner from Pacman as escape target
            if px < COLS // 2 and py < ROWS // 2:
                target = (COLS-2, ROWS-2)  # Bottom right
            elif px >= COLS // 2 and py < ROWS // 2:
                target = (1, ROWS-2)      # Bottom left
            elif px < COLS // 2 and py >= ROWS // 2:
                target = (COLS-2, 1)      # Top right
            else:
                target = (1, 1)           # Top left
        elif self.scatter_mode:
            target = self.scatter_target
        else:
            target = pacman_pos

        # Calculate path based on behavior
        if self.behavior == "astar":
            if len(self.path) <= 1 or self.frame_count % 5 == 0:  # Recalculate path more frequently
                self.path = self.astar((self.x, self.y), target)
                if not self.path or len(self.path) <= 1:  # If no path found, add current position to prevent stopping
                    self.random_move()
                    return
            self.follow_path()
        elif self.behavior == "bfs":
            if len(self.path) <= 1 or self.frame_count % 5 == 0:  # Recalculate path more frequently
                self.path = self.bfs((self.x, self.y), target)
                if not self.path or len(self.path) <= 1:  # If no path found, add current position to prevent stopping
                    self.random_move()
                    return
            self.follow_path()
        elif self.behavior == "predict":
            if len(self.path) <= 1 or self.frame_count % 5 == 0:  # Recalculate path more frequently
                if not self.scatter_mode and not power_mode and pacman_dir is not None:
                    predicted = self.predict_pacman(pacman_pos, pacman_dir)
                    self.path = self.astar((self.x, self.y), predicted)
                else:
                    self.path = self.astar((self.x, self.y), target)
                if not self.path or len(self.path) <= 1:  # If no path found, add current position to prevent stopping
                    self.random_move()
                    return
            self.follow_path()

    def random_move(self):
        """Move randomly when no path is available"""
        neighbors = get_neighbors(self.x, self.y)
        if neighbors:
            self.x, self.y = random.choice(neighbors)

    def follow_path(self):
        if self.path and len(self.path) >= 1:  # Allow moving into Pac-Man's tile
            next_pos = self.path.pop(0)
            self.x, self.y = next_pos

    def astar(self, start, goal):
        heap = [(0 + heuristic(start, goal), 0, start, [])]
        visited = set()

        while heap:
            _, cost, current, path = heapq.heappop(heap)
            if current in visited:
                continue
            visited.add(current)

            if current == goal:
                return path + [current]

            for neighbor in get_neighbors(*current):
                heapq.heappush(heap, (
                    cost + 1 + heuristic(neighbor, goal),
                    cost + 1,
                    neighbor,
                    path + [current]
                ))
        return []

    def bfs(self, start, goal):
        queue = deque([(start, [])])
        visited = set()

        while queue:
            current, path = queue.popleft()
            if current == goal:
                return path + [current]
            if current in visited:
                continue
            visited.add(current)

            for neighbor in get_neighbors(*current):
                queue.append((neighbor, path + [current]))
        return []

    def predict_pacman(self, pacman_pos, pacman_dir):
        px, py = pacman_pos
        dx, dy = pacman_dir
        for i in range(1, 4):  # Predict 3 tiles ahead
            nx, ny = px + dx*i, py + dy*i
            if 0 <= nx < COLS and 0 <= ny < ROWS and not is_wall(nx, ny):
                continue
            else:
                return (px + dx*(i-1), py + dy*(i-1))  # Stop before hitting wall
        return (px + dx*3, py + dy*3)

    def draw(self):
        center_x = self.x * TILE_SIZE + TILE_SIZE // 2
        center_y = self.y * TILE_SIZE + TILE_SIZE // 2
        
        # Change color in power mode
        color = (0, 0, 255) if power_mode else self.color

        # Body
        body_rect = pygame.Rect(center_x - TILE_SIZE // 2, center_y - TILE_SIZE // 2, TILE_SIZE, TILE_SIZE)
        pygame.draw.circle(screen, color, (center_x, center_y - TILE_SIZE // 4), TILE_SIZE // 2)
        pygame.draw.rect(screen, color, (center_x - TILE_SIZE // 2, center_y - TILE_SIZE // 4, TILE_SIZE, TILE_SIZE // 2))

        # Scalloped bottom
        for i in range(3):
            foot_x = center_x - TILE_SIZE // 2 + (i * TILE_SIZE // 3) + TILE_SIZE // 6
            pygame.draw.circle(screen, color, (foot_x, center_y + TILE_SIZE // 4), TILE_SIZE // 6)

        # Eyes
        for i in range(2):
            eye_x = center_x - TILE_SIZE // 4 + i * TILE_SIZE // 2
            eye_y = center_y - TILE_SIZE // 4
            pygame.draw.circle(screen, WHITE, (eye_x, eye_y), 5)
            # Change pupil color in power mode
            pupil_color = WHITE if power_mode else (0, 0, 255)
            pygame.draw.circle(screen, pupil_color, (eye_x, eye_y), 2)


def find_ghost_spawn_positions():
    """Find valid positions for ghost spawns in the random maze."""
    valid_positions = []
    center_area = []
    
    # Try to find positions in the center area first
    center_y_min = ROWS // 3
    center_y_max = ROWS * 2 // 3
    center_x_min = COLS // 3
    center_x_max = COLS * 2 // 3
    
    for y in range(center_y_min, center_y_max + 1):
        for x in range(center_x_min, center_x_max + 1):
            if not is_wall(x, y):
                center_area.append((x, y))
    
    # If we found valid positions in the center, return some of those
    if center_area:
        # Return up to 3 positions from center area
        if len(center_area) >= 3:
            return random.sample(center_area, 3)
        else:
            return center_area
    
    # Fallback: find any valid positions
    for y in range(1, ROWS-1):
        for x in range(1, COLS-1):
            if not is_wall(x, y) and (x, y) != (pacman_x, pacman_y):
                valid_positions.append((x, y))
    
    # Take up to 3 random positions
    if valid_positions:
        return random.sample(valid_positions, min(3, len(valid_positions)))
    
    # Last resort: fixed positions that should be valid in most mazes
    return [(COLS//2, ROWS//2), (COLS//2+1, ROWS//2), (COLS//2-1, ROWS//2)]

# Find valid ghost spawn locations
ghost_spawns = find_ghost_spawn_positions()

# Initialize ghosts with random spawn positions
ghosts = []
if len(ghost_spawns) >= 3:
    ghosts = [
        Ghost(ghost_spawns[0][0], ghost_spawns[0][1], RED, behavior="astar"),
        Ghost(ghost_spawns[1][0], ghost_spawns[1][1], (0, 255, 255), behavior="bfs"),
        Ghost(ghost_spawns[2][0], ghost_spawns[2][1], (255, 105, 180), behavior="predict"),
    ]
else:
    # Fallback to fixed positions
    ghosts = [
        Ghost(COLS//2, ROWS//2, RED, behavior="astar"),
        Ghost(COLS//2+1, ROWS//2, (0, 255, 255), behavior="bfs"),
        Ghost(COLS//2-1, ROWS//2, (255, 105, 180), behavior="predict"),
    ]

# Set initial scatter targets for ghosts
for ghost in ghosts:
    ghost.set_scatter_target()

# Function to restart the game with a new maze
def restart_game():
    global MAZE, pacman_x, pacman_y, dots, power_pellets, ghosts, score, lives
    global power_mode, power_timer
    
    # Generate a new random maze
    MAZE = generate_random_maze(ROWS, COLS)
    
    # Find Pac-Man start
    for y in range(ROWS):
        for x in range(COLS):
            if MAZE[y][x] == 'P':
                pacman_x, pacman_y = x, y
                break
    
    # Reset dots and power pellets
    dots = set()
    power_pellets = set()
    for y in range(ROWS):
        for x in range(COLS):
            if MAZE[y][x] == '2':
                power_pellets.add((x, y))
            elif MAZE[y][x] == 'D':
                dots.add((x, y))
    
    # Find new ghost spawns
    ghost_spawns = find_ghost_spawn_positions()
    
    # Reset ghosts with new positions
    if len(ghost_spawns) >= 3:
        for i, ghost in enumerate(ghosts):
            ghost.x, ghost.y = ghost_spawns[i]
            ghost.path = [(ghost_spawns[i][0], ghost_spawns[i][1])]  # Initialize with current position
            ghost.frame_count = 0
            ghost.scatter_mode = False
            ghost.set_scatter_target()
    else:
        # Fallback positions
        for i, ghost in enumerate(ghosts):
            ghost.x, ghost.y = COLS//2 + i - 1, ROWS//2
            ghost.path = [(COLS//2 + i - 1, ROWS//2)]  # Initialize with current position
            ghost.frame_count = 0
            ghost.scatter_mode = False
            ghost.set_scatter_target()
    
    # Reset state variables
    power_mode = False

# Main loop
running = True
while running:
    current_time = pygame.time.get_ticks()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:  # Press 'R' to restart with a new maze
                restart_game()
                print("Game restarted with a new maze!")
            elif event.key == pygame.K_n:  # Press 'N' for a new level when you win
                if not dots:  # Only allow new level when current level is completed
                    restart_game()
                    print("New level started!")

    keys = pygame.key.get_pressed()
    new_x, new_y = pacman_x, pacman_y

    if keys[pygame.K_UP]:
        new_y -= 1
        pacman_dir = (0, -1)
    elif keys[pygame.K_DOWN]:
        new_y += 1
        pacman_dir = (0, 1)
    elif keys[pygame.K_LEFT]:
        new_x -= 1
        pacman_dir = (-1, 0)
    elif keys[pygame.K_RIGHT]:
        new_x += 1
        pacman_dir = (1, 0)

    if 0 <= new_x < COLS and 0 <= new_y < ROWS and not is_wall(new_x, new_y):
        pacman_x, pacman_y = new_x, new_y
        if (pacman_x, pacman_y) in dots:
            dots.remove((pacman_x, pacman_y))
            score += 10

        if (pacman_x, pacman_y) in power_pellets:
            power_pellets.remove((pacman_x, pacman_y))
            score += 50
            power_mode = True
            power_timer = current_time
            
            # Force ghosts to immediately reverse direction when power pellet is eaten
            for ghost in ghosts:
                ghost.reverse_direction()
                
            print("Power pellet eaten! Pac-Man can now eat ghosts!")

    screen.fill(BLACK)
    draw_maze()
    
    # Draw Pac-Man
    draw_pacman(pacman_x, pacman_y)

    # Update and draw ghosts
    for ghost in ghosts:
        if ghost.behavior == "predict":
            ghost.move((pacman_x, pacman_y), pacman_dir)
        else:
            ghost.move((pacman_x, pacman_y))
        ghost.draw()
    
    # Check for ghost collisions
    collision = False
    eaten_ghosts = []
    
    for i, ghost in enumerate(ghosts):
        if ghost.x == pacman_x and ghost.y == pacman_y:
            if power_mode:
                # Pac-Man eats the ghost
                score += 200
                print(f"Ghost eaten! +200 points")
                eaten_ghosts.append(i)
            else:
                # Lost a life
                lives -= 1
                print(f"Pac-Man hit by ghost! Lives remaining: {lives}")
                collision = True
                break  # Only process one collision per frame
    
    # Remove eaten ghosts and respawn them
    for i in eaten_ghosts[::-1]:  # Process in reverse order to avoid index issues
        ghost = ghosts[i]
        # Send ghost back to a random valid position
        valid_positions = []
        for y in range(1, ROWS-1):
            for x in range(1, COLS-1):
                if not is_wall(x, y) and (x != pacman_x or y != pacman_y):
                    valid_positions.append((x, y))
        if valid_positions:
            ghost.x, ghost.y = random.choice(valid_positions)
            ghost.path = [(ghost.x, ghost.y)]  # Initialize path with current position
        else:
            ghost.x, ghost.y = COLS//2, ROWS//2  # Fallback
            ghost.path = [(COLS//2, ROWS//2)]  # Initialize path with current position
    
    if collision:
        if lives <= 0:
            print("GAME OVER!")
            # Display game over text
            font = pygame.font.SysFont(None, 72)
            game_over_text = font.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (WIDTH//2 - 150, HEIGHT//2 - 36))
            pygame.display.flip()
            # Wait a bit before quitting
            pygame.time.wait(2000)
            running = False
        else:
            # Reset positions
            pacman_x, pacman_y = 1, 1
            for g in ghosts:
                valid_positions = []
                for y in range(1, ROWS-1):
                    for x in range(1, COLS-1):
                        if not is_wall(x, y) and (x != pacman_x or y != pacman_y):
                            valid_positions.append((x, y))
                if valid_positions:
                    g.x, g.y = random.choice(valid_positions)
                    g.path = [(g.x, g.y)]  # Initialize path with current position
                else:
                    g.x, g.y = COLS//2, ROWS//2  # Fallback
                    g.path = [(COLS//2, ROWS//2)]  # Initialize path with current position
            
            # Give temporary invincibility through power mode
            power_mode = True
            power_timer = current_time
            print("Pac-Man is temporarily invincible!")

    # Check if power mode should end
    if power_mode and current_time - power_timer > POWER_MODE_DURATION:
        power_mode = False
        print("Power mode ended. Ghosts are now dangerous again!")

    # Draw remaining dots
    for dx, dy in dots:
        center = (dx * TILE_SIZE + TILE_SIZE // 2, dy * TILE_SIZE + TILE_SIZE // 2)
        pygame.draw.circle(screen, WHITE, center, 3)  # Smaller dots

    # Draw power pellets
    for px, py in power_pellets:
        center = (px * TILE_SIZE + TILE_SIZE // 2, py * TILE_SIZE + TILE_SIZE // 2)
        # Animated power pellets (pulsing)
        size = 5 + int(2 * math.sin(current_time / 200))
        pygame.draw.circle(screen, WHITE, center, size)

    # Draw score and lives
    font = pygame.font.SysFont(None, 24)
    score_text = font.render(f"Score: {score}", True, WHITE)
    lives_text = font.render(f"Lives: {lives}", True, WHITE)
    
    # Draw controls info
    controls_text = font.render("R: Restart | N: New Level (when cleared)", True, WHITE)
    
    # Draw status indicators
    if power_mode:
        status_text = "POWER MODE!"
        status_display = font.render(status_text, True, YELLOW)
        screen.blit(status_display, (WIDTH//2 - 60, HEIGHT - 30))
    
    screen.blit(score_text, (10, HEIGHT - 30))
    screen.blit(lives_text, (WIDTH - 100, HEIGHT - 30))
    screen.blit(controls_text, (WIDTH//2 - 140, 5))  # Display at top

    pygame.display.flip()
    clock.tick(12)  # Increase FPS for smoother movement
    
    if not dots and not power_pellets:
        win_text = font.render("YOU WIN! Press N for next level", True, YELLOW)
        screen.blit(win_text, (WIDTH//2 - 120, HEIGHT//2))
        pygame.display.flip()
        # Don't end the game, allow player to start a new level
        # Wait for N key press handled in event loop

pygame.quit()
sys.exit()