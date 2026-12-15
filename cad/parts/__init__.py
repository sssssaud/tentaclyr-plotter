"""Purchased-part families. Each module has models(p) -> [Model] and checks(p) -> [Row]."""
from cad.parts import belt_drive, extrusion, motors, rails

MODULES = [extrusion, motors, rails, belt_drive]
