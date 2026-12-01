import time

def read_cpu_times() -> tuple[int, int]:
    with open("/proc/stat", "r") as file:
        line = file.readline()
        return _parse_cpu_line(line)

def get_cpu_usage(interval: float = 1.0) ->float:
    if interval <= 0:
        raise ValueError("Sampling interval must be positive")
    total_time_1, idle_time_1 = read_cpu_times()
    time.sleep(interval)
    total_time_2, idle_time_2 = read_cpu_times()

    previous_times = (total_time_1, idle_time_1)
    current_times = (total_time_2, idle_time_2)

    utilization = _calculate_utilization(previous_times, current_times)
    
    return utilization

def read_cpu_snapshot() -> dict[str, tuple[int, int]]:
    snapshot = {}
    with open("/proc/stat", "r") as file:
        for line in file:
            if not line.startswith("cpu"):
                break
            parts = line.split()
            cpu_name = parts[0]
            cpu_times = parts[1:9]
            counters = [int(x) for x in cpu_times]
            total_time = sum(counters)
            idle_time = counters[3] + counters[4]

            snapshot[cpu_name] = (total_time, idle_time)
    return snapshot

def get_per_cpu_usage(interval: float = 1.0) -> dict[str, float]:
    if interval <=0:
        raise ValueError("Sampling interval must be positive")

    per_cpu_usage = {}
        
    snapshot_1 = read_cpu_snapshot()
    time.sleep(interval)
    snapshot_2 = read_cpu_snapshot()

    for cpu_name in snapshot_1.keys() & snapshot_2.keys():
        previous_times = (snapshot_1[cpu_name][0], snapshot_1[cpu_name][1])
        current_times = (snapshot_2[cpu_name][0], snapshot_2[cpu_name][1])
        utilization = _calculate_utilization(previous_times, current_times)

        per_cpu_usage[cpu_name] = utilization
    
    return per_cpu_usage

def _calculate_utilization(previous: tuple[int, int], current: tuple[int, int]) -> float:
    total_time_1, idle_time_1 = previous
    total_time_2, idle_time_2 = current

    delta_total_time = total_time_2 - total_time_1
    delta_idle_time = idle_time_2 - idle_time_1

    if delta_total_time <= 0:
        raise ValueError("Invalid CPU time delta")

    utilization = (delta_total_time - delta_idle_time)/delta_total_time * 100

    if not 0 <= utilization <= 100:
        raise ValueError("Invalid CPU Utilization")
    
    return utilization

def _parse_cpu_line(line: str) -> tuple[int, int]:
    cpu_times = line.split()[1:9]
    counters = [int(x) for x in cpu_times]
    total_time = sum(counters)
    idle_time = counters[3] + counters[4]

    return (total_time, idle_time)

if __name__ == "__main__":
    print(get_per_cpu_usage(1))