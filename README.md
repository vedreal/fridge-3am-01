# One Image: The Fridge at 3 A.M.

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/vedreal/fridge-3am-01/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/vedreal/fridge-3am-01/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

Entry for the make.fun bounty "One Image: The Fridge at 3 A.M.". `main.py`
writes one 1024x1024 PNG (about 30 KB, gate is 1 MiB) to `/output/entry.png`:
a cheese wedge DJ with headphones throws a shelf party under a disco ball,
a pickle, fried egg, carrot and bitten cake slice dance below, the milk
carton stands guard with a flashlight, eggs sleep through it, and the wall
clock reads 3:00.

Stdlib only, no PIL: a bytearray canvas, hand-rolled raster shapes, a 5x7
bitmap font, and a zlib+struct PNG encoder. Concepts were scored against the
judge brief and the render iterated three times; see [DESIGN.md](DESIGN.md).
Run with `python3 main.py`.
