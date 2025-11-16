# python
from dataclasses import dataclass
import heapq
from typing import Tuple, List, Dict, Optional
from itertools import count


def convert_pace_to_time(pace: int) -> int:
    if pace == 0:
        return 1
    return abs(pace)

file = "level5/level5_0_example.in"

def parse_input(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()

    for i in range(1, len(lines), 2):
        tokens = lines[i].strip().split()
        target = list(map(int,tokens[0].split(',')))
        limit = int(tokens[1])
        asteroid = list(map(int,lines[i+1].split(',')))
        yield target, limit, asteroid

@dataclass(frozen=True)
class ASTARState:
    pos_x: int
    pos_y: int
    vx: int   # non-negative magnitude for x
    vy: int   # non-negative magnitude for y

    def key(self) -> Tuple[int, int, int, int]:
        return (self.pos_x, self.pos_y, self.vx, self.vy)


class AStarPacedSolver:
    def __init__(self, min_speed: int = 5, max_speed: int = 1, max_delta: int = 1, max_iterations: int = 200000):
        self.min_speed = min_speed  # slowest pace (most time per unit)
        self.max_speed = max_speed  # fastest pace (least time per unit)
        self.max_delta = max_delta  # max allowed change in pace per step
        self.max_iterations = max_iterations

    def next_paces(self, v: int) -> List[int]:
        # v here is the current pace (time to move one unit)

        # Special case: if current pace is zero (start), allow min and max speeds
        if v == 0:
            return [0, self.min_speed, -self.min_speed]

        choices = set()

        if abs(v) == self.min_speed:
            choices.add(0)  # allow stopping from min speed
        for delta in range(-self.max_delta, self.max_delta + 1):
            new_pace = v + delta
            if self.max_speed <= abs(new_pace) <= self.min_speed:
                choices.add(new_pace)
        return sorted(choices)

    def heuristic(self, tx: int, ty: int, px: int, py: int) -> int:
        return max(abs(tx - px), abs(ty - py))

    def solve(self, target_x: int, target_y: int, obstacles: Optional[set[Tuple[int, int]]] = None) -> Tuple[
        List[int], List[int]]:
        obstacles = obstacles or set()
        tx, ty = target_x, target_y

        start = ASTARState(0, 0, 0, 0)
        start_key = start.key()

        open_heap = []
        g_score: Dict[Tuple[int, int, int, int], int] = {}
        parent: Dict[Tuple[int, int, int, int], Tuple[Optional[Tuple[int, int, int, int]], int, int]] = {}

        g_score[start_key] = 0

        counter = count()  # tie-breaker to avoid comparing ASTARState instances
        heapq.heappush(open_heap, (self.heuristic(tx, ty, 0, 0), 0, next(counter), start))


        iterations = 0
        goal_key = None

        while open_heap and iterations < self.max_iterations:
            iterations += 1
            f, g, _, state = heapq.heappop(open_heap)
            key = state.key()
            if g != g_score.get(key, float('inf')):
                continue

            if state.pos_x == tx and state.pos_y == ty and state.vx == 0 and state.vy == 0:
                goal_key = key
                break

            for nx in self.next_paces(state.vx):
                for ny in self.next_paces(state.vy):
                    dx = 0 if nx == 0 else (1 if nx > 0 else -1)
                    dy = 0 if ny == 0 else (1 if ny > 0 else -1)
                    next_pos_x = state.pos_x + dx
                    next_pos_y = state.pos_y + dy


                    if (next_pos_x, next_pos_y) in obstacles:
                        continue

                    time_x = convert_pace_to_time(nx)
                    time_y = convert_pace_to_time(ny)
                    step_cost = max(time_x, time_y)

                    g2 = g + step_cost
                    child = ASTARState(next_pos_x, next_pos_y, nx, ny)
                    child_key = child.key()

                    if g2 < g_score.get(child_key, float('inf')):
                        g_score[child_key] = g2
                        parent[child_key] = (key, nx, ny)
                        f2 = g2 + self.heuristic(tx, ty, next_pos_x, next_pos_y)
                        heapq.heappush(open_heap, (f2, g2, next(counter), child))

        if goal_key is None:
            raise Exception("No plan found within iteration limit")

        seq_vx: List[int] = []
        seq_vy: List[int] = []
        cur = goal_key
        while cur != start_key:
            prev_key, nx, ny = parent[cur]
            seq_vx.append(nx)
            seq_vy.append(ny)
            cur = prev_key
        seq_vx.reverse()
        seq_vy.reverse()
        return seq_vx, seq_vy

def validate(sequence, limit: int):
    total_time_taken = sum(convert_pace_to_time(pace) for pace in sequence)
    if total_time_taken > limit:
        raise Exception(f"Too much time taken for station")

def generate_astroid_belt(asteroid: tuple[int, int], arange=1):
    ax, ay = asteroid
    obstacles = set()
    for dx in range(-arange, arange + 1):
        for dy in range(-arange, arange + 1):
            obstacles.add((ax + dx, ay + dy))
    return obstacles



output = ""
for target, limit, asteroid in parse_input(file):
    ship = AStarPacedSolver()

    obstacles = generate_astroid_belt(asteroid)
    print(obstacles)
    seqx, seqy = ship.solve(target[0], target[1], obstacles=obstacles)

    validate(seqx, limit)
    validate(seqy, limit)

    text = " ".join(map(str, seqx)) + "\n" + " ".join(map(str, seqy)) + "\n\n"
    print (text)
    output += text


with open(f"output.txt", "w") as out_file:
    out_file.write(output)


