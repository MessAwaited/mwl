from sqlalchemy import func

EARTH_RADIUS_M = 6_371_000


def haversine_distance_expr(lat: float, lon: float, lat_col, lon_col):
    """SQL expression для расстояния между двумя точками в метрах."""
    lat1 = func.radians(lat)
    lon1 = func.radians(lon)
    lat2 = func.radians(lat_col)
    lon2 = func.radians(lon_col)

    return EARTH_RADIUS_M * 2 * func.asin(
        func.sqrt(
            func.pow(func.sin((lat2 - lat1) / 2), 2)
            + func.cos(lat1) * func.cos(lat2) * func.pow(func.sin((lon2 - lon1) / 2), 2)
        )
    )
