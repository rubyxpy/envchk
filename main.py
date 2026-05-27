#!/usr/bin/env python3
"""Main module for environment variable checking."""

import os
import sys
from typing import List, Dict, Optional, Set, Tuple


def parse_env_requirements(file_path: str) -> List[str]:
    """Parse environment variable requirements from a file.
    
    Args:
        file_path: Path to the requirements file
        
    Returns:
        List of required environment variable names
        
    Raises:
        FileNotFoundError: If the file doesn't exist
    """
    with open(file_path, 'r') as f:
        lines = f.readlines()
    
    required_vars: List[str] = []
    for line in lines:
        line = line.strip()
        if line and not line.startswith('#'):
            required_vars.append(line)
    
    return required_vars


def check_env_vars(required_vars: List[str]) -> Tuple[Set[str], Set[str]]:
    """Check which required environment variables are set.
    
    Args:
        required_vars: List of required environment variable names
        
    Returns:
        Tuple of (missing_vars, present_vars) as sets
    """
    missing: Set[str] = set()
    present: Set[str] = set()
    
    for var in required_vars:
        if var in os.environ and os.environ[var]:
            present.add(var)
        else:
            missing.add(var)
    
    return missing, present


def format_report(missing: Set[str], present: Set[str]) -> str:
    """Format a report of environment variable check results.
    
    Args:
        missing: Set of missing environment variables
        present: Set of present environment variables
        
    Returns:
        Formatted report string
    """
    report_lines: List[str] = []
    
    if present:
        report_lines.append("✓ Present environment variables:")
        for var in sorted(present):
            report_lines.append(f"  - {var}")
    
    if missing:
        if present:
            report_lines.append("")
        report_lines.append("✗ Missing environment variables:")
        for var in sorted(missing):
            report_lines.append(f"  - {var}")
    
    return "\n".join(report_lines)


def validate_env(file_path: str, verbose: bool = False) -> bool:
    """Validate environment variables against requirements file.
    
    Args:
        file_path: Path to the requirements file
        verbose: Whether to print verbose output
        
    Returns:
        True if all required variables are present, False otherwise
    """
    try:
        required_vars = parse_env_requirements(file_path)
        missing, present = check_env_vars(required_vars)
        
        if verbose or missing:
            report = format_report(missing, present)
            print(report)
        
        return len(missing) == 0
    
    except FileNotFoundError:
        print(f"Error: Requirements file '{file_path}' not found", file=sys.stderr)
        return False
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        return False


def main() -> int:
    """Main entry point for the envchk tool.
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Check required environment variables"
    )
    parser.add_argument(
        "file",
        nargs="?",
        default=".env.required",
        help="Path to requirements file (default: .env.required)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Print verbose output even when all vars are present"
    )
    
    args = parser.parse_args()
    
    success = validate_env(args.file, args.verbose)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
