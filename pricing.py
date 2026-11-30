def shipping_cost(weight_kg, distance_km, express=False, member=False):
    """Return the shipping price in EUR, rounded to cents."""
    if weight_kg <= 0 or distance_km <= 0:
        raise ValueError("weight and distance must be positive")
    base = 5.0
    if weight_kg > 20:
        base += 10.0
    elif weight_kg > 5:
        base += 4.0
    if distance_km > 500:
        base += 0.01 * (distance_km - 500)
    if express:
        base *= 1.5
    if member and base > 10:
        base -= 2.0
    return round(base, 2)
