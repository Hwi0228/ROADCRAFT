"""Small shared helpers for Roadcraft."""

def format_level_name(level_m: float) -> str:
    if level_m > 0:
        return f"Z +{level_m:.1f} m"
    return f"Z {level_m:.1f} m"
