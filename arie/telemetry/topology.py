import os
from pathlib import Path

base_path = Path("/sys/devices/system/cpu")


def get_cpu_topology() -> dict[tuple[int, int], list[int]]:
    topology = {}
    available_cpus = os.sched_getaffinity(0)

    for cpu_id in available_cpus:
        topology_path = base_path / f"cpu{cpu_id}" / "topology"
        core_id_path = topology_path / "core_id"
        physical_package_path = topology_path / "physical_package_id"

        core_id = int(core_id_path.read_text().strip())
        physical_id = int(physical_package_path.read_text().strip())

        key = (physical_id, core_id)

        topology.setdefault(key, []).append(cpu_id)
        
    return topology

if __name__ == "__main__":
    print(get_cpu_topology())