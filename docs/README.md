# `ros2_ws/src` — Documentation

This workspace is a **learning playground for ROS 2 (Jazzy)**. It follows the
classic "ROS 2 for Beginners" progression: nodes → topics → services →
custom interfaces → parameters → launch files, implemented **both in C++ and
Python** so you can compare them side by side.

Because you want to lean into **C++**, every page here leads with the C++
(`rclcpp`) version and mentions the Python (`rclpy`) equivalent only as a
footnote.

## Start here

| # | Page | What it covers |
|---|------|----------------|
| 1 | [01-workspace-and-build.md](01-workspace-and-build.md) | What a workspace is, `colcon build`, sourcing, `ros2 run` / `ros2 launch` |
| 2 | [02-ros2-concepts.md](02-ros2-concepts.md) | Nodes, topics, services, interfaces, parameters, launch — with C++ snippets from this repo |
| 3 | [03-packages-reference.md](03-packages-reference.md) | Every package and every executable: what it does, how to run it, what it talks to |
| 4 | [04-interfaces-reference.md](04-interfaces-reference.md) | The custom messages and services in `my_robot_interfaces` |
| 5 | [05-cpp-cheatsheet.md](05-cpp-cheatsheet.md) | Copy-paste `rclcpp` patterns: publisher, subscriber, service server/client, parameters, timers |
| 6 | [06-known-issues.md](06-known-issues.md) | Bugs / inconsistencies currently in the code and how to fix them |

## The 30-second mental model

- A **package** is a unit you build and share. This repo has 6 of them.
- A **node** is a running program that does one job (publish battery level,
  drive a motor, …). One executable = one node here.
- Nodes never call each other directly. They talk over:
  - **topics** — a continuous stream, fire-and-forget (sensor readings, news feed)
  - **services** — one request, one response, like a function call (add two ints, set an LED)
- **Interfaces** (`.msg` / `.srv` files) define the data shapes sent over topics and services.
- **Parameters** are per-node config values you can set at launch without recompiling.
- A **launch file** starts many nodes at once with their parameters and name overrides.

## Packages at a glance

| Package | Language / build | Purpose |
|---------|------------------|---------|
| `cpp_node` | C++ / `ament_cmake` | Main C++ tutorial nodes (publishers, subscribers, services, clients) |
| `my_py_pkg` | Python / `ament_python` | Python mirrors of the same exercises |
| `my_robot_interfaces` | CMake / `rosidl` | Custom `.msg` and `.srv` definitions shared by the others |
| `battery_status_indication` | C++ / `ament_cmake` | Bigger exercise: a battery node calls a "set LED" service |
| `my_robot_bringup` | CMake / `ament_cmake` | Launch files + parameter YAML (no code) |
| `turtle_sample_task` | CMake / `ament_cmake` | Empty skeleton for the upcoming `turtlesim` catch-the-turtle task |

## Everyday commands

```bash
cd ~/ros2_ws

# build everything
colcon build

# build one package only (faster while iterating)
colcon build --packages-select cpp_node

# make the built packages visible to this shell (do this in every new terminal)
source install/setup.bash

# run a single node
ros2 run cpp_node robot_news_station

# start a group of nodes from a launch file
ros2 launch my_robot_bringup robot_news_station.launch.xml
```
