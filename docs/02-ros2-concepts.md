# 2. ROS 2 concepts (C++ first)

Each concept below is explained once, then shown with a real snippet from this
repo. File links point at the full source.

---

## 2.1 Node

A **node** is one process doing one job. In C++ you make a class that inherits
`rclcpp::Node`, and `main()` spins it.

```cpp
// cpp_node/src/cpp_node.cpp  — the minimal template
#include "rclcpp/rclcpp.hpp"

class MyCustomNode : public rclcpp::Node
{
public:
    MyCustomNode() : Node("node_name")   // "node_name" is how it appears in `ros2 node list`
    {
    }
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);                       // start ROS 2
    auto node = std::make_shared<MyCustomNode>();   // nodes are always shared_ptr
    rclcpp::spin(node);                             // block; process callbacks until Ctrl-C
    rclcpp::shutdown();                             // clean up
    return 0;
}
```

Key points:
- The class name and the node name string are independent. `ros2` sees the string.
- `rclcpp::spin(node)` is the event loop. Without it, timers and subscriptions never fire.
- Everything is a `std::shared_ptr` (`std::make_shared`, `SharedPtr` typedefs).

*Python equivalent:* [`my_py_pkg/my_py_pkg/py_log.py`](../my_py_pkg/my_py_pkg/py_log.py) — subclass `rclpy.node.Node`.

---

## 2.2 Topic — publisher

A **topic** is a named stream. A publisher pushes messages; it neither knows nor
cares who listens.

```cpp
// cpp_node/src/robot_news_station.cpp  (trimmed)
#include "rclcpp/rclcpp.hpp"
#include "example_interfaces/msg/string.hpp"
using namespace std::chrono_literals;

class RobotNewsStationNode : public rclcpp::Node
{
public:
    RobotNewsStationNode() : Node("robot_news_station")
    {
        publisher_ = this->create_publisher<example_interfaces::msg::String>(
            "robot_news",   // topic name
            10);            // queue depth (QoS "history")
        timer_ = this->create_wall_timer(
            0.5s, std::bind(&RobotNewsStationNode::publishNews, this));
    }
private:
    void publishNews()
    {
        auto msg = example_interfaces::msg::String();
        msg.data = "Hi, this is R2D2 from the robot news station.";
        publisher_->publish(msg);
    }
    rclcpp::Publisher<example_interfaces::msg::String>::SharedPtr publisher_;
    rclcpp::TimerBase::SharedPtr timer_;
};
```

Pattern: **create the publisher in the constructor**, keep it as a member,
publish from a **timer callback** so it repeats at a fixed rate.

---

## 2.3 Topic — subscriber

A subscriber registers a callback that ROS calls once per incoming message
(during `spin`).

```cpp
// cpp_node/src/cpp_subscriber.cpp  (trimmed)
using namespace std::placeholders;   // for _1

class CppSubscriber : public rclcpp::Node
{
public:
    CppSubscriber() : Node("node_name")
    {
        subscriber_ = this->create_subscription<example_interfaces::msg::String>(
            "robot_news", 10,
            std::bind(&CppSubscriber::callbackRobotNews, this, _1));
    }
private:
    void callbackRobotNews(const example_interfaces::msg::String::SharedPtr msg)
    {
        RCLCPP_INFO(this->get_logger(), "%s", msg->data.c_str());
    }
    rclcpp::Subscription<example_interfaces::msg::String>::SharedPtr subscriber_;
};
```

Notes:
- `_1` is a placeholder for "the message argument" — needs `using namespace std::placeholders;`.
- The message arrives as a `SharedPtr`; read fields with `msg->field`.
- Topic **name and type must match exactly** between publisher and subscriber, or nothing arrives.

A node can do both: [`number_subscriber.cpp`](../cpp_node/src/number_subscriber.cpp)
subscribes to `/number` and republishes a derived string on `/robot_news`.

---

## 2.4 Service — server

A **service** is a synchronous request/response, like calling a function on
another node. Defined by a `.srv` file split into request `---` response.

```cpp
// cpp_node/src/add_two_ints_server.cpp  (trimmed)
#include "example_interfaces/srv/add_two_ints.hpp"
using namespace std::placeholders;   // for _1, _2

class AddTwoIntsServerNode : public rclcpp::Node
{
public:
    AddTwoIntsServerNode() : Node("add_two_ints_server")
    {
        server_ = this->create_service<example_interfaces::srv::AddTwoInts>(
            "add_two_ints",
            std::bind(&AddTwoIntsServerNode::callbackAddTwoInts, this, _1, _2));
    }
private:
    void callbackAddTwoInts(
        const example_interfaces::srv::AddTwoInts::Request::SharedPtr request,
        const example_interfaces::srv::AddTwoInts::Response::SharedPtr response)
    {
        response->sum = request->a + request->b;   // fill the response in place; no return value
    }
    rclcpp::Service<example_interfaces::srv::AddTwoInts>::SharedPtr server_;
};
```

Test it from the shell without writing a client:

```bash
ros2 service call /add_two_ints example_interfaces/srv/AddTwoInts "{a: 3, b: 4}"
```

---

## 2.5 Service — client

Two client styles appear in this repo.

### a) Procedural, blocking — easiest to read

```cpp
// cpp_node/src/add_two_ints_client_no_oop.cpp  (trimmed)
auto node = std::make_shared<rclcpp::Node>("add_two_ints_client_no_oop");
auto client = node->create_client<example_interfaces::srv::AddTwoInts>("add_two_ints");

while (!client->wait_for_service(1s))            // block until the server exists
    RCLCPP_WARN(node->get_logger(), "Waiting for the Service...");

auto request = std::make_shared<example_interfaces::srv::AddTwoInts::Request>();
request->a = 9;
request->b = 7;

auto future = client->async_send_request(request);
rclcpp::spin_until_future_complete(node, future);   // block until the response lands
auto response = future.get();
RCLCPP_INFO(node->get_logger(), "sum = %d", (int)response->sum);
```

### b) OOP, callback-based — non-blocking, the "real" pattern

```cpp
// cpp_node/src/add_two_ints_client.cpp  (trimmed)
void callAddTwoInts(int a, int b)
{
    while (!client_->wait_for_service(1s))
        RCLCPP_WARN(this->get_logger(), "Waiting for service...");

    auto request = std::make_shared<example_interfaces::srv::AddTwoInts::Request>();
    request->a = a; request->b = b;

    client_->async_send_request(
        request,
        std::bind(&AddTwoIntsClientNode::callbackCallAddTwoInts, this, _1));  // fires later, during spin
}

void callbackCallAddTwoInts(
    rclcpp::Client<example_interfaces::srv::AddTwoInts>::SharedFutureWithRequest future)
{
    const auto & [request, response] = *future.get();   // both request and response
    RCLCPP_INFO(this->get_logger(), "sum = %d", (int)response->sum);
}
```

Rule of thumb: **never block inside a node that also needs to `spin`** — use
style (b). Style (a) is fine for a one-shot script.

> There is a small bug in the OOP file — see [06-known-issues.md](06-known-issues.md).

---

## 2.6 Custom interfaces (`.msg` / `.srv`)

When `example_interfaces` doesn't have the shape you need, define your own in
`my_robot_interfaces`.

```
# my_robot_interfaces/msg/HardwareStatus.msg
float64 temperature
bool are_motors_ready
string debug_message
```

```
# my_robot_interfaces/srv/SetLed.srv
bool[3] led_states_set_points   # request
---
bool success                    # response
string message
```

Field types: `bool int32 int64 float32 float64 string`, fixed arrays `bool[3]`,
dynamic arrays `string[]`. See [04-interfaces-reference.md](04-interfaces-reference.md).

Using a generated type in C++ — the header name is the **snake_case** of the file:

```cpp
#include "my_robot_interfaces/msg/hardware_status.hpp"
// ...
auto msg = my_robot_interfaces::msg::HardwareStatus();
msg.temperature = 45.0;
```

(See [`hardware_status_publisher.cpp`](../cpp_node/src/hardware_status_publisher.cpp).)

---

## 2.7 Parameters

Parameters let you configure a node at start time without recompiling.

```cpp
// cpp_node/src/robot_news_station.cpp
this->declare_parameter<std::string>("robot_name", "R2D2");   // name + default
robot_name_ = this->get_parameter("robot_name").as_string();  // read it once at startup
```

```cpp
// battery_status_indication/src/battery_node.cpp  — integer params turned into a duration
this->declare_parameter<int64_t>("time_to_discharge_the_battery", 6);
auto secs = std::chrono::seconds(
    this->get_parameter("time_to_discharge_the_battery").as_int());
```

Set them when launching:

```bash
ros2 run cpp_node robot_news_station --ros-args -p robot_name:=C3PO
```

or from a launch file / YAML — see next section.

---

## 2.8 Launch files

A launch file starts several nodes together, each with its own name and
parameters. This repo uses the **XML** launch format.

```xml
<!-- my_robot_bringup/launch/robot_news_station.launch.xml -->
<launch>
    <node name="robot_news_station_C3P0" pkg="cpp_node" exec="robot_news_station">
        <param name="robot_name" value="C3P0" />
    </node>
    <node name="robot_news_station_R2D2" pkg="cpp_node" exec="robot_news_station">
        <param name="robot_name" value="R2D2" />
    </node>
    <!-- ...R4D4, BB8... -->
</launch>
```

Here the **same executable** (`cpp_node/robot_news_station`) is started 4 times.
`name="..."` overrides each node's name so they don't collide, and each gets a
different `robot_name` parameter. `<remap from="..." to="..."/>` (commented out
in the file) would likewise rename a topic per node.

Run it:

```bash
ros2 launch my_robot_bringup robot_news_station.launch.xml
```

The equivalent parameter YAML is
[`config/robot_news_station_params.yaml`](../my_robot_bringup/config/robot_news_station_params.yaml)
(loadable with `<param from="...yaml"/>` or `--ros-args --params-file`).
