# 5. C++ (`rclcpp`) cheat sheet

Copy-paste patterns, all matching the style used in this repo. Every node is a
class inheriting `rclcpp::Node`, held as a `shared_ptr`, spun in `main()`.

---

## Skeleton (start every node from this)

```cpp
#include "rclcpp/rclcpp.hpp"

class MyNode : public rclcpp::Node
{
public:
    MyNode() : Node("my_node")
    {
        RCLCPP_INFO(this->get_logger(), "my_node has started");
    }

private:
    // publishers / subscribers / timers / services as members
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<MyNode>();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}
```

Common `using` lines seen in this repo:

```cpp
using namespace std::chrono_literals;   // lets you write 0.5s, 1s, 500ms
using namespace std::placeholders;      // lets you write _1, _2 in std::bind
```

---

## Timer (do something repeatedly)

```cpp
timer_ = this->create_wall_timer(
    500ms, std::bind(&MyNode::onTimer, this));
// ...
void onTimer() { /* runs every 500 ms while spinning */ }
// member:
rclcpp::TimerBase::SharedPtr timer_;
```

---

## Publisher

```cpp
#include "example_interfaces/msg/string.hpp"

pub_ = this->create_publisher<example_interfaces::msg::String>("robot_news", 10);
// ...
auto msg = example_interfaces::msg::String();
msg.data = "hello";
pub_->publish(msg);
// member:
rclcpp::Publisher<example_interfaces::msg::String>::SharedPtr pub_;
```

`10` is the QoS history depth — how many outgoing messages to buffer.

---

## Subscriber

```cpp
#include "example_interfaces/msg/string.hpp"

sub_ = this->create_subscription<example_interfaces::msg::String>(
    "robot_news", 10,
    std::bind(&MyNode::onMsg, this, std::placeholders::_1));
// ...
void onMsg(const example_interfaces::msg::String::SharedPtr msg)
{
    RCLCPP_INFO(this->get_logger(), "got: %s", msg->data.c_str());
}
// member:
rclcpp::Subscription<example_interfaces::msg::String>::SharedPtr sub_;
```

---

## Service server

```cpp
#include "example_interfaces/srv/add_two_ints.hpp"

srv_ = this->create_service<example_interfaces::srv::AddTwoInts>(
    "add_two_ints",
    std::bind(&MyNode::onRequest, this,
              std::placeholders::_1, std::placeholders::_2));
// ...
void onRequest(
    const example_interfaces::srv::AddTwoInts::Request::SharedPtr req,
    const example_interfaces::srv::AddTwoInts::Response::SharedPtr res)
{
    res->sum = req->a + req->b;      // fill res in place, no return
}
// member:
rclcpp::Service<example_interfaces::srv::AddTwoInts>::SharedPtr srv_;
```

---

## Service client (non-blocking, preferred)

```cpp
client_ = this->create_client<example_interfaces::srv::AddTwoInts>("add_two_ints");

void call(int a, int b)
{
    while (rclcpp::ok() && !client_->wait_for_service(1s))
        RCLCPP_WARN(this->get_logger(), "waiting for server...");

    auto req = std::make_shared<example_interfaces::srv::AddTwoInts::Request>();
    req->a = a; req->b = b;

    client_->async_send_request(
        req, std::bind(&MyNode::onResponse, this, std::placeholders::_1));
}

void onResponse(
    rclcpp::Client<example_interfaces::srv::AddTwoInts>::SharedFutureWithRequest fut)
{
    auto pair = fut.get();          // std::pair<Request::SharedPtr, Response::SharedPtr>
    RCLCPP_INFO(this->get_logger(), "sum = %ld", pair.second->sum);
}
// member:
rclcpp::Client<example_interfaces::srv::AddTwoInts>::SharedPtr client_;
```

**Important:** the service name in `create_client<>(...)` must be the exact name
the server registered (`"add_two_ints"`), not the client node's name.

### Service client (blocking, one-shot scripts only)

```cpp
auto future = client->async_send_request(req);
rclcpp::spin_until_future_complete(node, future);   // OK only if nothing else needs to spin
auto response = future.get();
```

---

## Parameters

```cpp
// in the constructor:
this->declare_parameter<std::string>("robot_name", "R2D2");
this->declare_parameter<int64_t>("cycle_seconds", 6);
this->declare_parameter<double>("publish_rate", 0.5);

std::string name = this->get_parameter("robot_name").as_string();
int64_t     n    = this->get_parameter("cycle_seconds").as_int();
double      rate = this->get_parameter("publish_rate").as_double();
```

Set at runtime:

```bash
ros2 run my_pkg my_node --ros-args -p robot_name:=C3PO -p cycle_seconds:=10
```

---

## Logging

```cpp
RCLCPP_DEBUG(this->get_logger(), "verbose: %d", x);
RCLCPP_INFO (this->get_logger(), "normal: %s", s.c_str());   // std::string needs .c_str()
RCLCPP_WARN (this->get_logger(), "careful");
RCLCPP_ERROR(this->get_logger(), "bad");
```

Print `int64_t` portably with `<cinttypes>`:

```cpp
#include <cinttypes>
RCLCPP_INFO(this->get_logger(), "%" PRId64, msg->data);
```

(seen in [`number_subscriber.cpp`](../cpp_node/src/number_subscriber.cpp)).

---

## Wiring a new C++ node into the build

In the package's `CMakeLists.txt`:

```cmake
find_package(rclcpp REQUIRED)
find_package(example_interfaces REQUIRED)          # whatever interfaces you use
find_package(my_robot_interfaces REQUIRED)

add_executable(my_node src/my_node.cpp)
ament_target_dependencies(my_node rclcpp example_interfaces my_robot_interfaces)

install(TARGETS
  my_node
  # ...other executables...
  DESTINATION lib/${PROJECT_NAME})
```

And declare the same packages in `package.xml`:

```xml
<depend>rclcpp</depend>
<depend>example_interfaces</depend>
<depend>my_robot_interfaces</depend>
```

Then:

```bash
cd ~/ros2_ws
colcon build --packages-select <package>
source install/setup.bash
ros2 run <package> my_node
```
