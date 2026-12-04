#!/usr/bin/env python3

# Copyright 2026 Mezael Docoy
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import rclpy
from geometry_msgs.msg import Twist
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node


class TwistStamper(Node):
    def __init__(self):
        super().__init__("twist_stamper")

        self.declare_parameter("input_topic", "/cmd_vel")
        self.declare_parameter(
            "output_topic",
            "/swerve_drive_controller/cmd_vel",
        )
        self.declare_parameter("frame_id", "base_footprint")

        input_topic = self.get_parameter(
            "input_topic"
        ).get_parameter_value().string_value

        output_topic = self.get_parameter(
            "output_topic"
        ).get_parameter_value().string_value

        self.frame_id = self.get_parameter(
            "frame_id"
        ).get_parameter_value().string_value

        self.publisher = self.create_publisher(
            TwistStamped,
            output_topic,
            10,
        )

        self.subscription = self.create_subscription(
            Twist,
            input_topic,
            self.command_callback,
            10,
        )

        self.get_logger().info(
            f"Converting {input_topic} from Twist to "
            f"{output_topic} as TwistStamped"
        )

    def command_callback(self, command):
        stamped_command = TwistStamped()
        stamped_command.header.stamp = self.get_clock().now().to_msg()
        stamped_command.header.frame_id = self.frame_id
        stamped_command.twist = command
        self.publisher.publish(stamped_command)


def main(args=None):
    rclpy.init(args=args)
    node = TwistStamper()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
