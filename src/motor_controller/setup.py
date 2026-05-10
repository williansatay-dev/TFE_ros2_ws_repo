from setuptools import setup, find_packages

package_name = 'motor_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'gpiozero'],
    zip_safe=True,
    maintainer='willians',
    maintainer_email='willians3004@hotmail.com',
    description='Motor controller node',
    license='Apache 2.0',
entry_points={
    'console_scripts': [
        'motor_controller = motor_controller.motor_node:main',
    ],
}

)
