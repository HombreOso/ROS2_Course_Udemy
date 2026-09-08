# 3. Packages reference

Six packages. For each: purpose, dependencies, every executable/node, and how to
run it. Executable names are what you pass to `ros2 run <package> <executable>`.

---

## `cpp_node`  (C++, `ament_cmake`)

The main C++ tutorial package. Depends on `rclcpp`, `example_interfaces`,
`my_robot_interfaces`.
Source: [`cpp_node/src/`](../cpp_node/src/) · build recipe: [`CMakeLists.txt`](../cpp_node/CMakeLists.txt)

| Executable | Node name | Talks to | What it does |
|------------|-----------|----------|--------------|
| `cpp_node` | `node_name` | — | Empty node template. Copy it to start a new node. |
| `robot_news_station` | `robot_news_station` | publishes `String` on `/robot_news` @ 2 Hz | Repeats a greeting built from the `robot_name` parameter. |
| `cpp_subscriber` | `node_name` | subscribes `/robot_news` | Logs every string it receives. Pair with `robot_news_station`. |
| `number_publisher` | `number_publisher` | publishes `Int64` on `/number` @ 2 Hz; serves `/reset_counter` (`SetBool`) | Counts up from 0. Calling `/reset_counter` with `data: true` resets it. |
| `number_subscriber` | `number_subscriber` | subscribes `/number`; publishes `String` on `/robot_news` @ 2 Hz | Stores the last number, republishes `"Data is <n>"`. |
| `add_two_ints_server` | `add_two_ints_server` | serves `/add_two_ints` (`AddTwoInts`) | Returns `a + b`. |
| `add_two_ints_client` | `add_two_ints_client` | calls `/add_two_ints` | OOP callback-style client. **Has a bug — see [06](06-known-issues.md).** |
| `add_two_ints_client_no_oop` | `add_two_ints_client_no_oop` | calls `/add_two_ints` | Procedural blocking client; sends `9 + 7` once and exits. |
| `hardware_status_publisher` | `hardware_status_publisher` | publishes `HardwareStatus` on `/hardware_status` @ 2 Hz | Emits a hard-coded fake hardware status (custom message demo). |

Typical sessions:

```bash
# topics
ros2 run cpp_node robot_news_station        # terminal 1
ros2 run cpp_node cpp_subscriber            # terminal 2

# counter + reset service
ros2 run cpp_node number_publisher
ros2 service call /reset_counter example_interfaces/srv/SetBool "{data: true}"

# service + client
ros2 run cpp_node add_two_ints_server
ros2 run cpp_node add_two_ints_client_no_oop
```

---

## `my_py_pkg`  (Python, `ament_python`)

Python mirror of `cpp_node`. Depends on `rclpy`, `example_interfaces`,
`my_robot_interfaces`. Executables come from `entry_points` in
[`setup.py`](../my_py_pkg/setup.py).

| Executable | Status | Notes |
|------------|--------|-------|
| `py_log` | works | Bare node template. |
| `robot_news_station` | **stub** | Class body is empty; `main` has a `rclpy.shutdon()` typo. Not functional yet. |
| `add_two_ints_server` | works | Serves `/add_two_ints`; same behaviour as the C++ server. |
| `add_two_ints_client` | works | OOP client using `future.add_done_callback(partial(...))`; sends `2 + 9`. |
| `add_two_ints_client_no_oop` | works | Procedural blocking client; sends `4 + 5`. |
| `reset_counter_client_no_oop` | works | Calls `/reset_counter` (`SetBool`) with `data: true`. Pair with `cpp_node/number_publisher`. |
| `hardware_status_publisher` | mostly works | Publishes `/hardware_status`; has a `publish_rate` parameter (default 0.5 s) but a `rclpy.shutdon()` typo in `main`. |

Not registered / not runnable: `template_python_node.py` (intentional scratch
file, contains deliberate typos).

Cross-language check — a Python client against the C++ server:

```bash
ros2 run cpp_node add_two_ints_server
ros2 run my_py_pkg add_two_ints_client_no_oop
```

---

## `my_robot_interfaces`  (CMake + `rosidl`)

Defines custom messages/services used by the other packages. No executables.
Full field-by-field reference: [04-interfaces-reference.md](04-interfaces-reference.md).

Currently **generated** (listed in [`CMakeLists.txt`](../my_robot_interfaces/CMakeLists.txt)):

- `msg/HardwareStatus.msg`
- `msg/LedPanelState.msg`
- `srv/ComputeRectangleArea.srv`
- `srv/SetLed.srv`

Present on disk but **not yet generated** (files exist, not added to
`rosidl_generate_interfaces`): `msg/TurtlesAlive.msg`, `srv/CatchTurtle.srv` —
prep for the turtle task. See [06-known-issues.md](06-known-issues.md).

---

## `battery_status_indication`  (C++, `ament_cmake`)

Larger exercise: a battery node that periodically flips an LED via a service
call. Depends on `rclcpp`, `example_interfaces`, `my_robot_interfaces`.

| Executable | Node name | Talks to | What it does |
|------------|-----------|----------|--------------|
| `led_node` | `set_led_server` | serves `/set_led` (`SetLed`); publisher for `LedPanelState` on `/led_panel_state` | Stores a 3-LED panel state; the service overwrites it and logs it. |
| `battery_node` | `battery` | client of `/set_led`; subscribes `LedPanelState`; 1 Hz timer | Simulates discharge/recharge cycles; when the battery "empties" or "fills", calls `/set_led` to turn LED 3 on/off. Cycle times come from the `time_to_discharge_the_battery` / `time_to_recharge_the_battery` parameters (seconds). |

```bash
ros2 run battery_status_indication led_node       # terminal 1
ros2 run battery_status_indication battery_node   # terminal 2
```

> `battery_node` currently subscribes to the topic `number` for the LED state
> instead of `led_panel_state`, and `led_node`'s publisher is never put on a
> timer, so the subscription never receives anything. The service-call path
> still works. See [06-known-issues.md](06-known-issues.md).

---

## `my_robot_bringup`  (CMake, `ament_cmake`)

No code — just launch files and parameter files, installed to
`share/my_robot_bringup/`. Depends (at runtime) on `cpp_node` and
`my_robot_interfaces`.

- [`launch/robot_news_station.launch.xml`](../my_robot_bringup/launch/robot_news_station.launch.xml)
  — starts **four** `cpp_node/robot_news_station` nodes named
  `robot_news_station_{C3P0,R2D2,R4D4,BB8}`, each with a matching `robot_name`
  parameter. All four publish on the same `/robot_news` topic (the `remap` lines
  are commented out).
- [`config/robot_news_station_params.yaml`](../my_robot_bringup/config/robot_news_station_params.yaml)
  — the same four name→`robot_name` mappings in YAML form, keyed by node name.

```bash
ros2 launch my_robot_bringup robot_news_station.launch.xml
ros2 run cpp_node cpp_subscriber      # see all four stations' messages interleaved
```

---

## `turtle_sample_task`  (CMake, `ament_cmake`)

Empty skeleton (`CMakeLists.txt` + `package.xml` only), created as the starting
point for the classic `turtlesim` "catch the turtle" project. The interfaces it
will use (`Spawn`-style spawning, `CatchTurtle.srv`, `TurtlesAlive.msg`) are
being prepared in `my_robot_interfaces`. Nothing to run yet.
