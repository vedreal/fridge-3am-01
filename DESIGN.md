# Design: One Image: The Fridge at 3 A.M. (PNG <= 1 MiB, <= 1024x1024)

Judge criteria, most important first: (1) inside of a fridge at 3 a.m., food
living its secret night life; (2) joke instantly readable at thumbnail size,
clear in two seconds, without words carrying it; (3) concrete fridge-night
detail only the food would live; (4) clear composition, focal point, readable
shapes, fridge-bulb glow against the dark; (5) original against the field.

Concepts scored /10 per criterion C1-C5, total /50:

1. Cheese DJ party: a cheese wedge with headphones DJs from a booth on the
   middle shelf under a disco ball; a pickle, carrot, cake slice and egg dance
   on the shelf below; milk carton stands guard up top; wall clock reads 3:00.
   C1 10, C2 10 (party reads instantly), C3 9, C4 9 (one glowing focal fridge),
   C5 8. Total 46. WINNER.
2. Pickles' poker game around a cracker table, chips are peas, one pickle
   sweating over a bad hand. C1 10, C2 7 (cards/chips blur at thumbnail),
   C3 9, C4 8, C5 7 (named in the brief, so the field will have it). Total 41.
3. Leftovers' secret meeting: takeout boxes in a circle, one holding a tiny
   gavel. C1 10, C2 7 (meeting is static, joke needs a second look), C3 8,
   C4 8, C5 6 (also named in the brief). Total 39.
4. Cake pretending it was never touched: cake slice with a bite missing,
   frosting smeared, looking innocent. C1 9, C2 8, C3 8, C4 9, C5 6 (brief
   example). Total 40. Kept as a supporting dancer in concept 1 instead.
5. Milk carton night guard with a flashlight patrolling dark shelves.
   C1 10, C2 8, C3 8, C4 9, C5 7. Total 42. Kept as the top-shelf guard in
   concept 1, so the winner layers two stories without splitting focus.

Rendering: the kit does not guarantee PIL in the sandbox, so main.py is
stdlib-only: a bytearray canvas, hand-rolled shapes (rounded rects, ellipses,
polygons, thick lines, a 5x7 bitmap font for "3:00" and "3 A.M. CLUB"), and a
zlib+struct PNG encoder. 1024x1024, well under 1 MiB.

Iterations (rendered locally and inspected each time):
- v1: first full scene. Party read instantly, but the wall clock was clipped
  by the open door and its "3:00" label hidden behind it; the disco ball read
  as a small grid hat behind the headphones; the milk guard looked like a blue
  rocket; the cake bite looked like a bubble on the frame.
- v2: clock redrawn last at top right (hands at 3:00, label dropped since the
  caption carries it); disco ball enlarged and raised, beams strengthened,
  cheese lowered; milk carton made white with a blue label band and a warmer
  flashlight beam; bite moved into the cake's top corner; disco light pools
  added on the dance floor.
- v3: disco-ball grid clipped inside the circle with a rim; bite recoloured
  to the exact interior tone and shrunk to a notch; cow spot on the milk,
  dividers on the egg carton. Final: 1024x1024 PNG, about 30 KB.
