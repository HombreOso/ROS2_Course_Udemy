# 4. Interfaces reference

All custom interfaces live in
[`my_robot_interfaces/`](../my_robot_interfaces/). External interfaces
(`example_interfaces/...`) come from ROS and are only referenced here for
context.

A `.srv` file has two halves separated by `---`: **request** (top) and
**response** (bottom). A `.msg` file is a single block.

C++ header rule: `my_robot_interfaces/msg/HardwareStatus.msg` →
`#include "my_robot_interfaces/msg/hardware_status.hpp"` →
type `my_robot_interfaces::msg::HardwareStatus`.

---

## Messages

### `msg/HardwareStatus.msg` — generated ✅

```
float64 temperature
bool    are_motors_ready
string  debug_message
```

Used by: [`cpp_node/hardware_status_publisher`](../cpp_node/src/hardware_status_publisher.cpp),
[`my_py_pkg/hardware_status_publisher`](../my_py_pkg/my_py_pkg/hardware_status_publisher.py).
Topic: `/hardware_status`.

### `msg/LedPanelState.msg` — generated ✅

```
bool[3] led_panel_state
```

Fixed-size array of 3 booleans (one per LED). Used by
`battery_status_indication` on topic `/led_panel_state`.

> Note the field name is `led_panel_state` here, but the `SetLed` **service**
> uses `led_states_set_points` for its array. Keep them straight when copying code.

### `msg/TurtlesAlive.msg` — on disk, NOT generated ⚠️

```
# list of alive turtles (each name is an ID at the same time)
string[]  turtles
float32[] x_coordinates
float32[] y_coordinates
```

Three parallel dynamic arrays: `turtles[i]` is at
(`x_coordinates[i]`, `y_coordinates[i]`). For the upcoming turtle task. Add it to
`rosidl_generate_interfaces(...)` before it can be used —
see [06-known-issues.md](06-known-issues.md).

---

## Services

### `srv/SetLed.srv` — generated ✅

```
bool[3] led_states_set_points     # request: desired state of the 3 LEDs
---
bool    success                   # response
string  message
```

Server: [`battery_status_indication/led_node`](../battery_status_indication/src/led_node.cpp)
on `/set_led`. Client: `battery_status_indication/battery_node`.

### `srv/ComputeRectangleArea.srv` — generated ✅

```
float64 length
float64 width
---
float64 area
```

Defined for a future exercise; no server/client in the repo yet. Quick manual test
once a server exists:

```bash
ros2 service call /compute_rectangle_area \
  my_robot_interfaces/srv/ComputeRectangleArea "{length: 3.0, width: 4.0}"
```

### `srv/CatchTurtle.srv` — on disk, NOT generated ⚠️

```
# the name of the turtle to catch
string name
---
# message if successful or not
bool   turtle_is_caught
string message
```

For the turtle task. Not yet in `CMakeLists.txt`.

---

## External interfaces used by this repo

| Interface | Shape | Where used |
|-----------|-------|------------|
| `example_interfaces/msg/String` | `string data` | `/robot_news` (news station, subscribers) |
| `example_interfaces/msg/Int64` | `int64 data` | `/number` (number publisher/subscriber) |
| `example_interfaces/srv/AddTwoInts` | req `int64 a, int64 b` → resp `int64 sum` | `/add_two_ints` |
| `example_interfaces/srv/SetBool` | req `bool data` → resp `bool success, string message` | `/reset_counter` |
