
file = "level4/level4_2_large.in"

def convert_pace_to_space(pace):
    if pace == 0:
        return 0
    elif pace < 0:
        return -1
    elif pace > 0:
        return 1

def convert_pace_to_time(pace):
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
        asteroid = list(map(int,lines[i+1].split(',')))
        yield target, limit, asteroid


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

    def validate(self, limit: int):
        total_time_taken = sum(convert_pace_to_time(pace) for pace in self.history)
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
    ship = Spaceship(target[0], target[1])

    while not (ship.pace_x.reached and ship.pace_y.reached):
        ship.step(asteroid)

    ship.pace_y.validate(limit)
    ship.pace_x.validate(limit)

    text = " ".join(map(str, ship.pace_x.history)) + "\n" + " ".join(map(str, ship.pace_y.history)) + "\n\n"
    print (text)
    output += text


with open(f"output.txt", "w") as out_file:
    out_file.write(output)


