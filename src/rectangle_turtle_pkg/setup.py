from setuptools import find_packages, setup

package_name = 'rectangle_turtle_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Mehmet Eker',
    maintainer_email='mehmeteker190@gmail.com',
    description='Turtlesim ile dikdörtgen çizen FSM + P-kontrolcü düğümü',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'rectangle_turtle = rectangle_turtle_pkg.rectangle_turtle:main',
        ],
    },
)
