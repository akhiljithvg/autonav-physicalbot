import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    package_name = 'diff_drive_robot'
    pkg_share = get_package_share_directory(package_name)

    lidar_port = LaunchConfiguration('lidar_port')
    lidar_baudrate = LaunchConfiguration('lidar_baudrate')
    motor_port = LaunchConfiguration('motor_port')
    motor_baudrate = LaunchConfiguration('motor_baudrate')

    declare_lidar_port = DeclareLaunchArgument(
        'lidar_port', default_value='/dev/ttyUSB0',
        description='Serial port for RPLidar'
    )
    declare_lidar_baud = DeclareLaunchArgument(
        'lidar_baudrate', default_value='115200',
        description='Baudrate for RPLidar (115200 for A1/A2, 256000 for A2M12/A3/S1)'
    )
    declare_motor_port = DeclareLaunchArgument(
        'motor_port', default_value='/dev/ttyUSB1',
        description='Serial port for Arduino/ESP32 motor controller'
    )
    declare_motor_baud = DeclareLaunchArgument(
        'motor_baudrate', default_value='57600',
        description='Baudrate for Arduino/ESP32 motor controller'
    )

    rsp_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch', 'rsp.launch.py')
        ),
        launch_arguments={'use_sim_time': 'false'}.items(),
    )

    rplidar_node = Node(
        package='rplidar_ros',
        executable='rplidar_composition',
        name='rplidar_node',
        respawn=True,
        respawn_delay=2.0,
        parameters=[{
            'serial_port': lidar_port,
            'serial_baudrate': ParameterValue(lidar_baudrate, value_type=int),
            'frame_id': 'laser_frame',
            'angle_compensate': True,
        }],
        output='screen',
    )

    motor_bridge_node = Node(
        package=package_name,
        executable='serial_motor_bridge.py',
        name='serial_motor_bridge',
        parameters=[{
            'serial_port': motor_port,
            'baud_rate': ParameterValue(motor_baudrate, value_type=int),
        }],
        output='screen',
    )

    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        parameters=[
            os.path.join(pkg_share, 'config', 'ekf.yaml'),
            {'use_sim_time': False},
        ],
        output='screen',
    )

    return LaunchDescription([
        declare_lidar_port,
        declare_lidar_baud,
        declare_motor_port,
        declare_motor_baud,
        rsp_launch,
        rplidar_node,
        motor_bridge_node,
        ekf_node,
    ])
