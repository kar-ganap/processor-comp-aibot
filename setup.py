import os
from setuptools import setup, find_packages

# Read requirements
with open('requirements.txt') as f:
    requirements = f.read().splitlines()

# Read README for long description
with open('README.md', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='aibot',
    version='1.0.0',
    description='Automated competitive analysis tool for Intel/AMD processor benchmarks',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Kartik Ganapathi',
    python_requires='>=3.9',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    include_package_data=True,
    package_data={
        'aibot': ['*.hdf5', '*.h5'],
    },
    entry_points={
        'console_scripts': [
            'aibot=aibot.aibot_main:aibot',
        ],
    },
    install_requires=requirements,
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
    ],
)
