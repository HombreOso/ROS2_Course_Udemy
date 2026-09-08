# 1. Workspace, building, and running

## What is a workspace?

A **ROS 2 workspace** is just a directory with a `src/` folder full of packages,
plus build output folders that `colcon` creates:

```
~/ros2_ws/
├── src/         ← this git repo: your packages live here
├── build/       ← intermediate build files      (generated, don't commit)
├── install/     ← the compiled result you "source"  (generated, don't commit)
└── log/         ← build/run logs                (generated, don't commit)
```

You edit code in `src/`, run `colcon build` from `~/ros2_ws`, then `source
install/setup.bash` so your shell can find the new executables.

> ROS distro for this workspace: **Jazzy** (`/opt/ros/jazzy`), seen in
> [`.vscode/c_cpp_properties.json`](../.vscode/c_cpp_properties.json).

## The two package build types

| Build type | Used by | Marker files |
|------------|---------|--------------|
| `ament_cmake` (C++) | `cpp_node`, `battery_status_indication`, `my_robot_interfaces`, `my_robot_bringup`, `turtle_sample_task` | `CMakeLists.txt` + `package.xml` |
| `ament_python` | `my_py_pkg` | `setup.py` + `setup.cfg` + `package.xml` |

`package.xml` = metadata + dependency list (same for both).
`CMakeLists.txt` = build recipe for C++.
`setup.py` = build recipe + `entry_points` for Python.

## Building

```bash
cd ~/ros2_ws

colcon build                              # everything
colcon build --packages-select cpp_node   # just one package
colcon build --packages-up-to my_robot_bringup   # a package and its deps
colcon build --symlink-install            # Python: edit .py without rebuilding
```

**Build order matters.** `my_robot_interfaces` must build before any package
that uses its messages (`cpp_node`, `my_py_pkg`, `battery_status_indication`).
`colcon` figures this out automatically from `<depend>` tags in `package.xml`,
but if you build a single package with `--packages-select`, make sure its
dependencies are already built.

### After building interfaces

Whenever you add or change a `.msg` / `.srv` file, you must:

1. add the file to [`my_robot_interfaces/CMakeLists.txt`](../my_robot_interfaces/CMakeLists.txt)
   inside `rosidl_generate_interfaces(...)`,
2. `colcon build --packages-select my_robot_interfaces`,
3. `source install/setup.bash`,
4. rebuild whatever consumes it.

## Sourcing

Every **new terminal** needs two things on its path:

```bash
source /opt/ros/jazzy/setup.bash      # ROS itself (often already in ~/.bashrc)
source ~/ros2_ws/install/setup.bash   # your workspace
```

If `ros2 run cpp_node <something>` says "Package not found", you forgot the
second line (or you haven't built yet).

## Running nodes

### One node at a time

```bash
ros2 run <package> <executable>

ros2 run cpp_node robot_news_station
ros2 run cpp_node add_two_ints_server
ros2 run my_py_pkg add_two_ints_client
```

- For **C++**, `<executable>` is the name given to `add_executable(...)` in
  `CMakeLists.txt`.
- For **Python**, `<executable>` is the left-hand side of a line in
  `entry_points={'console_scripts': [...]}` in `setup.py`.

### Many nodes at once (launch file)

```bash
ros2 launch <package> <launch_file>

ros2 launch my_robot_bringup robot_news_station.launch.xml
```

See [03-packages-reference.md](03-packages-reference.md#my_robot_bringup) for
what that launch file starts.

## Inspecting a running system

```bash
ros2 node list                      # which nodes are alive
ros2 topic list                     # which topics exist
ros2 topic echo /robot_news         # print messages flowing on a topic
ros2 topic hz /number               # publish rate
ros2 topic info /number -v          # publishers/subscribers + type
ros2 service list                   # which services exist
ros2 service call /add_two_ints example_interfaces/srv/AddTwoInts "{a: 3, b: 4}"
ros2 param list /robot_news_station  # parameters of a node
ros2 param get /robot_news_station robot_name
rqt_graph                           # visual graph of nodes and topics
```
