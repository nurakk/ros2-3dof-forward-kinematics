# 3-DOF Forward Kinematics (ROS 2 Jazzy)

A ROS 2 Python package (`fkine`) that models a 3-DOF robot arm in URDF, computes its forward kinematics and visualizes it in RViz2. Joint angles are set with sliders, and the end-effector pose is published and printed in real time.

## Features
- URDF model with one vertical link and two horizontal links
- Forward kinematics node written in Python
- Interactive joint control with `joint_state_publisher_gui`
- Preconfigured RViz2 view
- Single launch file

## Robot Description
| Link | Zero position | Length | Joint | Motion | Limits (rad) |
|---|---|---|---|---|---|
| link1 | Vertical | 0.30 m | joint1 | Base yaw (Z) | ±3.14 |
| link2 | Horizontal | 0.25 m | joint2 | Shoulder pitch (Y) | ±1.57 |
| link3 | Horizontal | 0.20 m | joint3 | Elbow pitch (Y) | ±2.35 |

## Kinematics
With H = 0.34 m (shoulder height), L2 = 0.25 m and L3 = 0.20 m:

```
r = L2*cos(q2) + L3*cos(q2 + q3)
x = r*cos(q1)
y = r*sin(q1)
z = H - L2*sin(q2) - L3*sin(q2 + q3)
```

Positive pitch moves the arm downwards. At `q = [0, 0, 0]` the end effector is at `(0.45, 0.00, 0.34)`.

## Requirements
- Ubuntu 24.04
- ROS 2 Jazzy

```bash
sudo apt update
sudo apt install ros-jazzy-robot-state-publisher ros-jazzy-joint-state-publisher-gui ros-jazzy-rviz2 python3-colcon-common-extensions
```

## Package Structure
```
fkine/
├── fkine/
│   ├── __init__.py
│   └── fk_node.py
├── launch/fkine.launch.py
├── urdf/fkine.urdf
├── rviz/fkine.rviz
├── resource/fkine
├── package.xml
├── setup.cfg
└── setup.py
```

## Installation
```bash
mkdir -p ~/fk/src
cd ~/fk/src
git clone https://github.com/<your-username>/ros2-3dof-forward-kinematics.git fkine
cd ~/fk
source /opt/ros/jazzy/setup.bash
colcon build --packages-select fkine
source install/setup.bash
```

## Usage
```bash
ros2 launch fkine fkine.launch.py
```

In a second terminal:
```bash
source /opt/ros/jazzy/setup.bash
source ~/fk/install/setup.bash
ros2 topic echo /end_effector_pose
ros2 run tf2_ros tf2_echo base_link tool0
```

| Topic | Type | Description |
|---|---|---|
| `/joint_states` | `sensor_msgs/JointState` | Input joint angles |
| `/end_effector_pose` | `geometry_msgs/PoseStamped` | Computed end-effector pose |

## Creating the Package from Scratch
```bash
mkdir -p ~/fk/src
cd ~/fk/src
source /opt/ros/jazzy/setup.bash
ros2 pkg create --build-type ament_python --license Apache-2.0 fkine
cd fkine
mkdir -p launch urdf rviz
```
Then add the files below and build as shown above.

## Source Code

### package.xml
```xml
<?xml version="1.0"?>
<package format="3">
  <name>fkine</name>
  <version>0.1.0</version>
  <description>Forward kinematics of a 3-DOF robot</description>
  <maintainer email="user@example.com">user</maintainer>
  <license>Apache-2.0</license>

  <depend>rclpy</depend>
  <depend>sensor_msgs</depend>
  <depend>geometry_msgs</depend>

  <exec_depend>launch</exec_depend>
  <exec_depend>launch_ros</exec_depend>
  <exec_depend>ament_index_python</exec_depend>
  <exec_depend>robot_state_publisher</exec_depend>
  <exec_depend>joint_state_publisher_gui</exec_depend>
  <exec_depend>rviz2</exec_depend>

  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

### setup.py
```python
from glob import glob
from setuptools import find_packages, setup

package_name = 'fkine'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/urdf', glob('urdf/*.urdf')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@example.com',
    description='Forward kinematics of a 3-DOF robot',
    license='Apache-2.0',
    entry_points={
        'console_scripts': ['fk_node = fkine.fk_node:main'],
    },
)
```

### setup.cfg
```ini
[develop]
script_dir=$base/lib/fkine
[install]
install_scripts=$base/lib/fkine
```

### urdf/fkine.urdf
```xml
<?xml version="1.0"?>
<robot name="fkine">
  <material name="grey"><color rgba="0.4 0.4 0.4 1"/></material>
  <material name="blue"><color rgba="0.1 0.3 0.9 1"/></material>
  <material name="orange"><color rgba="1.0 0.5 0.0 1"/></material>
  <material name="green"><color rgba="0.1 0.7 0.2 1"/></material>

  <link name="base_link">
    <visual>
      <origin xyz="0 0 0.02"/>
      <geometry><cylinder radius="0.10" length="0.04"/></geometry>
      <material name="grey"/>
    </visual>
  </link>

  <joint name="joint1" type="revolute">
    <parent link="base_link"/>
    <child link="link1"/>
    <origin xyz="0 0 0.04"/>
    <axis xyz="0 0 1"/>
    <limit lower="-3.14" upper="3.14" effort="10" velocity="1.0"/>
  </joint>

  <!-- Vertical link -->
  <link name="link1">
    <visual>
      <origin xyz="0 0 0.15"/>
      <geometry><cylinder radius="0.03" length="0.30"/></geometry>
      <material name="blue"/>
    </visual>
  </link>

  <joint name="joint2" type="revolute">
    <parent link="link1"/>
    <child link="link2"/>
    <origin xyz="0 0 0.30"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.57" upper="1.57" effort="10" velocity="1.0"/>
  </joint>

  <!-- Horizontal link -->
  <link name="link2">
    <visual>
      <origin xyz="0.125 0 0" rpy="0 1.5708 0"/>
      <geometry><cylinder radius="0.025" length="0.25"/></geometry>
      <material name="orange"/>
    </visual>
  </link>

  <joint name="joint3" type="revolute">
    <parent link="link2"/>
    <child link="link3"/>
    <origin xyz="0.25 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-2.35" upper="2.35" effort="10" velocity="1.0"/>
  </joint>

  <!-- Horizontal link -->
  <link name="link3">
    <visual>
      <origin xyz="0.10 0 0" rpy="0 1.5708 0"/>
      <geometry><cylinder radius="0.02" length="0.20"/></geometry>
      <material name="green"/>
    </visual>
  </link>

  <joint name="tool_joint" type="fixed">
    <parent link="link3"/>
    <child link="tool0"/>
    <origin xyz="0.20 0 0"/>
  </joint>

  <link name="tool0"/>
</robot>
```

### fkine/fk_node.py
```python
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
```

### launch/fkine.launch.py
```python
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('fkine')
    with open(os.path.join(share, 'urdf', 'fkine.urdf')) as f:
        robot_description = f.read()

    return LaunchDescription([
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': robot_description}]),
        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui'),
        Node(package='fkine', executable='fk_node', output='screen'),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(share, 'rviz', 'fkine.rviz')]),
    ])
```

### rviz/fkine.rviz
```yaml
Panels:
  - Class: rviz_common/Displays
    Name: Displays
Visualization Manager:
  Global Options:
    Fixed Frame: base_link
  Displays:
    - Class: rviz_default_plugins/Grid
      Name: Grid
      Enabled: true
    - Class: rviz_default_plugins/RobotModel
      Name: RobotModel
      Enabled: true
      Description Source: Topic
      Description Topic:
        Value: /robot_description
        Durability Policy: Transient Local
    - Class: rviz_default_plugins/TF
      Name: TF
      Enabled: true
      Marker Scale: 0.3
  Tools:
    - Class: rviz_default_plugins/MoveCamera
  Views:
    Current:
      Class: rviz_default_plugins/Orbit
      Distance: 1.6
      Focal Point: {X: 0, Y: 0, Z: 0.25}
      Pitch: 0.4
      Yaw: 0.8
```

## License
Apache-2.0
