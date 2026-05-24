#!/usr/bin/env python3
"""Main module for envchk - environment variable checker."""

import os
import sys
from typing import Dict, List, Optional, Set, Tuple


def parse_env_file(file_path: str) -> Set[str]:
    """Parse .env file and return set of variable names.
    
    Args:
        file_path: Path to the .env file
        
    Returns:
        Set of environment variable names found in the file
    """
    env_vars: Set[str] = set()
    
    try:
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                # Parse KEY=VALUE format
                if '=' in line:
                    key = line.split('=', 1)[0].strip()
                    if key:
                        env_vars.add(key)
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)
        
    return env_vars


def check_environment(required_vars: Set[str]) -> Tuple[List[str], List[str]]:
    """Check which required environment variables are set.
    
    Args:
        required_vars: Set of required environment variable names
        
    Returns:
        Tuple of (missing_vars, present_vars) lists
    """
    missing: List[str] = []
    present: List[str] = []
    
    for var in sorted(required_vars):
        if var in os.environ and os.environ[var]:
            present.append(var)
        else:
            missing.append(var)
            
    return missing, present


def format_report(missing: List[str], present: List[str], verbose: bool = False) -> str:
    """Format a report of environment variable status.
    
    Args:
        missing: List of missing environment variables
        present: List of present environment variables
        verbose: Whether to include present variables in output
        
    Returns:
        Formatted report string
    """
    lines: List[str] = []
    
    if missing:
        lines.append("Missing environment variables:")
        for var in missing:
            lines.append(f"  ✗ {var}")
    
    if verbose and present:
        if missing:
            lines.append("")
        lines.append("Present environment variables:")
        for var in present:
            lines.append(f"  ✓ {var}")
    
    if not missing:
        lines.append("✓ All required environment variables are set")
    
    return "\n".join(lines)


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for envchk.
    
    Args:
        args: Command line arguments (defaults to sys.argv[1:])
        
    Returns:
        Exit code (0 for success, 1 for missing vars or error)
    """
    if args is None:
        args = sys.argv[1:]
    
    verbose: bool = False
    env_file: str = '.env.example'
    
    # Parse command line arguments
    i: int = 0
    while i < len(args):
        arg = args[i]
        if arg in ('-v', '--verbose'):
            verbose = True
        elif arg in ('-h', '--help'):
            print("Usage: envchk [OPTIONS] [FILE]")
            print("")
            print("Check if required environment variables are set.")
            print("")
            print("Options:")
            print("  -v, --verbose    Show all variables (present and missing)")
            print("  -h, --help       Show this help message")
            print("")
            print("Arguments:")
            print("  FILE             Path to .env file (default: .env.example)")
            return 0
        elif not arg.startswith('-'):
            env_file = arg
        else:
            print(f"Unknown option: {arg}", file=sys.stderr)
            return 1
        i += 1
    
    # Parse environment file
    required_vars: Set[str] = parse_env_file(env_file)
    
    if not required_vars:
        print(f"No environment variables found in {env_file}")
        return 0
    
    # Check environment
    missing, present = check_environment(required_vars)
    
    # Print report
    report: str = format_report(missing, present, verbose)
    print(report)
    
    # Return exit code
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main())
