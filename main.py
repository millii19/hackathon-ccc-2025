
file = "level2/level2_2_large.in"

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

def count_paces(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()

    for line in lines[1:]:
        paces = [int(pace) for pace in line.strip().split(' ')]
        times = [convert_pace_to_time(pace) for pace in paces]
        spaces = [convert_pace_to_space(pace) for pace in paces]
        yield sum(spaces), sum(times)

output = ""
for space, time in count_paces(file):
    output += f"{space} {time}\n"

with open(f"output.txt", "w") as out_file:
    out_file.write(output)


