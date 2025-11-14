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
        self.min_speed = min_speed
        self.max_speed = max_speed
        self.max_delta = max_delta
        self.max_iterations = max_iterations

    def next_paces(self, v: int) -> List[int]:
        if v == 0:
            return [0, self.min_speed]
        choices = {v}
        choices.add(max(self.max_speed, v - self.max_delta))
        choices.add(v + self.max_delta)
        return sorted(choices)

    def heuristic(self, tx: int, ty: int, px: int, py: int) -> int:
        return max(abs(tx - px), abs(ty - py))

    def solve(self, target_x: int, target_y: int, obstacles: Optional[set[Tuple[int,int]]] = None) -> Tuple[List[int], List[int]]:
        obstacles = obstacles or set()
        dir_x = 1 if target_x >= 0 else -1
        dir_y = 1 if target_y >= 0 else -1
        tx, ty = target_x, target_y

        start = ASTARState(0, 0, 0, 0)
        start_key = start.key()

        open_heap = []
        g_score: Dict[Tuple[int,int,int,int], int] = {}
        parent: Dict[Tuple[int,int,int,int], Tuple[Optional[Tuple[int,int,int,int]], int, int]] = {}

        g_score[start_key] = 0
        heapq.heappush(open_heap, (self.heuristic(tx, ty, 0, 0), 0, start))

        iterations = 0
        goal_key = None

        while open_heap and iterations < self.max_iterations:
            iterations += 1
            f, g, state = heapq.heappop(open_heap)
            key = state.key()
            if g != g_score.get(key, float('inf')):
                continue

            if state.pos_x == tx and state.pos_y == ty:
                goal_key = key
                break

            for nx in self.next_paces(state.vx):
                for ny in self.next_paces(state.vy):
                    # do not allow movement on an axis that already reached the target
                    moving_x = (nx != 0) and ((dir_x == 1 and state.pos_x < tx) or (dir_x == -1 and state.pos_x > tx))
                    moving_y = (ny != 0) and ((dir_y == 1 and state.pos_y < ty) or (dir_y == -1 and state.pos_y > ty))

                    next_pos_x = state.pos_x + (dir_x if moving_x else 0)
                    next_pos_y = state.pos_y + (dir_y if moving_y else 0)

                    # skip if next position collides with any obstacle
                    if (next_pos_x, next_pos_y) in obstacles:
                        continue

                    time_x = convert_pace_to_time(nx * dir_x)
                    time_y = convert_pace_to_time(ny * dir_y)
                    step_cost = max(time_x, time_y)

                    g2 = g + step_cost
                    child = ASTARState(next_pos_x, next_pos_y, nx, ny)
                    child_key = child.key()

                    if g2 < g_score.get(child_key, float('inf')):
                        g_score[child_key] = g2
                        parent[child_key] = (key, nx, ny)
                        f2 = g2 + self.heuristic(tx, ty, next_pos_x, next_pos_y)
                        heapq.heappush(open_heap, (f2, g2, child))

        if goal_key is None:
            raise Exception("No plan found within iteration limit")

        # reconstruct signed pace histories
        seq_vx: List[int] = []
        seq_vy: List[int] = []
        cur = goal_key
        while cur != start_key:
            prev_key, nx, ny = parent[cur]
            seq_vx.append(nx * dir_x)
            seq_vy.append(ny * dir_y)
            cur = prev_key
        seq_vx.reverse()
        seq_vy.reverse()
        return seq_vx, seq_vy


class Pace:
    def __init__(self, pace: int, target: int):
        self.value = pace
        self.direction = 1 if target > 0 else -1
        self.remaining_distance = abs(target)
        self.min = 5
        self.max = 1
        self.max_delta = 1
        self.history = [0]
        self.reached = False

    def accelerate(self):
        if self.value == 0:
            self.value = self.min
        else:
            new_pace = max(self.max, self.value - self.max_delta)
            self.value = new_pace

    def decelerate(self):
        if self.value == self.min:
            self.value = 0
        else:
            self.value += self.max_delta

    def step(self):
        if self.reached:
            return
        if self.remaining_distance == 0:
            self.reached = True
            if self.history[-1] != 0:
                self.history.append(0)
            return

        slowest_speed = 6
        distance_to_decelerate = 0 if self.value == 0 else slowest_speed - self.value
        if distance_to_decelerate < self.remaining_distance:
            self.accelerate()
        elif distance_to_decelerate > self.remaining_distance:
            self.decelerate()

        if self.value != 0:
            self.remaining_distance -= 1

        self.history.append(self.value * self.direction)

def validate(sequence, limit: int):
    total_time_taken = sum(convert_pace_to_time(pace) for pace in sequence)
    if total_time_taken > limit:
        raise Exception(f"Too much time taken for station")


class Spaceship:
    def __init__(self, x: int, y: int):
        self.position = (x, y)
        self.pace_x = Pace(0, x)
        self.pace_y = Pace(0, y)

    def step(self, asteroid: tuple[int, int]):
        self.pace_x.step()
        self.pace_y.step()




output = ""
for target, limit, asteroid in parse_input(file):
    ship = AStarPacedSolver()

    seqx, seqy = ship.solve(target[0], target[1], obstacles={tuple(asteroid)})

    validate(seqx, limit)
    validate(seqy, limit)

    text = " ".join(map(str, seqx)) + "\n" + " ".join(map(str, seqy)) + "\n\n"
    print (text)
    output += text


with open(f"output.txt", "w") as out_file:
    out_file.write(output)


