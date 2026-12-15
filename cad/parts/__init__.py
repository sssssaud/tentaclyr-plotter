"""Purchased-part families. Each module has models(p) -> [Model] and checks(p) -> [Row]."""
from cad.parts import belt_drive, electronics, extrusion, fasteners, motors, rails, sensors, z_drive

MODULES = [extrusion, motors, rails, belt_drive, z_drive, electronics, sensors, fasteners]
