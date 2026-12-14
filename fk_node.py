#!/usr/bin/env python3
from math import cos, sin, degrees

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import JointState

# Must match the URDF
H = 0.34
L2 = 0.25
L3 = 0.20


class FKNode(Node):
    def __init__(self):
        super().__init__('fk_node')
        self.pub = self.create_publisher(PoseStamped, 'end_effector_pose', 10)
        self.create_subscription(JointState, 'joint_states', self.callback, 10)
        self.last_q = None

    def callback(self, msg):
        joints = dict(zip(msg.name, msg.position))
        try:
            q1, q2, q3 = (joints[n] for n in ('joint1', 'joint2', 'joint3'))
        except KeyError:
            return

        r = L2 * cos(q2) + L3 * cos(q2 + q3)
        x = r * cos(q1)
        y = r * sin(q1)
        z = H - L2 * sin(q2) - L3 * sin(q2 + q3)

        pose = PoseStamped()
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.header.frame_id = 'base_link'
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z

        a, b = q1 / 2.0, (q2 + q3) / 2.0
        pose.pose.orientation.x = -sin(a) * sin(b)
        pose.pose.orientation.y = cos(a) * sin(b)
        pose.pose.orientation.z = sin(a) * cos(b)
        pose.pose.orientation.w = cos(a) * cos(b)
        self.pub.publish(pose)

        if (q1, q2, q3) != self.last_q:
            self.last_q = (q1, q2, q3)
            self.get_logger().info(
                f'q(deg)=[{degrees(q1):.1f}, {degrees(q2):.1f}, {degrees(q3):.1f}] '
                f'-> x={x:.3f}, y={y:.3f}, z={z:.3f} m')


def main(args=None):
    rclpy.init(args=args)
    node = FKNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
