# SPDX-License-Identifier: Apache-2.0
"""FR3 simulation in /arche_sim; backend:=mock|mujoco."""
from pathlib import Path
import shutil
import tempfile

from ament_index_python.packages import get_package_share_directory
from arche_controller_sim.model import descriptions
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, RegisterEventHandler, Shutdown
from launch.event_handlers import OnProcessExit, OnShutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro
import yaml


def setup(context):
    backend = LaunchConfiguration('backend').perform(context)
    headless = LaunchConfiguration('headless').perform(context).lower() == 'true'
    namespace = LaunchConfiguration('namespace').perform(context).strip('/')
    if not namespace:
        raise ValueError('a nonempty namespace is required for simulation isolation')
    directory = Path(tempfile.mkdtemp(prefix='arche-fr3-'))
    try:
        description = descriptions(directory, backend, headless)
        franka = Path(get_package_share_directory('franka_description'))
        semantic = xacro.process_file(
            str(franka / 'robots/fr3v2/fr3v2.srdf.xacro'),
            mappings={'hand': 'false'}).toxml()
        spheres_path = (
            Path(get_package_share_directory('arche_descriptions'))
            / 'srdf/fr3_spheres.srdf'
        )
        spheres = spheres_path.read_text(encoding='utf-8')
        template = Path(get_package_share_directory('arche_controller_sim')) / 'config/controllers.yaml'
        parameters = yaml.safe_load(template.read_text(encoding='utf-8'))
        controller_params = parameters['/**/arche_controller']['ros__parameters']
        controller_params['robot_description_semantic'] = semantic
        controller_params['robot_description_spheres'] = spheres
        config = str(directory / 'controllers.yaml')
        Path(config).write_text(yaml.safe_dump(parameters), encoding='utf-8')
    except Exception:
        shutil.rmtree(directory)
        raise
    common = {'use_sim_time': backend == 'mujoco'}
    robot = {
        'robot_description': description,
        'robot_description_semantic': semantic,
        'robot_description_spheres': spheres,
    }
    remappings = [('/tf', f'/{namespace}/tf'), ('/tf_static', f'/{namespace}/tf_static')]

    def node(package, executable, name=None, parameters=None, **kwargs):
        return Node(package=package, executable=executable, name=name, namespace=namespace,
                    parameters=[common] + (parameters or []), output='screen',
                    remappings=remappings, **kwargs)

    publisher = node('robot_state_publisher', 'robot_state_publisher',
                     parameters=[{'robot_description': description}])
    control = node(
        'mujoco_ros2_control' if backend == 'mujoco' else 'controller_manager',
        'ros2_control_node', name='controller_manager',
        parameters=[{'robot_description': description}, config],
        on_exit=Shutdown())

    def spawner(controller):
        return node('controller_manager', 'spawner', arguments=[
            controller, '-c', f'/{namespace}/controller_manager',
            '--controller-manager-timeout', '30', '--param-file', config])

    jsb = spawner('joint_state_broadcaster')
    controller = spawner('arche_controller')
    arche = node('arche_ros2', 'arche_node', name='arche_node', parameters=[robot, {
        'base_type': 'fixed',
        'controller_name': 'arche_controller',
        'planning.planners': ['ompl/RRTConnect'],
        'planning.group': 'whole_body',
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
        DeclareLaunchArgument('backend', default_value='mock', choices=['mock', 'mujoco']),
        DeclareLaunchArgument('headless', default_value='true', choices=['true', 'false']),
        DeclareLaunchArgument('namespace', default_value='arche_sim'),
        OpaqueFunction(function=setup),
    ])
