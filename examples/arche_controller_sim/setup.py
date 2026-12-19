# SPDX-License-Identifier: Apache-2.0
from glob import glob

from setuptools import setup

setup(
    name='arche_controller_sim', version='2.0.0', packages=['arche_controller_sim'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/arche_controller_sim']),
                ('share/arche_controller_sim', ['package.xml']),
                ('share/arche_controller_sim/launch', glob('launch/*.launch.py')),
                ('share/arche_controller_sim/config', glob('config/*.yaml'))],
    install_requires=['setuptools'], zip_safe=True,
    maintainer='Vishnuprasad Prachandabhanu', maintainer_email='vishnu.pbhat93@gmail.com',
    description='FR3 mock and MuJoCo simulation examples for Arche', license='Apache-2.0',
)
