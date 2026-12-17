from update import guess_place

KNOWN = {"Cercedilla", "Villarejo de Salvanés", "Riaza"}

assert guess_place("Carrera Navidad Cercedilla 2025", KNOWN) == "Cercedilla"
assert guess_place("VI Villaretrail\nen Villarejo de Salvanes", KNOWN) == "Villarejo de Salvanés"
assert guess_place("Trail X\nVideo del trail celebrado en Navas del Rey el 3 de mayo.", KNOWN) == "Navas del Rey"
assert guess_place("disputada en la localidad de San Martín de Valdeiglesias, en Madrid", KNOWN) == "San Martín de Valdeiglesias"
assert guess_place("Vídeo sin pistas", KNOWN) is None
print("ok")
