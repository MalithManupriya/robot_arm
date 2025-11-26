import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    
    pkg_dir = get_package_share_directory('robot_description')
    
    world_file = os.path.join(pkg_dir, 'worlds', 'empty.world')
    display_launch_file = os.path.join(pkg_dir, 'launch', 'display.launch.py')
    
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    
    gazebo_resource_path = SetEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH',
        os.path.join(pkg_dir) + ':' + os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    )
    
    return LaunchDescription([
        gazebo_resource_path,
        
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
        
        # Wait for Gazebo to start
        ExecuteProcess(
            cmd=['sleep', '5'],
            output='screen'
        ),
        
        # Start Robot State Publisher and RViz
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(display_launch_file),
            launch_arguments={'use_sim_time': use_sim_time}.items()
        ),
        
        # Wait a bit more
        ExecuteProcess(
            cmd=['sleep', '3'],
            output='screen'
        ),
        
        # Spawn robot
        Node(
            package='ros_gz_sim',
            executable='create',
            arguments=[
                '-topic', 'robot_description',
                '-name', 'GP7_Robot'
            ],
            output='screen'
        ),
    ])
