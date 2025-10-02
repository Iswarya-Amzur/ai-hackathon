"""
Setup configuration for Hackathon in a Box.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
if requirements_path.exists():
    with open(requirements_path, "r", encoding="utf-8") as f:
        requirements = [
            line.strip() 
            for line in f.readlines() 
            if line.strip() and not line.startswith("#")
        ]
else:
    requirements = [
        "langgraph>=0.2.0",
        "langchain>=0.1.0",
        "langchain-openai>=0.1.0",
        "pydantic>=2.0.0",
        "python-dotenv>=1.0.0",
        "click>=8.1.0",
        "rich>=13.0.0",
        "httpx>=0.25.0",
        "aiofiles>=23.0.0",
    ]

setup(
    name="hackathon-in-a-box",
    version="1.0.0",
    author="Hackathon in a Box Team",
    author_email="hello@hackathon-in-a-box.ai",
    description="AI-Powered Hackathon Project Generator using LangGraph",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/hackathon-in-a-box/hackathon-in-a-box",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Code Generators",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-mock>=3.12.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.8.0",
            "ipython>=8.18.0",
            "jupyter>=1.0.0",
        ],
        "full": [
            "spacy>=3.7.0",
            "transformers>=4.36.0",
            "torch>=2.1.0",
            "chromadb>=0.4.0",
            "selenium>=4.16.0",
            "playwright>=1.40.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "hackathon-box=hackathon_in_a_box.cli:cli",
            "hiab=hackathon_in_a_box.cli:cli",
        ],
    },
    include_package_data=True,
    package_data={
        "hackathon_in_a_box": [
            "templates/*.j2",
            "templates/**/*.j2",
            "examples/*.yaml",
            "examples/*.json",
        ],
    },
    keywords=[
        "hackathon",
        "ai",
        "langgraph",
        "langchain",
        "project-generator",
        "automation",
        "agents",
        "llm",
        "orchestration"
    ],
    project_urls={
        "Bug Reports": "https://github.com/hackathon-in-a-box/hackathon-in-a-box/issues",
        "Source": "https://github.com/hackathon-in-a-box/hackathon-in-a-box",
        "Documentation": "https://hackathon-in-a-box.readthedocs.io/",
    },
)
