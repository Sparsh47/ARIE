from typing import Literal

def read_pressure(resource: Literal["cpu", "memory", "io"] = "cpu") -> dict[str, dict[str, float | int]]:
    if resource not in ("cpu", "memory", "io"):
        raise ValueError("Unsupported resource")
    
    pressure_data = {}

    with open(f"/proc/pressure/{resource}", "r") as file:
        for line in file:
            if not line.strip():
                continue
            
            parts = line.split()
            data_key = parts[0]

            temp_dict = {}

            for part in parts[1:]:
                key, value = part.split("=", 1)
                if(key == "total"):
                    temp_dict[key] = int(value)
                else:
                    temp_dict[key] = float(value)
            
            pressure_data[data_key] = temp_dict
            
    return pressure_data

if __name__ == "__main__":
    print(read_pressure("cpu"))
    # print(read_pressure("memory"))
    # print(read_pressure("io"))