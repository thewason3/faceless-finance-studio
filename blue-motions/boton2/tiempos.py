import numpy as np

# Edición en segundos del MP3 y marcas correspondientes de puesta en escena.
cue = np.array(
    [
        [0, 0],
        [0.84, 0.69],
        [1.53, 1.65],
        [2.84, 3.2],
        [4.83, 6],
        [7.04, 8],
        [9.90, 11],
        [12.52, 13.4],
        [14.12, 15.4],
        [15.69, 17.1],
        [16.48, 18],
        [17.95, 19.45],
        [19.82, 22],
        [20.64, 23.45],
        [21.59, 24.65],
        [23.58, 26.8],
        [26.49, 30],
        [29, 33],
        [32.32, 35],
        [35.74, 38.42],
        [36.73, 38.65],
        [36.95, 38.81],
        [38.34, 40.55],
        [40.64, 42.25],
        [41.69, 43],
        [43.43, 45],
        [50, 48],
    ]
)


def escena(u):
    return float(np.interp(u, *cue.T))


def segundo(t):
    return float(np.interp(t, *cue.T[::-1]))


def fonema(u):
    for start, end, text in [
        (40.85, 41.27, "señoor"),
        (41.78, 42.13, "usted"),
        (42.13, 42.52, "a visto"),
        (42.52, 42.76, "a mi"),
        (42.76, 43.15, "ermaano"),
    ]:
        if start <= u < end:
            return text[int(len(text) * (u - start) / (end - start))]
    return " "
