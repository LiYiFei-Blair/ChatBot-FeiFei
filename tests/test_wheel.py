import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from wheel_model import WheelModel

w = WheelModel(60, 25)
assert w.index() == 25
w.nudge(-0.4); assert w.index() == 25 and abs(w.pos - 24.6) < 1e-9
w.nudge(-0.2); assert w.index() == 24                      # crossed the half way point
w.snap()
while w.step(): pass
assert w.pos == 24.0 and w.target is None
w.nudge(-100); assert w.pos == 0.0                         # cannot scroll past the first row
w.nudge(500); assert w.pos == 59.0                         # nor the last
w.set_index(10); w.go_to(12.4); n = 0
while w.step(): n += 1
assert w.pos == 12.0 and 0 < n < 60
w.go_to(-5); assert w.target == 0.0
print("wheel OK")
