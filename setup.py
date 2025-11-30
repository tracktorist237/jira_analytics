from setuptools import setup, find_packages

setup(
    name="jira-analytics",
    version="1.0.0",
    description="Программное средство для аналитики задач JIRA",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "requests>=2.28.0",
        "matplotlib>=3.5.0",
        "pandas>=1.5.0",
        "numpy>=1.21.0",
        "PyYAML>=6.0",
    ],
    python_requires=">=3.8",
    author="Analytics Team",
    author_email="team@example.com",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
)