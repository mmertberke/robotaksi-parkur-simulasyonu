from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    world = Path(__file__).resolve().parents[1] / 'worlds' / 'test_alani.sdf'
    return LaunchDescription([
        DeclareLaunchArgument('world', default_value=str(world)),
        ExecuteProcess(cmd=['ign', 'gazebo', '-r', LaunchConfiguration('world')], output='screen'),
        Node(package='robotaxi_sim', executable='serit_algila'),
        Node(package='robotaxi_sim', executable='lokalizasyon'),
        Node(package='ros_gz_bridge', executable='parameter_bridge', arguments=[
            '/robotaksi/on_kamera@sensor_msgs/msg/Image[ignition.msgs.Image',
            '/model/robotaksi/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist',
            '/robotaksi/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU',
            '/model/robotaksi/odometry@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
            '/robotaksi/ground_truth@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
            '/world/test_alani/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock',
        ], remappings=[('/world/test_alani/clock', '/clock')]),
    ])
