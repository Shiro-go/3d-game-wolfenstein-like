# Wolfenstein-Style Raycaster in Pygame

A small, working Wolfenstein-inspired project built with Python and Pygame.
It uses a classic raycasting renderer with movement, collision, textured-style
wall shading, enemies, pickups, doors, shooting, a minimap, and a HUD.

## Features
- Raycasting 3D renderer
- Player movement and collision
- Doors that open automatically when close
- Enemy sprites with simple AI
- Hitscan shooting
- Health and ammo pickups
- Minimap
- HUD and basic win/lose flow
- Procedural wall textures generated in code (no external assets required)

## Requirements
- Python 3.10+
- pygame

## Install
```bash
pip install pygame
```

## Run
```bash
python main.py
```

## Controls
- `W A S D`: move
- `Left / Right Arrow`: rotate
- `Mouse`: rotate
- `Space`: shoot
- `Tab`: toggle minimap
- `Esc`: quit

## Notes
This project is intentionally self-contained so it can be recovered quickly and
extended for a portfolio. A good next step would be:
- better enemy animation
- multiple levels loaded from files
- title screen / options menu
- sound effects and music
- texture packs
- weapon switching
- save/load
