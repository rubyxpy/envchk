"""Comprehensive unit tests for envchk."""
import unittest
import os
from unittest.mock import patch
from io import StringIO
import sys

# Import the main module
import main


class TestEnvChk(unittest.TestCase):
    """Test cases for environment variable checking functionality."""

    def setUp(self):
        """Set up test fixtures."""
        # Store original environment
        self.original_env = os.environ.copy()

    def tearDown(self):
        """Restore original environment after each test."""
        os.environ.clear()
        os.environ.update(self.original_env)

    def test_check_env_var_present(self):
        """Test checking for a present environment variable."""
        os.environ['TEST_VAR'] = 'test_value'
        result = main.check_env_var('TEST_VAR')
        self.assertTrue(result)

    def test_check_env_var_missing(self):
        """Test checking for a missing environment variable."""
        if 'MISSING_VAR' in os.environ:
            del os.environ['MISSING_VAR']
        result = main.check_env_var('MISSING_VAR')
        self.assertFalse(result)

    def test_check_env_var_empty_string(self):
        """Test checking for an environment variable with empty string value."""
        os.environ['EMPTY_VAR'] = ''
        result = main.check_env_var('EMPTY_VAR')
        self.assertTrue(result)  # Empty string is still set

    def test_validate_env_vars_all_present(self):
        """Test validation when all required variables are present."""
        os.environ['VAR1'] = 'value1'
        os.environ['VAR2'] = 'value2'
        os.environ['VAR3'] = 'value3'
        
        missing = main.validate_env_vars(['VAR1', 'VAR2', 'VAR3'])
        self.assertEqual(missing, [])

    def test_validate_env_vars_some_missing(self):
        """Test validation when some required variables are missing."""
        os.environ['VAR1'] = 'value1'
        if 'VAR2' in os.environ:
            del os.environ['VAR2']
        if 'VAR3' in os.environ:
            del os.environ['VAR3']
        
        missing = main.validate_env_vars(['VAR1', 'VAR2', 'VAR3'])
        self.assertEqual(set(missing), {'VAR2', 'VAR3'})

    def test_validate_env_vars_all_missing(self):
        """Test validation when all required variables are missing."""
        for var in ['MISSING1', 'MISSING2', 'MISSING3']:
            if var in os.environ:
                del os.environ[var]
        
        missing = main.validate_env_vars(['MISSING1', 'MISSING2', 'MISSING3'])
        self.assertEqual(set(missing), {'MISSING1', 'MISSING2', 'MISSING3'})

    def test_validate_env_vars_empty_list(self):
        """Test validation with an empty list of required variables."""
        missing = main.validate_env_vars([])
        self.assertEqual(missing, [])

    @patch('sys.stdout', new_callable=StringIO)
    def test_print_results_all_present(self, mock_stdout):
        """Test output when all variables are present."""
        os.environ['VAR1'] = 'value1'
        os.environ['VAR2'] = 'value2'
        
        main.print_results(['VAR1', 'VAR2'], [])
        output = mock_stdout.getvalue()
        
        self.assertIn('All required environment variables are set', output)

    @patch('sys.stdout', new_callable=StringIO)
    def test_print_results_some_missing(self, mock_stdout):
        """Test output when some variables are missing."""
        main.print_results(['VAR1', 'VAR2'], ['VAR2'])
        output = mock_stdout.getvalue()
        
        self.assertIn('Missing environment variables', output)
        self.assertIn('VAR2', output)

    @patch('sys.argv', ['main.py', 'VAR1', 'VAR2', 'VAR3'])
    @patch('sys.stdout', new_callable=StringIO)
    def test_main_with_args(self, mock_stdout):
        """Test main function with command line arguments."""
        os.environ['VAR1'] = 'value1'
        os.environ['VAR2'] = 'value2'
        if 'VAR3' in os.environ:
            del os.environ['VAR3']
        
        exit_code = main.main()
        output = mock_stdout.getvalue()
        
        self.assertEqual(exit_code, 1)  # Should fail due to missing VAR3
        self.assertIn('VAR3', output)

    @patch('sys.argv', ['main.py'])
    @patch('sys.stdout', new_callable=StringIO)
    def test_main_no_args(self, mock_stdout):
        """Test main function with no command line arguments."""
        exit_code = main.main()
        output = mock_stdout.getvalue()
        
        self.assertEqual(exit_code, 0)
        self.assertIn('Usage', output)

    def test_get_env_value(self):
        """Test getting environment variable value."""
        os.environ['TEST_GET'] = 'test_value'
        value = main.get_env_value('TEST_GET')
        self.assertEqual(value, 'test_value')

    def test_get_env_value_missing(self):
        """Test getting missing environment variable value."""
        if 'MISSING_GET' in os.environ:
            del os.environ['MISSING_GET']
        value = main.get_env_value('MISSING_GET')
        self.assertIsNone(value)

    def test_get_env_value_with_default(self):
        """Test getting environment variable value with default."""
        if 'MISSING_DEFAULT' in os.environ:
            del os.environ['MISSING_DEFAULT']
        value = main.get_env_value('MISSING_DEFAULT', 'default_value')
        self.assertEqual(value, 'default_value')


if __name__ == '__main__':
    unittest.main()
