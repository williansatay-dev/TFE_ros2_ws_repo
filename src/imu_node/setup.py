from setuptools import find_packages, setup

package_name = 'imu_node'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'pyserial'],
    zip_safe=True,
    maintainer='willians',
    maintainer_email='willians3004@hotmail.com',
    description='IMU node for ROS2 publishing data',
    license='Apache 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'imu_node = imu_node.imu_node:main',
        ],
    },
)
