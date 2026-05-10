from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
import os

def generate_launch_description():
    install_path = os.environ.get('COLCON_PREFIX_PATH', '/home/willi/ros2_ws/install')
    
    ai_node_script_path = os.path.join(
        install_path, 
        'ai_right_node', 
        'lib', 
        'python3.12', 
        'site-packages', 
        'ai_right_node', 
        'ai_right_node.py'
    )
    
    #Definición de Nodo para ai_right_node

    ai_right_node_proc = ExecuteProcess(
        cmd=[
            'python3',              ai_node_script_path
        ],
        name='ai_right_node',
        output='screen',
        emulate_tty=True,
    )

    # Nodos Estándar con launch_ros.actions.Node
    
    motor_controller_node = Node(
        package='motor_controller',
        executable='motor_controller',
        name='motor_controller_node',
        output='screen'
    )

    # PID Controller
    pid_node = Node(
        package='pid_controller',
        executable='pid_node',
        name='pid_node',
        output='screen'
    )

    # AI Front Node
    ai_front_node = Node(
        package='ai_front_node',
        executable='ai_front_node',
        name='ai_front_node',
        output='screen'
    )

    # Camera Nodes
    camera_left_node = Node(
        package='camera_left',
        executable='camera_left',
        name='camera_left_node',
        output='screen'
    )
    camera_right_node = Node(
        package='camera_right',
        executable='camera_right',
        name='camera_right_node',
        output='screen'
    )

    # GPS
    gps_node = Node(
        package='gps_node',
        executable='gps_node',
        name='gps_node',
        output='screen'
    )

    # IMU
    imu_node = Node(
        package='imu_node',
        executable='imu_node',
        name='imu_node',
        output='screen'
    )
    
    
    # Navigation Map
    navigation_map_node = Node(
        package='navigation_map',
        executable='navigation_map', 
        output='screen'
    )
    
    # QR Lecture Node
    qr_lecture_node = Node(
        package='qr_lecture_node',
        executable='qr_lecture_node', 
        name='qr_lecture_node',
        output='screen'
    )

    return LaunchDescription([
        motor_controller_node,
        pid_node,
        ai_front_node,
        
        ai_right_node_proc, 
        
        camera_left_node,
        camera_right_node,
        imu_node,
        navigation_map_node,
        qr_lecture_node,
    ])