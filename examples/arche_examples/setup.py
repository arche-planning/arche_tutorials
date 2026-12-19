# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Arche Maintainers
from setuptools import find_packages, setup

package_name = 'arche_examples'

setup(
    name=package_name,
    version='2.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    scripts=['scripts/mobile_manipulator_demo.py'],
    zip_safe=True,
    maintainer='Vishnuprasad Prachandabhanu',
    maintainer_email='vishnu.pbhat93@gmail.com',
    description='Example client scripts driving the Arche action servers.',
    license='Apache-2.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'arm_only_demo = arche_examples.arm_only_demo:main',
            'mobile_manipulator_demo = arche_examples.mobile_manipulator_demo:main',
        ],
    },
)
