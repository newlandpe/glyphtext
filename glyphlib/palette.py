"""Кольори та коефіцієнти яскравості (1.0 — базовий колір)."""
COLORS = dict(red="#e32200", orange="#ff8a00", yellow="#ffd30d", lime="#48e000",
    green="#00e369", aqua="#54fffc", cyan="#13d6ff", blue="#1f8fff", purple="#c814ff",
    pink="#f046c8", gray="#b4b4b4", white="#f0ffff")

HIGHLIGHT = 1.3       # відблиск у лівому верхньому куті
TOP = 1.0             # верхні рядки
MIDDLE = 0.87
BOTTOM = 0.64
GRADIENT_BOTTOM = 0.8 # низ літери, коли заданий градієнт
BEVEL = 0.6           # фаска в правому нижньому куті штриха
SHADOW_RIGHT = 0.22
SHADOW_BELOW = 0.4

def parse_color(value):
    code = COLORS.get(value.lower(), value).lstrip("#")
    try:
        if len(code) != 6:
            raise ValueError
        return tuple(bytes.fromhex(code))
    except ValueError:
        raise ValueError(f"Невідомий колір: {value}. Є: {', '.join(COLORS)} або #RRGGBB")

def shade(color, factor):
    """Затемнює (factor < 1) або освітлює (factor > 1) колір."""
    if factor > 1:
        return tuple(round(v + (255 - v) * (factor - 1)) for v in color) + (255,)
    return tuple(round(v * factor) for v in color) + (255,)
