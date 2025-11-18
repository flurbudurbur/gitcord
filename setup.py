"""Setup script for Discord-GitHub Sync Bot."""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="discord-github-sync-bot",
    version="0.1.0",
    author="Your Name",
    description="Bidirectional sync between Discord forum channels and GitHub issues",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/gitSyncBot",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=[
        "py-cord>=2.6.1",
        "PyGithub>=2.4.0",
        "fastapi>=0.115.0",
        "uvicorn[standard]>=0.32.0",
        "aiosqlite>=0.20.0",
        "python-dotenv>=1.0.1",
        "httpx>=0.27.2",
        "cryptography>=43.0.1",
    ],
    extras_require={
        "dev": [
            "pytest>=8.3.3",
            "pytest-asyncio>=0.24.0",
            "black>=24.0.0",
            "flake8>=7.0.0",
            "mypy>=1.10.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "discord-github-sync=main:main",
        ],
    },
)
