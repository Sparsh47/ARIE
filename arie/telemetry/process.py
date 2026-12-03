from pathlib import Path
import os
import time

ticks_per_second = os.sysconf("SC_CLK_TCK")

def read_process_stat(pid: int) -> dict[str, int | str] | None:
    path = Path("/proc") / str(pid) / "stat"
    
    process_data = {}
    
    try:
        with open(path, "r") as file:
            content = file.read()
            name_start = content.find("(") + 1
            name_end = content.rfind(")")
            process_data["pid"] = pid
            process_data["name"] = content[name_start:name_end]
            parts = content[name_end+1:].strip().split()
            process_data["state"] = parts[0]
            process_data["cpu_time"] = int(parts[11]) + int(parts[12])
            process_data["starttime"] = int(parts[19])
    except (FileNotFoundError, PermissionError, ValueError, ProcessLookupError, IndexError):
        return None
    
    return process_data

def read_process_snapshot() -> dict[tuple[int, int], dict[str, int | str]]:
    snapshot = {}
    with os.scandir("/proc") as dirs:
        for entry in dirs:
            if not entry.name.isdigit():
                continue
            pid = int(entry.name)
            
            process_stat = read_process_stat(pid)

            if process_stat is None:
                continue

            start_time = process_stat["starttime"]

            key = (pid, start_time)

            snapshot[key] = process_stat

    return snapshot

def get_process_usage(interval: float = 1.0) -> dict[tuple[int, int], dict[str, int | str | float]]:
    if interval <= 0.0:
        raise ValueError("Interval must be positive")
    
    start = time.monotonic()
    start_snapshot = read_process_snapshot()

    time.sleep(interval)

    end = time.monotonic()
    end_snapshot = read_process_snapshot()

    elapsed = end - start

    process_usage: dict[tuple[int, int], dict[str, int | str | float]] = {}
    for key in start_snapshot.keys() & end_snapshot.keys():
        previous_cpu_time = int(start_snapshot[key]["cpu_time"])
        current_cpu_time = int(end_snapshot[key]["cpu_time"])
        utilization = _calculate_process_usage(previous_cpu_time, current_cpu_time, elapsed)

        process_info: dict[str, int | str | float] = dict(end_snapshot[key])
        process_info["cpu_usage"] = utilization
        process_usage[key] = process_info

    return process_usage

def _calculate_process_usage(previous_cpu_time: int, current_cpu_time: int, elapsed: float) -> float:
    delta_time = current_cpu_time - previous_cpu_time
    if delta_time < 0:
        raise ValueError("Invalid CPU time delta")
    
    if elapsed <= 0:
        raise ValueError("Invalid elapsed time")
    return (delta_time / ticks_per_second) / elapsed * 100

if __name__ == "__main__":
    process_usage = get_process_usage(1.0)

    top_5_processes = sorted(process_usage.values(), key=lambda process: process["cpu_usage"], reverse=True)[:5]

    print(top_5_processes)