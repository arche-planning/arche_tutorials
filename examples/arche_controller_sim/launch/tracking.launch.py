# SPDX-License-Identifier: Apache-2.0
"""Whole-body tracking in simulation (fr3 or pinned humanoid, mock or MuJoCo)."""
from pathlib import Path
import shutil
import tempfile

from arche_controller_sim.model import ROBOTS, tracking_robot
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, RegisterEventHandler, Shutdown
from launch.event_handlers import OnProcessExit, OnShutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def setup(context):
    argument = LaunchConfiguration
    backend = argument('backend').perform(context)
    robot = argument('robot').perform(context)
    headless = argument('headless').perform(context).lower() == 'true'
    namespace = argument('namespace').perform(context).strip('/')
    if not namespace:
        raise ValueError('a nonempty namespace is required for simulation isolation')
    directory = Path(tempfile.mkdtemp(prefix=f'arche-{robot}-'))
    try:
        spec = tracking_robot(directory, robot, backend, headless)
    except Exception:
        shutil.rmtree(directory)
        raise
    common = {'use_sim_time': backend == 'mujoco'}
    hardware = {'robot_description': spec['hardware_urdf']}
    model = {
        'robot_description': spec['model_urdf'],
        'robot_description_semantic': spec['semantic'],
        'robot_description_spheres': spec['spheres'],
    }
    remappings = [('/tf', f'/{namespace}/tf'), ('/tf_static', f'/{namespace}/tf_static')]

    def node(package, executable, name=None, parameters=None, **kwargs):
        return Node(package=package, executable=executable, name=name, namespace=namespace,
                    parameters=[common] + (parameters or []), output='screen',
                    remappings=remappings, **kwargs)

    publisher = node('robot_state_publisher', 'robot_state_publisher', parameters=[hardware])
    control = node(
        'mujoco_ros2_control' if backend == 'mujoco' else 'controller_manager',
        'ros2_control_node', name='controller_manager', parameters=[hardware, spec['config']],
        on_exit=Shutdown())

    def spawner(controller):
        return node('controller_manager', 'spawner', arguments=[
            controller, '-c', f'/{namespace}/controller_manager',
            '--controller-manager-timeout', '30', '--param-file', spec['config']])

    jsb = spawner('joint_state_broadcaster')
    controller = spawner('arche_controller')
    arche = node('arche_ros2', 'arche_node', name='arche_node', parameters=[model, {
        'base_type': spec['base_type'],
        'controller_name': 'arche_controller',
        'planning.planners': ['ompl/RRTConnect'],
        'planning.group': spec['group'],
    }])
    manager = node(
        'nav2_lifecycle_manager', 'lifecycle_manager', name='lifecycle_manager',
        parameters=[{
            'autostart': True,
            'bond_timeout': 0.0,
            'node_names': ['arche_node'],
        }])

    def after_jsb(event, _context):
        if event.returncode:
            return [Shutdown(reason='joint state broadcaster failed')]
        return [controller]

    def after_controller(event, _context):
        if event.returncode:
            return [Shutdown(reason='arche_controller failed')]
        return [manager]

    def cleanup(*_):
        shutil.rmtree(directory, ignore_errors=True)

    return [RegisterEventHandler(OnShutdown(on_shutdown=cleanup)),
            RegisterEventHandler(OnProcessExit(target_action=jsb, on_exit=after_jsb)),
            RegisterEventHandler(OnProcessExit(target_action=controller, on_exit=after_controller)),
            publisher, control, arche, jsb]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('robot', default_value='fr3', choices=list(ROBOTS)),
        DeclareLaunchArgument('backend', default_value='mock', choices=['mock', 'mujoco']),
        DeclareLaunchArgument('headless', default_value='true', choices=['true', 'false']),
        DeclareLaunchArgument('namespace', default_value='arche_sim'),
        OpaqueFunction(function=setup),
    ])
