import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'robot_lidar_stress'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'),
            glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Giuseppe Marcone',
    maintainer_email='giuseppe@poliba.it',
    description='LiDAR Gaussian noise injection and AMCL/Nav2 stress testing',
    license='MIT',
    extras_require={
        'test': ['pytest'],
    },
    entry_points={
        'console_scripts': [
            'lidar_noise = robot_lidar_stress.lidar_noise:main',
        ],
    },
)