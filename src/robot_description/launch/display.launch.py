import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    # Get package directory
    pkg_dir = get_package_share_directory('robot_description')
    xacro_file = os.path.join(pkg_dir, 'urdf', 'GP7_Robot_A1_ZAxis_A2.urdf.xacro')
    rviz_config_file = os.path.join(pkg_dir, 'rviz', 'robot_config.rviz')
    
    # Process xacro file
    doc = xacro.process_file(xacro_file)
    robot_desc = doc.toxml()
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    gui_arg = LaunchConfiguration('gui', default='false')
    
    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation (Gazebo) clock if true'
        ),
        DeclareLaunchArgument(
            'gui',
            default_value='false',
            description='Launch joint_state_publisher_gui for manual joint control'
        ),
        
        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[
                {'robot_description': robot_desc},
                {'use_sim_time': use_sim_time},
                {'publish_frequency': 50.0},
            ],
        ),
        
        # Joint State Publisher GUI (optional, only when gui:=true)
        Node(
            condition=IfCondition(gui_arg),
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            output='screen',
            parameters=[
                {'use_sim_time': use_sim_time},
            ]
        ),
        
        # RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_file] if os.path.isfile(rviz_config_file) else [],
            parameters=[
                {'use_sim_time': use_sim_time},
            ],
        ),
    ])