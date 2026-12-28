# Blender checks worth doing every time
Our own notes after reading the guides in ahujasid/mcp-for-blender.
- One still cannot show movement: render a strip of evenly spaced frames and look for popping, parts going through each other, feet sliding and the loop join.
- Anticipation before a big move, overshoot and settle after, loose parts 2 to 4 frames late, limbs on curves.
- Keep camera lens changes slow. A camera that follows: aim it at an empty.
- Base colours between about 0.02 and 0.9, never pure black or white. A little noise in roughness stops surfaces looking computer-made. Rubber rough 0.8, polished metal 0.05 to 0.2.
- Imported models arrive at any size: set real size from the bounding box, put the lowest point on the floor, check facing.
- Blown-out or pure black patches: fix the light power before the exposure.
- Blender 5.0 and later removed `action.fcurves`: go through the action slot's channel bag.
