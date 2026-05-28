"""Formatters for environment variable output and reporting."""

from typing import Dict, List, Optional, Any
import json


def format_table(data: Dict[str, Any], headers: Optional[List[str]] = None) -> str:
    """Format environment variable data as a simple ASCII table.
    
    Args:
        data: Dictionary of environment variable names to values
        headers: Optional list of column headers (default: ['Variable', 'Value'])
    
    Returns:
        Formatted table string
    """
    if not data:
        return "No environment variables to display."
    
    if headers is None:
        headers = ['Variable', 'Value']
    
    # Calculate column widths
    col1_width = max(len(headers[0]), max(len(str(k)) for k in data.keys()))
    col2_width = max(len(headers[1]), max(len(str(v)) for v in data.values()))
    
    # Build table
    separator = f"+{'-' * (col1_width + 2)}+{'-' * (col2_width + 2)}+"
    header_row = f"| {headers[0]:<{col1_width}} | {headers[1]:<{col2_width}} |"
    
    lines = [separator, header_row, separator]
    
    for key, value in sorted(data.items()):
        row = f"| {str(key):<{col1_width}} | {str(value):<{col2_width}} |"
        lines.append(row)
    
    lines.append(separator)
    
    return "\n".join(lines)


def format_json(data: Dict[str, Any], pretty: bool = True) -> str:
    """Format environment variable data as JSON.
    
    Args:
        data: Dictionary of environment variable names to values
        pretty: Whether to use pretty printing (default: True)
    
    Returns:
        JSON formatted string
    """
    if pretty:
        return json.dumps(data, indent=2, sort_keys=True)
    return json.dumps(data, sort_keys=True)


def format_env_file(data: Dict[str, Any], quote_values: bool = True) -> str:
    """Format environment variable data as .env file format.
    
    Args:
        data: Dictionary of environment variable names to values
        quote_values: Whether to quote values (default: True)
    
    Returns:
        .env file formatted string
    """
    lines: List[str] = []
    
    for key, value in sorted(data.items()):
        if quote_values:
            lines.append(f'{key}="{value}"')
        else:
            lines.append(f"{key}={value}")
    
    return "\n".join(lines)


def format_shell_export(data: Dict[str, Any]) -> str:
    """Format environment variable data as shell export statements.
    
    Args:
        data: Dictionary of environment variable names to values
    
    Returns:
        Shell export commands string
    """
    lines: List[str] = []
    
    for key, value in sorted(data.items()):
        # Escape single quotes in values
        escaped_value = str(value).replace("'", "'\\''")
        lines.append(f"export {key}='{escaped_value}'")
    
    return "\n".join(lines)


def format_missing_vars(missing: List[str], prefix: str = "Missing") -> str:
    """Format a list of missing environment variables as a readable message.
    
    Args:
        missing: List of missing variable names
        prefix: Prefix for the message (default: 'Missing')
    
    Returns:
        Formatted error message
    """
    if not missing:
        return "All required variables are set."
    
    count = len(missing)
    var_list = ", ".join(sorted(missing))
    
    return f"{prefix} {count} environment variable{'s' if count != 1 else ''}: {var_list}"


def format_validation_report(
    results: Dict[str, Dict[str, Any]],
    show_passed: bool = False
) -> str:
    """Format validation results as a detailed report.
    
    Args:
        results: Dictionary mapping variable names to validation results
                 Each result should have 'valid' (bool) and 'message' (str) keys
        show_passed: Whether to show passed validations (default: False)
    
    Returns:
        Formatted validation report
    """
    if not results:
        return "No validation results to display."
    
    lines: List[str] = ["Validation Report", "=" * 50]
    
    passed = 0
    failed = 0
    
    for var_name in sorted(results.keys()):
        result = results[var_name]
        is_valid = result.get('valid', False)
        message = result.get('message', 'No message')
        
        if is_valid:
            passed += 1
            if show_passed:
                lines.append(f"✓ {var_name}: {message}")
        else:
            failed += 1
            lines.append(f"✗ {var_name}: {message}")
    
    lines.append("=" * 50)
    lines.append(f"Passed: {passed}, Failed: {failed}, Total: {passed + failed}")
    
    return "\n".join(lines)
