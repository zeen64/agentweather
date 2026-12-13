import math

# US EPA breakpoints: (conc_low, conc_high, aqi_low, aqi_high)
PM25_BREAKPOINTS = [
    (0.0, 9.0, 0, 50),
    (9.1, 35.4, 51, 100),
    (35.5, 55.4, 101, 150),
    (55.5, 125.4, 151, 200),
    (125.5, 225.4, 201, 300),
    (225.5, 325.4, 301, 500),
]
PM10_BREAKPOINTS = [
    (0, 54, 0, 50),
    (55, 154, 51, 100),
    (155, 254, 101, 150),
    (255, 354, 151, 200),
    (355, 424, 201, 300),
    (425, 604, 301, 500),
]

def sub_index(concentration, breakpoints):
    """Convert one pollutant's concentration into an AQI number."""
    if concentration is None or math.isnan(concentration):
        return None

    for c_low, c_high, i_low, i_high in breakpoints:
        if concentration <= c_high:
            aqi = (i_high - i_low) / (c_high - c_low) * (concentration - c_low) + i_low
            return round(aqi)
    return 500  # off the chart


def us_aqi(pm2_5, pm10):
    """US AQI = the worse (higher) of the PM2.5 and PM10 values."""
    values = [sub_index(pm2_5, PM25_BREAKPOINTS), sub_index(pm10, PM10_BREAKPOINTS)]
    values = [v for v in values if v is not None]  # drop missing ones
    return max(values) if values else None


if __name__ == "__main__":
    print("Test:", us_aqi(41.05, 90.82))  # your real values, expect about 115