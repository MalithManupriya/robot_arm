import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_dir = get_package_share_directory('robot_description')
    world_file = os.path.join(pkg_dir, 'worlds', 'empty.world')
    display_launch_file = os.path.join(pkg_dir, 'launch', 'display.launch.py')
    controllers_file = os.path.join(pkg_dir, 'config', 'controllers.yaml')
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation time'
        ),
        # Start Gazebo
        ExecuteProcess(
            cmd=['gz', 'sim', world_file, '-v'],
            output='screen'
        ),
        # Start State Publisher and RViz
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(display_launch_file),
            launch_arguments={'use_sim_time': use_sim_time}.items()
        ),
        # Spawn robot after 5s
        TimerAction(
            period=5.0,
            actions=[
                Node(
                    package='ros_gz_sim',
                    executable='create',
                    arguments=[
                        '-topic', 'robot_description',
                        '-name', 'GP7_Robot'
                    ],
                    output='screen'
                )
            ]
        ),
        # Spawn controller manager and controllers after 7s
        TimerAction(
            period=7.0,
            actions=[
                Node(
                    package='controller_manager',
                    executable='ros2_control_node',
                    parameters=[controllers_file],
                    output='screen'
                ),
                Node(
                    package='controller_manager',
                    executable='spawner',
                    arguments=['joint_state_broadcaster'],
                    output='screen'
                ),
                Node(
                    package='controller_manager',
                    executable='spawner',
                    arguments=['joint_trajectory_controller', '-c', '/controller_manager'],
                    output='screen'
                )
            ]
        ),
    ])