from setuptools import setup, find_packages

package_name = 'ai_right_node'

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
        'opencv-python-headless',
        'cv_bridge',
        'numpy',
        'ultralytics'   # ya no necesitamos tflite-runtime
    ],
    zip_safe=True,
    maintainer='willians',
    maintainer_email='willians3004@hotmail.com',
    description='AI node using YOLOv8 (best.pt) to detect plants from camera',
    license='Apache 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'ai_right_node = ai_right_node.ai_right_node:main',
        ],
    },
)
