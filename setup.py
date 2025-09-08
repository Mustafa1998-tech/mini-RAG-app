from setuptools import setup, find_packages

setup(
    name="mini-rag-app",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        'fastapi>=0.68.0',
        'uvicorn[standard]>=0.15.0',
        'python-dotenv>=0.19.0',
        'pytest>=7.0.0',
        'pytest-cov>=4.0.0',
        'httpx>=0.24.0',
    ],
    python_requires='>=3.7',
)
