
file = "level3/level3_2_large.in"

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

def parse_stations(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()

    for line in lines[1:]:
        yield list(map(int, line.strip().split()))


class Pace:
    def __init__(self, pace: int):
        self.value = pace
        self.min = 5
        self.max = 1
        self.max_delta = 1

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


def next_pace(distance_to_target, current_pace: Pace):
    slowest_speed = 6
    distance_to_decelerate = 0 if current_pace.value == 0 else slowest_speed - current_pace.value
    if  distance_to_decelerate < distance_to_target:
        return current_pace.accelerate()
    elif distance_to_decelerate > distance_to_target:
        return current_pace.decelerate()

    return current_pace

output = ""
for position, limit in parse_stations(file):
    paces = [0]
    remaining_distance = abs(position)
    current_pace = Pace(0)
    direction = 1 if position > 0 else -1

    i = 0
    while remaining_distance != 0:
        next_pace(remaining_distance, current_pace)
        paces.append(current_pace.value * direction)
        if current_pace.value != 0:
            remaining_distance -= 1
        print(remaining_distance, current_pace.value, paces)
    paces.append(0)

    total_time_taken = sum(convert_pace_to_time(pace) for pace in paces)
    if total_time_taken > limit:
        raise Exception(f"Too much time taken for station {position}")
    output += " ".join(map(str, paces)) + "\n"
    print (" ".join(map(str, paces)) + "\n")


with open(f"output.txt", "w") as out_file:
    out_file.write(output)


