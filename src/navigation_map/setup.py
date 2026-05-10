from setuptools import find_packages, setup

package_name = 'navigation_map'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=[
        'setuptools',
        'shapely',
    ],
    zip_safe=True,
    maintainer='willians',
    maintainer_email='willians3004@hotmail.com',
    description='Navigation map node: GPS boundary check, QR spatial region logging, and weed heatmap logic',
    license='Apache 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'navigation_map = navigation_map.navigation_map:main',
        ],
    },
)
