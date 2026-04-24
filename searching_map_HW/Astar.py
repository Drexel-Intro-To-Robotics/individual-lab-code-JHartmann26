import os
import sys
from PIL import Image
import queue
import math

start = (0, 0)
end = (0, 0)
difficulty = ""
heuristic_name = "euclidean"

NEON_GREEN = (0, 255, 0)
PURPLE = (85, 26, 139)
LIGHT_GRAY = (50, 50, 50)
DARK_GRAY = (100, 100, 100)

path = []
expanded = {}
frontier = {}

open_set = queue.PriorityQueue()
came_from = {}
cost_so_far = {}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MAPS_DIR = os.path.join(SCRIPT_DIR, "maps")


def resolve_map_path(name):
    candidate = os.path.join(MAPS_DIR, name)
    if os.path.exists(candidate):
        return candidate
    if os.path.exists(name):
        return os.path.abspath(name)
    raise FileNotFoundError(f"Could not find map '{name}' in '{MAPS_DIR}' or the current directory.")


def heuristic(node):
    dx = abs(end[0] - node[0])
    dy = abs(end[1] - node[1])
    if heuristic_name == "manhattan":
        return dx + dy
    return math.hypot(dx, dy)


def in_bounds(x, y, width, height):
    return 0 <= x < width and 0 <= y < height


def reconstruct_path():
    global path
    path = []

    if end not in came_from:
        return False

    current = end
    while current is not None:
        path.append(current)
        current = came_from[current]
    path.reverse()
    return True


def search(pixel_access, width, height):
    global expanded, frontier

    while not open_set.empty():
        _, current = open_set.get()

        if current in expanded:
            continue

        expanded[current] = True
        frontier.pop(current, None)

        if current == end:
            break

        x, y = current
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not in_bounds(nx, ny, width, height):
                continue
            if pixel_access[nx, ny] == 0:
                continue

            neighbor = (nx, ny)
            new_cost = cost_so_far[current] + 1

            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                came_from[neighbor] = current
                priority = new_cost + heuristic(neighbor)
                open_set.put((priority, neighbor))
                frontier[neighbor] = True

    found = reconstruct_path()

    print(f"A* ({heuristic_name}):")
    if found:
        print("Path Cost:", cost_so_far[end])
        print("Nodes Expanded:", len(expanded))
    else:
        print("No path found.")
        print("Nodes Expanded:", len(expanded))

    return found


def visualize_search(map_path, save_file=None, show=False):
    im = Image.open(map_path).convert("RGB")
    pixel_access = im.load()

    for pixel in frontier.keys():
        pixel_access[pixel[0], pixel[1]] = LIGHT_GRAY

    for pixel in expanded.keys():
        pixel_access[pixel[0], pixel[1]] = DARK_GRAY

    for pixel in path:
        pixel_access[pixel[0], pixel[1]] = PURPLE

    pixel_access[start[0], start[1]] = NEON_GREEN
    pixel_access[end[0], end[1]] = NEON_GREEN

    if save_file:
        im.save(save_file)
        print(f"Saved visualization to {save_file}")

    if show:
        im.show()

    im.close()


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise AssertionError("Usage: python3 Astar.py <map.gif> [euclidean|manhattan]")

    difficulty = str(sys.argv[1])
    if len(sys.argv) >= 3:
        heuristic_name = str(sys.argv[2]).lower()
    if heuristic_name not in {"euclidean", "manhattan"}:
        raise AssertionError("Heuristic must be 'euclidean' or 'manhattan'")
    print("running " + str(sys.argv[0]) + " with " + difficulty + " difficulty.")

    if difficulty == "trivial.gif":
        start = (8, 1)
        end = (20, 1)
    elif difficulty == "medium.gif":
        start = (8, 201)
        end = (110, 1)
    elif difficulty == "hard.gif":
        start = (10, 1)
        end = (401, 220)
    elif difficulty == "very_hard.gif":
        start = (1, 324)
        end = (580, 1)
    elif difficulty == "my_maze.gif":
        start = (0, 0)
        end = (500, 205)
    elif difficulty == "my_maze2.gif":
        start = (0, 0)
        end = (599, 350)
    else:
        raise AssertionError("Incorrect difficulty level provided")

    map_path = resolve_map_path(difficulty)

    path = []
    expanded = {}
    frontier = {}
    open_set = queue.PriorityQueue()
    came_from = {start: None}
    cost_so_far = {start: 0}
    open_set.put((heuristic(start), start))
    frontier[start] = True

    im = Image.open(map_path).convert("1")
    found = search(im.load(), im.width, im.height)
    im.close()

    if found:
        output_path = os.path.join(SCRIPT_DIR, difficulty.replace(".gif", f"_astar_{heuristic_name}.png"))
        visualize_search(map_path, save_file=output_path, show=False)
