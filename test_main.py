#!/usr/bin/env python3
"""Comprehensive unit tests for envchk."""

import os
import unittest
from unittest.mock import patch
from io import StringIO
import sys

# Import the main module
import main


class TestEnvchkValidation(unittest.TestCase):
    """Test environment variable validation logic."""

    def setUp(self):
        """Set up test environment."""
        # Clear environment variables that might interfere
        self.original_env = os.environ.copy()
        for key in list(os.environ.keys()):
            if key.startswith('TEST_'):
                del os.environ[key]

    def tearDown(self):
        """Restore original environment."""
        os.environ.clear()
        os.environ.update(self.original_env)

    def test_validate_required_present(self):
        """Test that required variables present pass validation."""
        os.environ['TEST_VAR'] = 'value'
        errors = main.validate_env({'TEST_VAR': {'required': True}})
        self.assertEqual(errors, [])

    def test_validate_required_missing(self):
        """Test that required variables missing fail validation."""
        errors = main.validate_env({'TEST_VAR': {'required': True}})
        self.assertEqual(len(errors), 1)
        self.assertIn('TEST_VAR', errors[0])
        self.assertIn('required', errors[0].lower())

    def test_validate_type_string(self):
        """Test string type validation."""
        os.environ['TEST_VAR'] = 'hello'
        errors = main.validate_env({'TEST_VAR': {'type': 'string'}})
        self.assertEqual(errors, [])

    def test_validate_type_int_valid(self):
        """Test integer type validation with valid input."""
        os.environ['TEST_VAR'] = '42'
        errors = main.validate_env({'TEST_VAR': {'type': 'int'}})
        self.assertEqual(errors, [])

    def test_validate_type_int_invalid(self):
        """Test integer type validation with invalid input."""
        os.environ['TEST_VAR'] = 'not_a_number'
        errors = main.validate_env({'TEST_VAR': {'type': 'int'}})
        self.assertEqual(len(errors), 1)
        self.assertIn('TEST_VAR', errors[0])
        self.assertIn('int', errors[0].lower())

    def test_validate_type_bool_valid(self):
        """Test boolean type validation with valid inputs."""
        for value in ['true', 'false', '1', '0', 'yes', 'no']:
            os.environ['TEST_VAR'] = value
            errors = main.validate_env({'TEST_VAR': {'type': 'bool'}})
            self.assertEqual(errors, [], f"Failed for value: {value}")

    def test_validate_type_bool_invalid(self):
        """Test boolean type validation with invalid input."""
        os.environ['TEST_VAR'] = 'maybe'
        errors = main.validate_env({'TEST_VAR': {'type': 'bool'}})
        self.assertEqual(len(errors), 1)

    def test_validate_pattern_match(self):
        """Test pattern validation with matching value."""
        os.environ['TEST_VAR'] = 'test@example.com'
        errors = main.validate_env({'TEST_VAR': {'pattern': r'^[\w.]+@[\w.]+$'}})
        self.assertEqual(errors, [])

    def test_validate_pattern_no_match(self):
        """Test pattern validation with non-matching value."""
        os.environ['TEST_VAR'] = 'invalid-email'
        errors = main.validate_env({'TEST_VAR': {'pattern': r'^[\w.]+@[\w.]+$'}})
        self.assertEqual(len(errors), 1)
        self.assertIn('TEST_VAR', errors[0])

    def test_validate_choices_valid(self):
        """Test choices validation with valid value."""
        os.environ['TEST_VAR'] = 'production'
        errors = main.validate_env({'TEST_VAR': {'choices': ['development', 'staging', 'production']}})
        self.assertEqual(errors, [])

    def test_validate_choices_invalid(self):
        """Test choices validation with invalid value."""
        os.environ['TEST_VAR'] = 'invalid'
        errors = main.validate_env({'TEST_VAR': {'choices': ['development', 'staging', 'production']}})
        self.assertEqual(len(errors), 1)
        self.assertIn('TEST_VAR', errors[0])

    def test_validate_default_used(self):
        """Test that default value is used when variable is missing."""
        errors = main.validate_env({'TEST_VAR': {'default': 'default_value'}})
        self.assertEqual(errors, [])
        self.assertEqual(os.environ.get('TEST_VAR'), 'default_value')

    def test_validate_multiple_variables(self):
        """Test validation of multiple variables."""
        os.environ['VAR1'] = 'value1'
        os.environ['VAR2'] = '42'
        config = {
            'VAR1': {'required': True},
            'VAR2': {'type': 'int'},
            'VAR3': {'default': 'default'}
        }
        errors = main.validate_env(config)
        self.assertEqual(errors, [])

    def test_validate_multiple_errors(self):
        """Test that multiple errors are collected."""
        os.environ['VAR1'] = 'not_an_int'
        config = {
            'VAR1': {'type': 'int'},
            'VAR2': {'required': True}
        }
        errors = main.validate_env(config)
        self.assertEqual(len(errors), 2)

    @patch('sys.stdout', new_callable=StringIO)
    def test_main_success(self, mock_stdout):
        """Test main function with valid configuration."""
        os.environ['TEST_VAR'] = 'value'
        test_config = {'TEST_VAR': {'required': True}}
        with patch('main.load_config', return_value=test_config):
            with patch('sys.exit') as mock_exit:
                main.main()
                mock_exit.assert_not_called()

    @patch('sys.stderr', new_callable=StringIO)
    def test_main_failure(self, mock_stderr):
        """Test main function with validation errors."""
        test_config = {'MISSING_VAR': {'required': True}}
        with patch('main.load_config', return_value=test_config):
            with patch('sys.exit') as mock_exit:
                main.main()
                mock_exit.assert_called_once_with(1)


class TestConfigLoading(unittest.TestCase):
    """Test configuration loading logic."""

    def test_load_config_returns_dict(self):
        """Test that load_config returns a dictionary."""
        config = main.load_config()
        self.assertIsInstance(config, dict)

    def test_config_structure(self):
        """Test that config has expected structure."""
        config = main.load_config()
        for key, value in config.items():
            self.assertIsInstance(key, str)
            self.assertIsInstance(value, dict)


if __name__ == '__main__':
    unittest.main()
