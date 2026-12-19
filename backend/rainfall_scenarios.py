
# FloodLens - Rainfall Scenario Configuration

SCENARIOS = {
    "normal": {
        "name": "Normal Rainfall",
        "rainfall_mm": 50,
        "duration_hours": 24
    },
    "heavy": {
        "name": "Heavy Rainfall",
        "rainfall_mm": 100,
        "duration_hours": 24
    },
    "extreme": {
        "name": "Extreme Rainfall",
        "rainfall_mm": 200,
        "duration_hours": 24
    }
}


def calculate_rainfall_intensity(rainfall_mm, duration_hours):
    if rainfall_mm < 0:
        raise ValueError("Rainfall cannot be negative.")

    if duration_hours <= 0:
        raise ValueError("Duration must be greater than zero.")

    intensity = rainfall_mm / duration_hours

    return intensity


def get_scenario(scenario_name):
    if scenario_name not in SCENARIOS:
        raise ValueError("Invalid rainfall scenario.")

    scenario = SCENARIOS[scenario_name].copy()

    scenario["average_intensity_mm_per_hour"] = (
        calculate_rainfall_intensity(
            scenario["rainfall_mm"],
            scenario["duration_hours"]
        )
    )

    return scenario


def get_custom_scenario(rainfall_mm, duration_hours=24):
    if not isinstance(rainfall_mm, (int, float)):
        raise ValueError("Rainfall must be a number.")

    if not isinstance(duration_hours, (int, float)):
        raise ValueError("Duration must be a number.")

    if rainfall_mm < 0 or duration_hours <= 0:
        raise ValueError("Invalid rainfall or duration.")

    return {
        "name": "Custom Rainfall",
        "rainfall_mm": rainfall_mm,
        "duration_hours": duration_hours,
        "average_intensity_mm_per_hour": (
            calculate_rainfall_intensity(
                rainfall_mm,
                duration_hours
            )
        )
    }


if __name__ == "__main__":

    print("FLOODLENS RAINFALL SCENARIOS\n")

    for key in SCENARIOS:
        result = get_scenario(key)

        print(result)

    print("\nCustom Scenario:")

    custom = get_custom_scenario(150, 24)

    print(custom)
