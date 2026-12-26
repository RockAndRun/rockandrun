from update import guess_place, place_in_title

KNOWN = {"Cercedilla", "Villarejo de Salvanés", "Riaza"}

assert guess_place("Carrera Navidad Cercedilla 2025", KNOWN) == "Cercedilla"
assert guess_place("VI Villaretrail\nen Villarejo de Salvanes", KNOWN) == "Villarejo de Salvanés"
assert guess_place("Trail X\nVideo del trail celebrado en Navas del Rey el 3 de mayo.", KNOWN) == "Navas del Rey"
assert guess_place("disputada en la localidad de San Martín de Valdeiglesias, en Madrid", KNOWN) == "San Martín de Valdeiglesias"
assert guess_place("Vídeo sin pistas", KNOWN) is None
TOWNS = {"Pedrezuela", "San Martín de la Vega", "Molinos", "Los Molinos"}.__contains__
assert place_in_title("Iberika Trail Pedrezuela 2026 | 9,5 km de trail en primera persona (GoPro 4K)", TOWNS) == "Pedrezuela"
assert place_in_title("Cross San Martín de la Vega 2026", TOWNS) == "San Martín de la Vega"
assert place_in_title("Trail Los Molinos", TOWNS) == "Los Molinos"
assert place_in_title("Mi entreno de hoy", TOWNS) is None
print("ok")
