# SPDX-License-Identifier: Apache-2.0
"""Build both descriptions from one FR3 URDF; do not copy vendor assets."""
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

from ament_index_python.packages import get_package_prefix, get_package_share_directory
import xacro
import yaml

JOINTS = [f'fr3v2_joint{i}' for i in range(1, 8)]
HOME = [0.0, -0.4, 0.0, -1.8, 0.0, 1.4, 0.7]


def descriptions(directory: Path, backend: str, headless: bool = True) -> str:
    """Return the ros2_control URDF and, for MuJoCo, write a compiled MJCF.

    MuJoCo's compiler retains the URDF inertias and transforms. Collision STL
    meshes also supply visualization; Collada visual meshes are not supported.
    Original meshes remain in franka_description with their original licenses.
    """
    if backend not in ('mock', 'mujoco'):
        raise ValueError('backend must be mock or mujoco')
    directory.mkdir(parents=True, exist_ok=True)
    franka = Path(get_package_share_directory('franka_description'))
    urdf = xacro.process_file(str(franka / 'robots/fr3v2/fr3v2.urdf.xacro'),
                              mappings={'hand': 'false', 'ros2_control': 'false'}).toxml()
    root = ET.fromstring(urdf)
    for mesh in root.findall('.//mesh'):
        uri = mesh.get('filename', '')
        if uri.startswith('package://'):
            package, relative = uri[len('package://'):].split('/', 1)
            mesh.set('filename', str(Path(get_package_share_directory(package)) / relative))
    joints = {j.get('name'): j for j in root.findall('joint') if j.get('type') == 'revolute'}
    if set(joints) != set(JOINTS):
        raise ValueError('FR3 must have exactly seven expected revolute joints')
    if backend == 'mujoco':
        # Retain fixed frames, use URDF inertial elements, omit Collada visuals.
        source = ET.fromstring(ET.tostring(root))
        for link in source.findall('link'):
            for visual in link.findall('visual'):
                link.remove(visual)
        compiler = ET.SubElement(ET.SubElement(source, 'mujoco'), 'compiler')
        compiler.set('fusestatic', 'false')
        compiler.set('discardvisual', 'true')
        source_path = directory / 'fr3.urdf'
        source_path.write_bytes(ET.tostring(source))
        mjcf = directory / 'fr3.xml'
        compile_bin = Path(get_package_prefix('mujoco_vendor')) / 'lib/mujoco_vendor/compile'
        result = subprocess.run([str(compile_bin), str(source_path), str(mjcf)],
                                check=True, capture_output=True, text=True)
        if not mjcf.exists():
            raise RuntimeError(f'MuJoCo conversion failed: {result.stdout} {result.stderr}')
        model = ET.parse(mjcf)
        scene = model.getroot()
        ET.SubElement(scene, 'option', timestep='0.002', integrator='implicitfast')
        # The URDF contains adjacent-link geometry overlap by design. Retain
        # contacts elsewhere, but exclude directly connected FR3 arm links.
        contact = ET.SubElement(scene, 'contact')
        for i in range(7):
            ET.SubElement(contact, 'exclude', body1=f'fr3v2_link{i}', body2=f'fr3v2_link{i+1}')
        actuators = ET.SubElement(scene, 'actuator')
        for name in JOINTS:
            limit = joints[name].find('limit')
            ET.SubElement(actuators, 'position', name=name, joint=name,
                          kp='2000', dampratio='1',
                          ctrlrange=f"{limit.get('lower')} {limit.get('upper')}",
                          forcerange=f"-{limit.get('effort')} {limit.get('effort')}")
        ET.SubElement(ET.SubElement(scene, 'keyframe'), 'key', name='home',
                      qpos=' '.join(map(str, HOME)), ctrl=' '.join(map(str, HOME)))
        model.write(mjcf, encoding='unicode')
        # Compile a second time to catch actuator/contact/inertia errors now.
        checked = directory / 'checked.xml'
        result = subprocess.run([str(compile_bin), str(mjcf), str(checked)],
                                check=True, capture_output=True, text=True)
        if not checked.exists():
            raise RuntimeError(f'MuJoCo model validation failed: {result.stdout} {result.stderr}')
    control = ET.SubElement(root, 'ros2_control', name='ArcheSimulation', type='system')
    hardware = ET.SubElement(control, 'hardware')
    ET.SubElement(hardware, 'plugin').text = (
        'mock_components/GenericSystem' if backend == 'mock'
        else 'mujoco_ros2_control/MujocoSystemInterface')
    if backend == 'mujoco':
        for name, value in {'mujoco_model': str(directory / 'fr3.xml'),
                            'headless': str(headless).lower(),
                            'initial_keyframe': 'home', 'sim_speed_factor': '1.0'}.items():
            ET.SubElement(hardware, 'param', name=name).text = value
    for name, position in zip(JOINTS, HOME):
        joint = ET.SubElement(control, 'joint', name=name)
        command = ET.SubElement(joint, 'command_interface', name='position')
        limit = joints[name].find('limit')
        for key, value in [('min', limit.get('lower')), ('max', limit.get('upper'))]:
            ET.SubElement(command, 'param', name=key).text = value
        state = ET.SubElement(joint, 'state_interface', name='position')
        ET.SubElement(state, 'param', name='initial_value').text = str(position)
        ET.SubElement(joint, 'state_interface', name='velocity')
    return ET.tostring(root, encoding='unicode')


# Whole-body tracking simulation (fr3 and pinned humanoid).
TIPS = {'fr3': 'fr3v2_link8', 'humanoid': 'left_rubber_hand'}
ROBOTS = tuple(TIPS)
# Home postures away from singular configurations; other joints start at zero.
HUMANOID_HOME = {'left_elbow_joint': 0.9, 'right_elbow_joint': 0.9,
                 'left_shoulder_pitch_joint': 0.3, 'right_shoulder_pitch_joint': 0.3,
                 'left_shoulder_roll_joint': 0.3, 'right_shoulder_roll_joint': -0.3}


def model_joint_order(robot):
    """Return actuated joints in model order: depth first, children sorted by joint name."""
    root = ET.fromstring(_robot_urdf(robot))
    children = {}
    for joint in root.findall('joint'):
        children.setdefault(joint.find('parent').get('link'), []).append(joint)
    names = []

    def visit(link):
        for joint in sorted(children.get(link, []), key=lambda j: j.get('name')):
            if joint.get('type') in ('revolute', 'prismatic', 'continuous'):
                names.append(joint.get('name'))
            visit(joint.find('child').get('link'))

    all_children = {j.find('child').get('link') for j in root.findall('joint')}
    for link in root.findall('link'):
        if link.get('name') not in all_children:
            visit(link.get('name'))
    return names


def _absolute_meshes(root):
    for mesh in root.findall('.//mesh'):
        uri = mesh.get('filename', '')
        if uri.startswith('package://'):
            package, relative = uri[len('package://'):].split('/', 1)
            mesh.set('filename', str(Path(get_package_share_directory(package)) / relative))


def _robot_urdf(robot):
    """Return the expanded URDF of one robot, with no ros2_control tag."""
    if robot == 'fr3':
        franka = Path(get_package_share_directory('franka_description'))
        return xacro.process_file(str(franka / 'robots/fr3v2/fr3v2.urdf.xacro'),
                                  mappings={'hand': 'false', 'ros2_control': 'false'}).toxml()
    description = Path(get_package_share_directory('arche_descriptions'))
    return xacro.process_file(str(description / f'urdf/{robot}.urdf.xacro')).toxml()


def _semantic(robot):
    if robot == 'fr3':
        franka = Path(get_package_share_directory('franka_description'))
        return xacro.process_file(str(franka / 'robots/fr3v2/fr3v2.srdf.xacro'),
                                  mappings={'hand': 'false'}).toxml()
    description = Path(get_package_share_directory('arche_descriptions'))
    return (description / f'srdf/{robot}.srdf').read_text()


def _spheres(robot):
    if robot == 'fr3':
        path = Path(get_package_share_directory('arche_descriptions')) / 'srdf/fr3_spheres.srdf'
        return path.read_text(encoding='utf-8') if path.exists() else ''
    return ''


def _home(robot, names):
    if robot == 'humanoid':
        return {name: HUMANOID_HOME.get(name, 0.0) for name in names}
    arm = dict(zip(JOINTS, HOME))
    return {name: arm.get(name, 0.0) for name in names}


def _compile_velocity_mjcf(directory, root, names, home):
    """Compile an MJCF for velocity control: no contact, gravity compensated.

    The tracker is kinematic. These bodies have no ground and no contact, so
    results say nothing about balance or contact stability.
    """
    source = ET.fromstring(ET.tostring(root))
    for link in source.findall('link'):
        for kind in ('visual', 'collision'):
            for element in link.findall(kind):
                link.remove(element)
    compiler = ET.SubElement(ET.SubElement(source, 'mujoco'), 'compiler')
    compiler.set('fusestatic', 'false')
    compiler.set('balanceinertia', 'true')
    compiler.set('boundmass', '0.01')
    compiler.set('boundinertia', '0.0001')
    source_path = directory / 'robot.urdf'
    source_path.write_bytes(ET.tostring(source))
    mjcf = directory / 'robot.xml'
    compile_bin = Path(get_package_prefix('mujoco_vendor')) / 'lib/mujoco_vendor/compile'
    subprocess.run([str(compile_bin), str(source_path), str(mjcf)], check=True,
                   capture_output=True, text=True)
    model = ET.parse(mjcf)
    scene = model.getroot()
    option = ET.SubElement(scene, 'option', timestep='0.002', integrator='implicitfast')
    ET.SubElement(option, 'flag', contact='disable')
    for body in scene.findall('.//body'):
        body.set('gravcomp', '1')
    qpos = [home.get(joint.get('name'), 0.0) for joint in scene.findall('.//joint')]
    actuators = ET.SubElement(scene, 'actuator')
    for name in names:
        ET.SubElement(actuators, 'velocity', name=name, joint=name, kv='500')
    ET.SubElement(ET.SubElement(scene, 'keyframe'), 'key', name='home',
                  qpos=' '.join(map(str, qpos)), ctrl=' '.join('0' for _ in names))
    model.write(mjcf, encoding='unicode')
    checked = directory / 'checked.xml'
    subprocess.run([str(compile_bin), str(mjcf), str(checked)], check=True,
                   capture_output=True, text=True)
    return mjcf


def tracking_robot(directory: Path, robot: str, backend: str, headless: bool = True) -> dict:
    """Describe one robot for velocity-level tracking; writes its controller YAML."""
    if robot not in ROBOTS:
        raise ValueError(f'robot must be one of {ROBOTS}')
    if backend not in ('mock', 'mujoco'):
        raise ValueError('backend must be mock or mujoco')
    directory.mkdir(parents=True, exist_ok=True)
    root = ET.fromstring(_robot_urdf(robot))
    _absolute_meshes(root)
    model_urdf = ET.tostring(root, encoding='unicode')
    names = [j.get('name') for j in root.findall('joint')
             if j.get('type') in ('revolute', 'prismatic', 'continuous')]
    home = _home(robot, names)
    semantic = _semantic(robot)
    spheres = _spheres(robot)
    plugin = 'mock_components/GenericSystem'
    parameters = {'calculate_dynamics': 'true'}
    if backend == 'mujoco':
        mjcf = _compile_velocity_mjcf(directory, root, names, home)
        plugin = 'mujoco_ros2_control/MujocoSystemInterface'
        parameters = {'mujoco_model': str(mjcf), 'headless': str(headless).lower(),
                      'initial_keyframe': 'home', 'sim_speed_factor': '1.0'}
    control = ET.SubElement(root, 'ros2_control', name='ArcheTracking', type='system')
    hardware = ET.SubElement(control, 'hardware')
    ET.SubElement(hardware, 'plugin').text = plugin
    for name, value in parameters.items():
        ET.SubElement(hardware, 'param', name=name).text = value
    for name in names:
        joint = ET.SubElement(control, 'joint', name=name)
        ET.SubElement(joint, 'command_interface', name='velocity')
        state = ET.SubElement(joint, 'state_interface', name='position')
        ET.SubElement(state, 'param', name='initial_value').text = str(home[name])
        velocity = ET.SubElement(joint, 'state_interface', name='velocity')
        ET.SubElement(velocity, 'param', name='initial_value').text = '0.0'
    group = 'left_arm' if robot == 'humanoid' else ''
    config = directory / 'controllers.yaml'
    config.write_text(yaml.safe_dump({
        '/**/controller_manager': {'ros__parameters': {
            'update_rate': 200,
            'joint_state_broadcaster': {
                'type': 'joint_state_broadcaster/JointStateBroadcaster'},
            'arche_controller': {
                'type': 'arche_ros2/ArcheController'},
        }},
        '/**/arche_controller': {'ros__parameters': {
            'joints': names,
            'command_interface': 'velocity',
            'base_type': 'fixed',
            'tip_frame': TIPS[robot],
            'group': group,
            'robot_description_semantic': semantic,
            'robot_description_spheres': spheres,
            'max_dt': 0.05,
        }},
    }))
    return {
        'hardware_urdf': ET.tostring(root, encoding='unicode'),
        'model_urdf': model_urdf,
        'semantic': semantic,
        'spheres': spheres,
        'config': str(config),
        'command_joints': names,
        'base_type': 'fixed',
        'tip': TIPS[robot],
        'group': group or 'whole_body',
        'home': home,
    }
