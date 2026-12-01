"""Pure binary state policy."""
def desired_state(state, invert=False, unavailable="ignore"):
    """Return the desired target state, or None to leave it untouched."""
    if state not in ("on", "off"):
        return unavailable if unavailable in ("on", "off") else None
    return ("off" if state == "on" else "on") if invert else state
