"""
main.py
-------
Entry point for the Mini Paint vector drawing application.

Usage:
    python main.py
"""

import sys
import os

# Ensure the project root is on the path when run directly
sys.path.insert(0, os.path.dirname(__file__))

from app import MiniPaintApp


def main() -> None:
    app = MiniPaintApp()
    app.run()


if __name__ == "__main__":
    main()
