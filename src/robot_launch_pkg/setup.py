from setuptools import setup

package_name = 'robot_launch_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],  
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='willi',
    maintainer_email='willi@willi-desktop',
    description='Launch all robot nodes',
    license='Apache 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        ],
    },

data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['robot_launch_pkg/all_nodes_launch.py']),
],


)
