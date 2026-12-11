import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'patrol_system'

# models/ con sottocartelle: ogni file va nella sua cartella corrispondente
models_files = []
for root, _, files in os.walk('models'):
    if files:
        models_files.append((
            os.path.join('share', package_name, root),
            [os.path.join(root, f) for f in files]))

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        ('share/' + package_name + '/maps', glob('maps/*')),
        ('share/' + package_name + '/worlds', glob('worlds/*')),
    ] + models_files,
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='rosuser',
    maintainer_email='rosuser@todo.todo',
    description='Sistema di pattugliamento autonomo con Nav2 e patrol_robot',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'test_waypoints = patrol_system.test_waypoints:main',
            'patrol_bt = patrol_system.behaviors.patrol_tree:main',
        ],
    },
)
