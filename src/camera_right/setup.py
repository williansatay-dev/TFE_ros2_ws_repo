from setuptools import find_packages, setup

package_name = 'camera_right'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'opencv-python-headless', 'cv_bridge'],
    zip_safe=True,
    maintainer='willians',
    maintainer_email='willians3004@hotmail.com',
    description='Right camera node for ROS2 (video1)',
    license='Apache 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'camera_right = camera_right.camera_node:main',
        ],
    },
)
