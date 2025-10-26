import os
from setuptools import setup, find_packages

setup_dir = os.path.dirname(os.path.abspath(__file__))
requirements_path = os.path.join(setup_dir, 'pip_requirements.txt')

with open(requirements_path) as f:
    requirements = f.read().splitlines()

setup(name='aibot_kartik',
    version='0.1',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'aibot=aibot_clean.aibot_main:aibot',
        ],},
    install_requires=requirements)