#!/usr/bin/env python3
"""
HTML to PNG Converter

Converts HTML wireframes to PNG images using headless Chromium.
Useful for sharing wireframes or importing to design tools like Figma.

Usage:
    python tools/convert_html_to_png.py wireframe.html
    python tools/convert_html_to_png.py wireframe.html --output custom_name.png
    python tools/convert_html_to_png.py wireframe.html --width 1920 --height 1080
"""

import argparse
import asyncio
import sys
import logging
from pathlib import Path
from typing import Optional, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class HTMLToPNGConverter:
    """Convert HTML files to PNG images using headless browser."""
    
    def __init__(self, width: int = 1200, height: int = 800, scale: float = 2.0):
        """
        Initialize converter.
        
        Args:
            width: Viewport width in pixels
            height: Viewport height in pixels  
            scale: Device scale factor for high-DPI output
        """
        self.width = width
        self.height = height
        self.scale = scale
    
    async def convert_with_playwright(self, html_path: Path, output_path: Path) -> bool:
        """Convert HTML to PNG using Playwright."""
        if not PLAYWRIGHT_AVAILABLE:
            logger.error("Playwright not available. Install with: pip install playwright")
            return False
        
        try:
            async with async_playwright() as p:
                # Launch headless Chromium
                browser = await p.chromium.launch(headless=True)
                
                # Create page with specified viewport
                page = await browser.new_page(
                    viewport={"width": self.width, "height": self.height},
                    device_scale_factor=self.scale
                )
                
                # Navigate to HTML file
                file_url = f"file://{html_path.absolute()}"
                await page.goto(file_url, wait_until="networkidle")
                
                # Wait for any dynamic content to load
                await page.wait_for_timeout(1000)
                
                # Take screenshot
                await page.screenshot(
                    path=str(output_path),
                    full_page=True,  # Capture entire page content
                    type="png"
                )
                
                await browser.close()
                
            logger.info(f"✅ Converted {html_path.name} → {output_path.name}")
            return True
            
        except Exception as e:
            logger.error(f"Playwright conversion failed: {e}")
            return False
    
    def convert_with_wkhtmltopdf(self, html_path: Path, output_path: Path) -> bool:
        """Convert HTML to PNG using wkhtmltopdf as fallback."""
        try:
            import subprocess
            
            # Use wkhtmltoimage (part of wkhtmltopdf package)
            cmd = [
                "wkhtmltoimage",
                "--format", "png",
                "--width", str(self.width),
                "--height", str(self.height),
                "--quality", "100",
                str(html_path),
                str(output_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✅ Converted {html_path.name} → {output_path.name}")
                return True
            else:
                logger.error(f"wkhtmltoimage failed: {result.stderr}")
                return False
                
        except FileNotFoundError:
            logger.error("wkhtmltoimage not found. Install with: apt-get install wkhtmltopdf")
            return False
        except Exception as e:
            logger.error(f"wkhtmltoimage conversion failed: {e}")
            return False
    
    async def convert(self, html_path: Path, output_path: Optional[Path] = None) -> Optional[Path]:
        """
        Convert HTML file to PNG.
        
        Args:
            html_path: Path to HTML file
            output_path: Output PNG path (optional, auto-generated if None)
            
        Returns:
            Path to generated PNG file, or None if conversion failed
        """
        if not html_path.exists():
            logger.error(f"HTML file not found: {html_path}")
            return None
        
        # Auto-generate output path if not provided
        if output_path is None:
            output_path = html_path.with_suffix('.png')
        
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Try Playwright first (preferred method)
        if await self.convert_with_playwright(html_path, output_path):
            return output_path
        
        # Fallback to wkhtmltoimage
        logger.info("Falling back to wkhtmltoimage...")
        if self.convert_with_wkhtmltopdf(html_path, output_path):
            return output_path
        
        logger.error("All conversion methods failed")
        return None


async def main():
    """Command-line interface for HTML to PNG conversion."""
    parser = argparse.ArgumentParser(
        description="Convert HTML wireframes to PNG images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python tools/convert_html_to_png.py wireframe.html
  python tools/convert_html_to_png.py wireframe.html --output design.png
  python tools/convert_html_to_png.py wireframe.html --width 1920 --height 1080
  python tools/convert_html_to_png.py outputs/*.html  # Batch convert
        """
    )
    
    parser.add_argument("html_files", nargs="+", help="HTML file(s) to convert")
    parser.add_argument("--output", "-o", help="Output PNG file path")
    parser.add_argument("--width", "-w", type=int, default=1200, help="Viewport width (default: 1200)")
    parser.add_argument("--height", type=int, default=800, help="Viewport height (default: 800)")
    parser.add_argument("--scale", "-s", type=float, default=2.0, help="Device scale factor (default: 2.0)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize converter
    converter = HTMLToPNGConverter(
        width=args.width,
        height=args.height,
        scale=args.scale
    )
    
    # Process files
    html_files = []
    for pattern in args.html_files:
        path = Path(pattern)
        if path.is_file():
            html_files.append(path)
        else:
            # Handle glob patterns
            html_files.extend(path.parent.glob(path.name))
    
    if not html_files:
        logger.error("No HTML files found")
        sys.exit(1)
    
    # Convert files
    success_count = 0
    for html_file in html_files:
        logger.info(f"Converting {html_file}...")
        
        # Determine output path
        if len(html_files) == 1 and args.output:
            output_path = Path(args.output)
        else:
            output_path = None  # Auto-generate
        
        # Convert
        result_path = await converter.convert(html_file, output_path)
        if result_path:
            success_count += 1
            print(f"📸 {html_file} → {result_path}")
        else:
            print(f"❌ Failed: {html_file}")
    
    # Summary
    print(f"\n🎉 Converted {success_count}/{len(html_files)} files successfully")
    
    if success_count == 0:
        print("\n💡 Setup help:")
        print("   Option 1 - Install Playwright: pip install playwright && playwright install chromium")
        print("   Option 2 - Install wkhtmltopdf: https://wkhtmltopdf.org/downloads.html")
        sys.exit(1)


# Utility function for use in other scripts
async def convert_html_to_png(
    html_path: str, 
    output_path: Optional[str] = None,
    width: int = 1200,
    height: int = 800,
    scale: float = 2.0
) -> Optional[str]:
    """
    Utility function to convert HTML to PNG.
    
    Args:
        html_path: Path to HTML file
        output_path: Output PNG path (optional)
        width: Viewport width
        height: Viewport height
        scale: Device scale factor
        
    Returns:
        Path to generated PNG file, or None if failed
    """
    converter = HTMLToPNGConverter(width, height, scale)
    
    html_file = Path(html_path)
    output_file = Path(output_path) if output_path else None
    
    result = await converter.convert(html_file, output_file)
    return str(result) if result else None


if __name__ == "__main__":
    asyncio.run(main())
