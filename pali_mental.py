#!/usr/bin/env python3
"""Create a palindrome from text supplied on the command line."""

import argparse


def make_palindrome(text: str) -> str:
    """Return text followed by a reversed copy of itself."""
    return text + text[::-1]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a palindrome from command-line text."
    )
    parser.add_argument("text", nargs="*", help="text to convert")
    args = parser.parse_args()

    text = " ".join(args.text) if args.text else input("Enter text: ")
    print(make_palindrome(text))


if __name__ == "__main__":
    main()
