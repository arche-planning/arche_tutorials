# SPDX-License-Identifier: Apache-2.0
from glob import glob

from setuptools import setup

setup(
    name='arche_simulation', version='2.0.0', packages=['arche_simulation'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/arche_simulation']),
                ('share/arche_simulation', ['package.xml']),
                ('share/arche_simulation/launch', glob('launch/*.launch.py')),
                ('share/arche_simulation/config', glob('config/*.yaml'))],
    install_requires=['setuptools'], zip_safe=True,
    maintainer='Vishnuprasad Prachandabhanu', maintainer_email='vishnu.pbhat93@gmail.com',
    description='FR3 mock and MuJoCo simulation examples for Arche', license='Apache-2.0',
)
