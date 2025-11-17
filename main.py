# python
from dataclasses import dataclass
import heapq
from typing import Optional
from itertools import count

file = "level5/level5_0_example.in"


def convert_pace_to_time(pace: int) -> int:
    if pace == 0:
        return 1
    return abs(pace)


def parse_input(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()

    for i in range(1, len(lines), 2):
        tokens = lines[i].strip().split()
        target = list(map(int,tokens[0].split(',')))
        limit = int(tokens[1])

        asteroid_raw = lines[i+1].split(',')
        asteroid: tuple[int, int] = (int(asteroid_raw[0]), int(asteroid_raw[1]))
        yield target, limit, asteroid


type ASTARKey = tuple[int, int, int, int, int, int]

@dataclass(frozen=True)
class ASTARState:
    pos_x: int
    pos_y: int
    vx: int   # non-negative magnitude for x
    vy: int   # non-negative magnitude for y
    tx: int   # time to next x move
    ty: int   # time to next y move

    def key(self) -> ASTARKey:
        return (self.pos_x, self.pos_y, self.vx, self.vy, self.tx, self.ty)
    
    def steer_x_ready(self) -> bool:
        return self.tx == 0

    def steer_y_ready(self) -> bool:
        return self.ty == 0


class AStarPacedSolver:
    def __init__(self, min_speed: int = 5, max_speed: int = 1, max_delta: int = 1, max_iterations: int = 20000000):
        self.min_speed = min_speed  # slowest pace (most time per unit)
        self.max_speed = max_speed  # fastest pace (least time per unit)
        self.max_delta = max_delta  # max allowed change in pace per step
        self.max_iterations = max_iterations

    def next_paces(self, v: int) -> list[int]:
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

    def solve(self, target_x: int, target_y: int, obstacles: Optional[set[tuple[int, int]]] = None) -> tuple[list[int], list[int]]:
        obstacles = obstacles or set()
        tx, ty = target_x, target_y

        start = ASTARState(0, 0, 0, 0, 0, 0)
        start_key = start.key()

        open_heap: list = []
        g_score: dict[ASTARKey, int] = {}
        parent: dict[ASTARKey, tuple[Optional[ASTARKey], int, int, bool, bool]] = {}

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

            next_x_paces = self.next_paces(state.vx) if state.steer_x_ready() else [state.vx]
            next_y_paces = self.next_paces(state.vy) if state.steer_y_ready() else [state.vy]

            for nx in next_x_paces:
                for ny in next_y_paces:

                    if state.steer_x_ready():
                        dx = 0 if state.vx == 0 else (1 if state.vx > 0 else -1)
                        time_x = convert_pace_to_time(nx)
                    else:
                        dx = 0
                        time_x = state.tx

                    if state.steer_y_ready():
                        dy = 0 if state.vy == 0 else (1 if state.vy > 0 else -1)
                        time_y = convert_pace_to_time(ny)
                    else:
                        dy = 0
                        time_y = state.ty

                    next_pos_x = state.pos_x + dx
                    next_pos_y = state.pos_y + dy

                    if (next_pos_x, next_pos_y) in obstacles:
                        continue
                    
                    cost_x = time_y if state.steer_x_ready() else 0
                    cost_y = time_x if state.steer_y_ready() else 0
                    step_cost = max(cost_x, cost_y)
                    if cost_x and cost_y:
                        step_cost += 1  # penalty for changing both directions at once

                    g2 = g + step_cost
                    child = ASTARState(next_pos_x, next_pos_y, nx, ny, time_x - 1, time_y - 1)
                    child_key = child.key()

                    if g2 < g_score.get(child_key, float('inf')):
                        g_score[child_key] = g2
                        parent[child_key] = (key, nx, ny, state.steer_x_ready(), state.steer_y_ready())
                        f2 = g2 + self.heuristic(tx, ty, next_pos_x, next_pos_y)
                        heapq.heappush(open_heap, (f2, g2, next(counter), child))

        if goal_key is None:
            raise Exception("No plan found within iteration limit")

        seq_vx: list[int] = [0]
        seq_vy: list[int] = [0]

        seq_vx_raw = [0]
        seq_vy_raw = [0]
        cur = goal_key
        while cur != start_key:
            prev_key, nx, ny, didx, didy = parent[cur]
            seq_vx_raw.insert(1, nx)
            seq_vy_raw.insert(1, ny)
            if didx:
                seq_vx.insert(1, nx)
            if didy:
                seq_vy.insert(1, ny)
            cur = prev_key

        print("Raw vx:", seq_vx_raw)
        print("Raw vy:", seq_vy_raw)
        return seq_vx, seq_vy

def validate(sequence, limit: int):
    total_time_taken = sum(convert_pace_to_time(pace) for pace in sequence)
    if total_time_taken > limit:
        raise Exception(f"Too much time taken for station")

def generate_astroid_belt(asteroid: tuple[int, int], arange=2):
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


