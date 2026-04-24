import sys
import os
from PIL import Image
import math
import random
import statistics
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Planner settings
STEP_SIZE = 5
GOAL_BIAS = 0.10
MAX_ITER  = 50000

NEON_GREEN = (0, 255, 0)
CYAN       = (0, 200, 200)
ORANGE     = (255, 140, 0)

start, end = (0, 0), (0, 0)
path, tree = [], []
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MAPS_DIR = os.path.join(SCRIPT_DIR, "maps")

class Node:
    def __init__(self, x, y, parent=None):
        self.x, self.y, self.parent = x, y, parent
    def pos(self): return (self.x, self.y)


def resolve_map_path(name):
    candidate = os.path.join(MAPS_DIR, name)
    if os.path.exists(candidate):
        return candidate
    if os.path.exists(name):
        return os.path.abspath(name)
    raise FileNotFoundError(f"Could not find map '{name}' in '{MAPS_DIR}' or the current directory.")


def collision_free(pix, x0, y0, x1, y1):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        xi = round(x0 + i / steps * (x1 - x0))
        yi = round(y0 + i / steps * (y1 - y0))
        if pix[xi, yi] == 0:
            return False
    return True

def search(map_obj, verbose=False):
    global path, tree
    path, tree = [], []
    w, h = map_obj.size
    pix = map_obj.load()

    root = Node(*start)
    tree.append(root)

    for i in range(MAX_ITER):
        # Print occasional progress updates during long runs.
        if verbose and i % 5000 == 0 and i > 0:
            print(f"  ...still searching (iteration {i})")

        rx, ry = end if random.random() < GOAL_BIAS else (random.randint(0, w-1), random.randint(0, h-1))
        
        if pix[rx, ry] == 0: continue

        near = min(tree, key=lambda n: math.hypot(n.x-rx, n.y-ry))
        d = math.hypot(rx-near.x, ry-near.y)
        if d == 0: continue
        
        nx, ny = round(near.x + STEP_SIZE/d*(rx-near.x)), round(near.y + STEP_SIZE/d*(ry-near.y))

        if not (0 <= nx < w and 0 <= ny < h): continue
        if not collision_free(pix, near.x, near.y, nx, ny):
            continue

        new_node = Node(nx, ny, parent=near)
        tree.append(new_node)

        if math.hypot(nx-end[0], ny-end[1]) <= STEP_SIZE and collision_free(pix, nx, ny, end[0], end[1]):
            goal_node = Node(*end, parent=new_node)
            tree.append(goal_node)
            curr = goal_node
            while curr:
                path.append(curr.pos())
                curr = curr.parent
            path.reverse()
            return sum(math.hypot(path[k][0]-path[k-1][0], path[k][1]-path[k-1][1]) for k in range(1, len(path)))

    return math.inf

def visualize_search(im, difficulty_name):
    vis_im = im.convert('RGB')
    pix = vis_im.load()

    # Draw the sampled tree first.
    for node in tree:
        if node.parent:
            steps = max(abs(node.x-node.parent.x), abs(node.y-node.parent.y), 1)
            for i in range(steps+1):
                xi, yi = round(node.parent.x + i/steps*(node.x-node.parent.x)), round(node.parent.y + i/steps*(node.y-node.parent.y))
                if 0 <= xi < vis_im.width and 0 <= yi < vis_im.height: pix[xi, yi] = CYAN

    # Overlay the final solution path if one was found.
    for p in path: 
        if 0 <= p[0] < vis_im.width and 0 <= p[1] < vis_im.height: pix[p[0], p[1]] = ORANGE

    # Mark the start and goal so they stand out in the saved image.
    for pt in [start, end]:
        for dx in [-2, -1, 0, 1, 2]:
            for dy in [-2, -1, 0, 1, 2]:
                if 0 <= pt[0]+dx < vis_im.width and 0 <= pt[1]+dy < vis_im.height: pix[pt[0]+dx, pt[1]+dy] = NEON_GREEN

    plt.figure(figsize=(10, 7))
    plt.imshow(vis_im)
    plt.title(f"RRT Result: {difficulty_name} ({'Success' if path else 'Failed to find path'})")
    plt.axis('off')
    
    save_name = os.path.join(SCRIPT_DIR, difficulty_name.replace(".gif", "_rrt.png"))
    plt.savefig(save_name)
    print(f"\n[!] Visualization saved as {save_name}")
    plt.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 RRT.py medium.gif"); sys.exit(1)

    diff_name = sys.argv[1]
    img_path = resolve_map_path(diff_name)

    if   diff_name == "trivial.gif":   start, end = (8,1),   (20,1)
    elif diff_name == "medium.gif":    start, end = (8,201), (110,1)
    elif diff_name == "hard.gif":      start, end = (10,1),  (401,220)
    elif diff_name == "very_hard.gif": start, end = (1,324), (580,1)
    elif diff_name == "my_maze.gif":   start, end = (0,0),   (500,205)
    elif diff_name == "my_maze2.gif":  start, end = (0,0),   (599,350)
    else: start, end = (10,10), (20,20)

    try:
        base_im = Image.open(img_path).convert('1')
    except FileNotFoundError:
        print(f"File not found in maps folder: {img_path}"); sys.exit(1)

    print(f"Running initial search for {diff_name}...")
    random.seed(42)
    search(base_im, verbose=True)
    visualize_search(base_im, diff_name)

    print("\nRunning 100 trials for statistics (this may take 2-3 minutes)...")
    all_costs = []
    for i in range(100):
        if i % 10 == 0: print(f"  Trial {i}/100...")
        random.seed(i)
        c = search(base_im)
        if c < math.inf: all_costs.append(c)

    if all_costs:
        print("\n" + "="*30)
        print(f"SUCCESS RATE: {len(all_costs)}/100")
        print(f"MEAN COST:    {statistics.mean(all_costs):.2f}")
        print(f"STD DEV:      {statistics.stdev(all_costs):.2f}")
        print("="*30)
