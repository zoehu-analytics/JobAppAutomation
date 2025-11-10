"""
Tests for ConfigManager
"""

import pytest
import json
import tempfile
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.config_manager import ConfigManager


@pytest.fixture
def sample_config():
    """Create a sample configuration."""
    return {
        "personal": {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "phone": "+1-555-123-4567",
            "address": {
                "city": "San Francisco",
                "state": "CA",
                "country": "USA"
            }
        },
        "education": [
            {
                "degree": "Bachelor of Science",
                "field": "Computer Science",
                "school": "University of Test",
                "graduation_year": "2020"
            }
        ],
        "documents": {
            "resume_path": "/tmp/test_resume.pdf"
        }
    }


@pytest.fixture
def config_file(sample_config, tmp_path):
    """Create a temporary config file."""
    config_path = tmp_path / "test_config.json"

    with open(config_path, 'w') as f:
        json.dump(sample_config, f)

    return config_path


@pytest.fixture
def resume_file(tmp_path):
    """Create a temporary resume file."""
    resume_path = tmp_path / "test_resume.pdf"
    resume_path.write_text("Test resume content")
    return resume_path


def test_load_config(config_file):
    """Test loading configuration from file."""
    config_manager = ConfigManager(str(config_file))
    profile = config_manager.load()

    assert profile is not None
    assert profile['personal']['first_name'] == 'John'
    assert profile['personal']['last_name'] == 'Doe'


def test_load_nonexistent_config():
    """Test loading non-existent configuration file."""
    config_manager = ConfigManager('/nonexistent/config.json')

    with pytest.raises(FileNotFoundError):
        config_manager.load()


def test_validate_valid_config(config_file, resume_file):
    """Test validation of valid configuration."""
    # Update config with valid resume path
    with open(config_file, 'r') as f:
        config = json.load(f)

    config['documents']['resume_path'] = str(resume_file)

    with open(config_file, 'w') as f:
        json.dump(config, f)

    config_manager = ConfigManager(str(config_file))
    config_manager.load()

    is_valid, errors = config_manager.validate()

    assert is_valid
    assert len(errors) == 0


def test_validate_missing_required_field(config_file):
    """Test validation with missing required field."""
    # Load and modify config
    with open(config_file, 'r') as f:
        config = json.load(f)

    # Remove required field
    del config['personal']['email']

    with open(config_file, 'w') as f:
        json.dump(config, f)

    config_manager = ConfigManager(str(config_file))
    config_manager.load()

    is_valid, errors = config_manager.validate()

    assert not is_valid
    assert any('email' in error.lower() for error in errors)


def test_get_method(config_file):
    """Test get method with dot notation."""
    config_manager = ConfigManager(str(config_file))
    config_manager.load()

    assert config_manager.get('personal.first_name') == 'John'
    assert config_manager.get('personal.address.city') == 'San Francisco'
    assert config_manager.get('nonexistent.key', 'default') == 'default'


def test_get_personal_info(config_file):
    """Test get_personal_info method."""
    config_manager = ConfigManager(str(config_file))
    config_manager.load()

    personal = config_manager.get_personal_info()

    assert personal['first_name'] == 'John'
    assert personal['last_name'] == 'Doe'
    assert personal['email'] == 'john.doe@example.com'


def test_get_education(config_file):
    """Test get_education method."""
    config_manager = ConfigManager(str(config_file))
    config_manager.load()

    education = config_manager.get_education()

    assert len(education) == 1
    assert education[0]['degree'] == 'Bachelor of Science'
    assert education[0]['school'] == 'University of Test'
