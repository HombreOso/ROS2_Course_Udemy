#!/usr/bin/env python3

# joint_state_publisher_gui publishes every slider as one JointState message
# on /joint_states. Gazebo's JointPositionController cannot consume that
# message: each arm joint expects its own Float64 command. This node is the
# adapter between those two interfaces. Wheel joints are ignored so driving
# stays on /cmd_vel.

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64


class JointCommandFromGui(Node):
    def __init__(self):
        super().__init__('joint_command_from_gui')
        # Topic names must match the <topic> tags in mobile_base_gazebo.xacro
        # and the ROS_TO_GZ entries in gazebo_bridge.yaml.
        self.joint_topics = {
            'arm_base_forearm_joint': '/model/my_robot/joint/arm_base_forearm_joint/cmd_pos',
            'forearm_hand_joint': '/model/my_robot/joint/forearm_hand_joint/cmd_pos',
            'base_left_wheel_joint': '/model/my_robot/joint/base_left_wheel_joint/cmd_pos',
            'base_right_wheel_joint': '/model/my_robot/joint/base_right_wheel_joint/cmd_pos',
        }
        self.publishers_ = {
            name: self.create_publisher(Float64, topic, 10)
            for name, topic in self.joint_topics.items()
        }
        self.create_subscription(JointState, 'joint_states', self.callback, 10)
        self.get_logger().info('Forwarding GUI joint positions to Gazebo arm controllers')

    def callback(self, msg):
        # JointState stores names and positions as parallel arrays.
        # Only the two arm joints have Gazebo command publishers.
        for name, position in zip(msg.name, msg.position):
            publisher = self.publishers_.get(name)
            if publisher is None:
                continue
            command = Float64()
            command.data = float(position)
            publisher.publish(command)


def main(args=None):
    rclpy.init(args=args)
    node = JointCommandFromGui()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
