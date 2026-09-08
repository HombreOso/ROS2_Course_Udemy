# 6. Known issues & inconsistencies

Small bugs and rough edges currently in the code. None block the "happy path"
demos, but they're worth knowing about — and fixing is good practice.

---

## 1. New turtle interfaces aren't registered

**Files:** [`my_robot_interfaces/srv/CatchTurtle.srv`](../my_robot_interfaces/srv/CatchTurtle.srv),
[`my_robot_interfaces/msg/TurtlesAlive.msg`](../my_robot_interfaces/msg/TurtlesAlive.msg)

They exist on disk but are missing from `rosidl_generate_interfaces(...)` in
[`my_robot_interfaces/CMakeLists.txt`](../my_robot_interfaces/CMakeLists.txt), so
no C++/Python types are generated for them yet.

**Fix:**

```cmake
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/HardwareStatus.msg"
  "msg/LedPanelState.msg"
  "msg/TurtlesAlive.msg"          # add
  "srv/ComputeRectangleArea.srv"
  "srv/SetLed.srv"
  "srv/CatchTurtle.srv"           # add
)
```

then `colcon build --packages-select my_robot_interfaces && source install/setup.bash`.

---

## 2. `add_two_ints_client` (C++, OOP version) — wrong service name, dead class

**File:** [`cpp_node/src/add_two_ints_client.cpp`](../cpp_node/src/add_two_ints_client.cpp)

Two problems:

1. The `AddTwoIntsClientNode` constructor creates its client with the name of
   the *client node* instead of the *service*:

   ```cpp
   client_ = this->create_client<...AddTwoInts>("add_two_ints_client");  // should be "add_two_ints"
   ```

   As written it would wait forever for a service called `add_two_ints_client`.

2. `main()` never uses `AddTwoIntsClientNode` at all — it builds a plain
   `rclcpp::Node` and runs the procedural blocking flow (identical to
   `add_two_ints_client_no_oop`, sending `9 + 7`). So the OOP class is currently
   dead code.

**Fix:** correct the service name, then make `main()` actually use the class:

```cpp
int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<AddTwoIntsClientNode>();
    node->callAddTwoInts(9, 7);
    rclcpp::spin(node);          // needed so the response callback can fire
    rclcpp::shutdown();
    return 0;
}
```

---

## 3. `battery_node` subscribes to the wrong topic, and `led_node` never publishes

**Files:** [`battery_status_indication/src/battery_node.cpp`](../battery_status_indication/src/battery_node.cpp),
[`battery_status_indication/src/led_node.cpp`](../battery_status_indication/src/led_node.cpp)

- `battery_node` creates its `LedPanelState` subscription on the topic
  `"number"` instead of `"led_panel_state"`, so it can never receive the panel
  state from `led_node`.
- `led_node` has a `publishLedPanelState()` method but nothing calls it (no
  timer, and it's not called from the service callback), so
  `/led_panel_state` carries no messages anyway.

The **service** path (`battery_node` calling `/set_led` on `led_node`) works
fine; only the feedback topic is broken.

**Fix:** in `battery_node.cpp` change the subscription topic to
`"led_panel_state"`; in `led_node.cpp` either call `publishLedPanelState()` at
the end of `callbackSetLed`, or add a `create_wall_timer` that calls it
periodically.

---

## 4. `battery_node` startup log says "NumberPublisher"

**File:** [`battery_status_indication/src/battery_node.cpp`](../battery_status_indication/src/battery_node.cpp)

```cpp
RCLCPP_INFO(this->get_logger(), "NumberPublisher has been started");
```

Cosmetic copy-paste leftover — should say `"BatteryNode has been started"`.

---

## 5. Python stub files have typos / empty bodies

**Files:** [`my_py_pkg/my_py_pkg/robot_news_station.py`](../my_py_pkg/my_py_pkg/robot_news_station.py),
[`my_py_pkg/my_py_pkg/hardware_status_publisher.py`](../my_py_pkg/my_py_pkg/hardware_status_publisher.py),
[`my_py_pkg/my_py_pkg/template_python_node.py`](../my_py_pkg/my_py_pkg/template_python_node.py)

- `rclpy.shutdon()` → should be `rclpy.shutdown()` (in `robot_news_station.py`
  and `hardware_status_publisher.py` — only triggers on Ctrl-C, so the node runs
  until then, then errors).
- `robot_news_station.py` has an empty class body — it starts a node that does
  nothing.
- `template_python_node.py` is a scratch template with several deliberate typos
  (`from rclpy.node import node`, `rclpy.init(args+args)`, `rclpy.shutdon()`).
  It is **not** registered in `setup.py`, so it can't be run with `ros2 run` —
  leave it or delete it.

Since you're focusing on C++, these are low priority; just don't rely on the
Python `robot_news_station` executable.

---

## 6. `package.xml` metadata is still boilerplate

Every package has `TODO: Package description`, `TODO: License declaration`, and
in a few cases the placeholder maintainer email `arthur-emig@todo.todo`. Fine
for a learning workspace; fill them in if any package is ever shared.
