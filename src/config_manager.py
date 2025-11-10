"""
Configuration Manager
Handles loading and validating user profile configuration.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages user profile configuration."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize ConfigManager.

        Args:
            config_path: Path to user profile JSON file.
                        Defaults to config/user_profile.json
        """
        if config_path is None:
            self.config_path = Path(__file__).parent.parent / "config" / "user_profile.json"
        else:
            self.config_path = Path(config_path)

        self.profile: Dict[str, Any] = {}
        self._loaded = False

    def load(self) -> Dict[str, Any]:
        """
        Load user profile from JSON file.

        Returns:
            Dictionary containing user profile data.

        Raises:
            FileNotFoundError: If config file doesn't exist.
            json.JSONDecodeError: If config file is invalid JSON.
        """
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"Config file not found: {self.config_path}\n"
                f"Please copy config/user_profile.template.json to "
                f"config/user_profile.json and fill in your information."
            )

        logger.info(f"Loading configuration from {self.config_path}")

        with open(self.config_path, 'r') as f:
            self.profile = json.load(f)

        self._loaded = True
        logger.info("Configuration loaded successfully")

        return self.profile

    def validate(self) -> tuple[bool, list[str]]:
        """
        Validate required fields in user profile.

        Returns:
            Tuple of (is_valid, list of error messages)
        """
        if not self._loaded:
            return False, ["Configuration not loaded"]

        errors = []

        # Check required personal information
        required_personal = ['first_name', 'last_name', 'email', 'phone']
        personal = self.profile.get('personal', {})

        for field in required_personal:
            if not personal.get(field):
                errors.append(f"Missing required field: personal.{field}")

        # Check address
        address = personal.get('address', {})
        required_address = ['city', 'state', 'country']
        for field in required_address:
            if not address.get(field):
                errors.append(f"Missing required field: personal.address.{field}")

        # Check resume file exists
        documents = self.profile.get('documents', {})
        resume_path = documents.get('resume_path')

        if not resume_path:
            errors.append("Missing required field: documents.resume_path")
        elif not os.path.exists(resume_path):
            errors.append(f"Resume file not found: {resume_path}")

        # Check education
        education = self.profile.get('education', [])
        if not education or len(education) == 0:
            errors.append("At least one education entry is required")
        else:
            for i, edu in enumerate(education):
                required_edu = ['degree', 'field', 'school', 'graduation_year']
                for field in required_edu:
                    if not edu.get(field):
                        errors.append(f"Missing required field: education[{i}].{field}")

        is_valid = len(errors) == 0

        if is_valid:
            logger.info("Configuration validation passed")
        else:
            logger.error(f"Configuration validation failed: {len(errors)} errors")
            for error in errors:
                logger.error(f"  - {error}")

        return is_valid, errors

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a value from the profile using dot notation.

        Args:
            key: Key path using dot notation (e.g., 'personal.first_name')
            default: Default value if key not found

        Returns:
            Value at the key path, or default if not found
        """
        if not self._loaded:
            raise RuntimeError("Configuration not loaded. Call load() first.")

        keys = key.split('.')
        value = self.profile

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value

    def get_personal_info(self) -> Dict[str, Any]:
        """Get personal information section."""
        return self.profile.get('personal', {})

    def get_education(self) -> list[Dict[str, Any]]:
        """Get education history."""
        return self.profile.get('education', [])

    def get_work_experience(self) -> list[Dict[str, Any]]:
        """Get work experience history."""
        return self.profile.get('work_experience', [])

    def get_resume_path(self) -> Optional[str]:
        """Get path to resume file."""
        return self.profile.get('documents', {}).get('resume_path')

    def get_cover_letter_path(self) -> Optional[str]:
        """Get path to cover letter file."""
        return self.profile.get('documents', {}).get('cover_letter_path')
