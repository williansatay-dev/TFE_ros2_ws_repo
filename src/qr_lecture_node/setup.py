from setuptools import setup, find_packages

package_name = 'qr_lecture_node'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'opencv-python-headless', 'cv_bridge', 'pyzbar'],
    zip_safe=True,
    maintainer='willians',
    maintainer_email='willians3004@hotmail.com',
    description='QR detection and spatial information publisher',
    license='Apache 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'qr_lecture_node = qr_lecture_node.qr_lecture_node:main',
        ],
    },
)
