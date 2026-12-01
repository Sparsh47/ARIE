import time

def read_cpu_times() -> tuple[int, int]:
    with open("/proc/stat", "r") as file:
        line = file.readline()
        cpu_times = line.split()[1:9]
        counters = [int(x) for x in cpu_times]
        total_time = sum(counters[:8])
        idle_time = counters[3] + counters[4]

        return (total_time, idle_time)

def get_cpu_usage(interval: float = 1.0) ->float:
    if interval <= 0:
        raise ValueError("Sampling interval must be positive")
    total_time_1, idle_time_1 = read_cpu_times()
    time.sleep(interval)
    total_time_2, idle_time_2 = read_cpu_times()

    delta_total = total_time_2 - total_time_1

    delta_idle = idle_time_2 - idle_time_1

    if delta_total <= 0:
        raise ValueError("Invalid CPU time delta")

    utilization = (delta_total - delta_idle)/delta_total * 100

    if not 0 <= utilization <= 100:
        raise ValueError("Invalid CPU Utilization")
    
    return utilization

if __name__ == "__main__":
    print(get_cpu_usage())