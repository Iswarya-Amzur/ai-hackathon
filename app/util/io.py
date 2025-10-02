"""
I/O utilities for file operations and path handling.
"""

import os
import re
from pathlib import Path


def write_text(path: str, content: str) -> str:
    """
    Write text content to a file, ensuring parent directories exist.
    
    Args:
        path: File path to write to
        content: Text content to write
        
    Returns:
        The path that was written to
        
    Raises:
        OSError: If file cannot be written
    """
    try:
        file_path = Path(path)
        # Ensure parent directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write content to file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        return str(file_path)
    except Exception as e:
        raise OSError(f"Failed to write file {path}: {e}")


def safe_name(text: str) -> str:
    """
    Convert text to a filesystem-safe slug.
    
    Args:
        text: Input text to convert
        
    Returns:
        Filesystem-safe slug (lowercase, alphanumeric + hyphens)
    """
    # Convert to lowercase and replace spaces with hyphens
    slug = text.lower().strip()
    
    # Replace multiple spaces/special chars with single hyphen
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_-]+', '-', slug)
    
    # Remove leading/trailing hyphens and limit length
    slug = slug.strip('-')[:50]
    
    # Ensure we have something valid
    if not slug:
        slug = "untitled"
        
    return slug
