"""
Form Filler
Fills form fields with user data.
"""

import logging
import time
from typing import Optional, Dict, Any
from pathlib import Path

try:
    from playwright.sync_api import Page, Locator
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    Page = Locator = None

from .form_detector import FormDetector

logger = logging.getLogger(__name__)


class FormFiller:
    """Fills form fields with user profile data."""

    def __init__(self, page: Page, detector: FormDetector):
        """
        Initialize FormFiller.

        Args:
            page: Playwright Page object
            detector: FormDetector instance
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright is not installed")

        self.page = page
        self.detector = detector
        logger.debug("FormFiller initialized")

    def fill_text_field(self, locator: Locator, value: str, delay: int = 50) -> bool:
        """
        Fill a text input field.

        Args:
            locator: Field locator
            value: Value to fill
            delay: Delay between keystrokes in ms (for human-like typing)

        Returns:
            True if successful, False otherwise
        """
        try:
            # Clear existing value
            locator.clear()

            # Type with delay for human-like behavior
            locator.type(value, delay=delay)

            logger.debug(f"Filled text field with: {value}")
            return True

        except Exception as e:
            logger.error(f"Error filling text field: {e}")
            return False

    def select_dropdown_option(self, locator: Locator, value: str) -> bool:
        """
        Select an option from a dropdown.

        Args:
            locator: Dropdown locator
            value: Option value or text to select

        Returns:
            True if successful, False otherwise
        """
        try:
            # Try to select by value
            try:
                locator.select_option(value=value)
                logger.debug(f"Selected dropdown option by value: {value}")
                return True
            except Exception:
                pass

            # Try to select by label
            try:
                locator.select_option(label=value)
                logger.debug(f"Selected dropdown option by label: {value}")
                return True
            except Exception:
                pass

            logger.warning(f"Could not select dropdown option: {value}")
            return False

        except Exception as e:
            logger.error(f"Error selecting dropdown option: {e}")
            return False

    def upload_file(self, locator: Locator, file_path: str) -> bool:
        """
        Upload a file to a file input.

        Args:
            locator: File input locator
            file_path: Path to file to upload

        Returns:
            True if successful, False otherwise
        """
        try:
            if not Path(file_path).exists():
                logger.error(f"File not found: {file_path}")
                return False

            locator.set_input_files(file_path)
            logger.info(f"Uploaded file: {file_path}")
            return True

        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            return False

    def check_checkbox(self, locator: Locator, checked: bool = True) -> bool:
        """
        Check or uncheck a checkbox.

        Args:
            locator: Checkbox locator
            checked: Whether to check (True) or uncheck (False)

        Returns:
            True if successful, False otherwise
        """
        try:
            if checked:
                locator.check()
                logger.debug("Checked checkbox")
            else:
                locator.uncheck()
                logger.debug("Unchecked checkbox")
            return True

        except Exception as e:
            logger.error(f"Error setting checkbox: {e}")
            return False

    def fill_personal_info(self, personal_data: Dict[str, Any]) -> Dict[str, bool]:
        """
        Fill personal information fields.

        Args:
            personal_data: Dictionary containing personal information

        Returns:
            Dictionary mapping field names to success status
        """
        results = {}

        # First name
        field = self.detector.find_field(['firstName', 'first_name', 'First Name', 'fname'])
        if field:
            results['first_name'] = self.fill_text_field(field, personal_data.get('first_name', ''))

        # Last name
        field = self.detector.find_field(['lastName', 'last_name', 'Last Name', 'lname'])
        if field:
            results['last_name'] = self.fill_text_field(field, personal_data.get('last_name', ''))

        # Email
        field = self.detector.find_field(['email', 'Email', 'emailAddress', 'email_address'])
        if field:
            results['email'] = self.fill_text_field(field, personal_data.get('email', ''))

        # Phone
        field = self.detector.find_field(['phone', 'Phone', 'phoneNumber', 'phone_number', 'Phone Number'])
        if field:
            results['phone'] = self.fill_text_field(field, personal_data.get('phone', ''))

        # Address
        address = personal_data.get('address', {})

        # City
        field = self.detector.find_field(['city', 'City'])
        if field:
            results['city'] = self.fill_text_field(field, address.get('city', ''))

        # State
        field = self.detector.find_field(['state', 'State', 'stateProvince', 'State/Province'])
        if field:
            field_type = self.detector.get_field_type(field)
            if field_type == 'select':
                results['state'] = self.select_dropdown_option(field, address.get('state', ''))
            else:
                results['state'] = self.fill_text_field(field, address.get('state', ''))

        # Zip code
        field = self.detector.find_field(['zip', 'zipCode', 'zip_code', 'Zip Code', 'postalCode', 'Postal Code'])
        if field:
            results['zip'] = self.fill_text_field(field, address.get('zip', ''))

        # Country
        field = self.detector.find_field(['country', 'Country'])
        if field:
            field_type = self.detector.get_field_type(field)
            if field_type == 'select':
                results['country'] = self.select_dropdown_option(field, address.get('country', ''))
            else:
                results['country'] = self.fill_text_field(field, address.get('country', ''))

        # LinkedIn
        field = self.detector.find_field(['linkedin', 'LinkedIn', 'linkedInUrl', 'LinkedIn Profile'])
        if field:
            results['linkedin'] = self.fill_text_field(field, personal_data.get('linkedin', ''))

        # Website
        field = self.detector.find_field(['website', 'Website', 'portfolioUrl', 'Portfolio'])
        if field:
            results['website'] = self.fill_text_field(field, personal_data.get('website', ''))

        logger.info(f"Filled personal info: {sum(results.values())}/{len(results)} fields")
        return results

    def fill_education(self, education_data: list[Dict[str, Any]]) -> bool:
        """
        Fill education information.

        Args:
            education_data: List of education entries

        Returns:
            True if successful, False otherwise
        """
        if not education_data:
            logger.warning("No education data provided")
            return False

        # For MVP, fill first education entry
        # TODO: Handle multiple education entries in Phase 3
        edu = education_data[0]

        results = {}

        # School name
        field = self.detector.find_field(['school', 'School', 'university', 'University', 'institutionName'])
        if field:
            results['school'] = self.fill_text_field(field, edu.get('school', ''))

        # Degree
        field = self.detector.find_field(['degree', 'Degree', 'degreeType'])
        if field:
            field_type = self.detector.get_field_type(field)
            if field_type == 'select':
                results['degree'] = self.select_dropdown_option(field, edu.get('degree', ''))
            else:
                results['degree'] = self.fill_text_field(field, edu.get('degree', ''))

        # Field of study
        field = self.detector.find_field(['major', 'Major', 'field', 'Field of Study', 'fieldOfStudy'])
        if field:
            results['field'] = self.fill_text_field(field, edu.get('field', ''))

        # Graduation year
        field = self.detector.find_field(['graduationYear', 'graduation_year', 'Graduation Year', 'endYear'])
        if field:
            results['graduation_year'] = self.fill_text_field(field, str(edu.get('graduation_year', '')))

        # GPA
        field = self.detector.find_field(['gpa', 'GPA'])
        if field:
            gpa = edu.get('gpa', '')
            if gpa:
                results['gpa'] = self.fill_text_field(field, str(gpa))

        logger.info(f"Filled education info: {sum(results.values())}/{len(results)} fields")
        return len(results) > 0

    def upload_resume(self, resume_path: str) -> bool:
        """
        Upload resume file.

        Args:
            resume_path: Path to resume file

        Returns:
            True if successful, False otherwise
        """
        # Common selectors for resume upload
        field = self.detector.find_field(
            ['resume', 'Resume', 'cv', 'CV', 'resumeUpload', 'cvUpload'],
            strategies=['name', 'aria-label']
        )

        if not field:
            # Try to find file input by type
            try:
                field = self.page.locator('input[type="file"]').first
                if field.count() == 0:
                    field = None
            except Exception:
                field = None

        if field:
            return self.upload_file(field, resume_path)
        else:
            logger.warning("Could not find resume upload field")
            return False

    def click_button(self, button_text: str, exact: bool = False) -> bool:
        """
        Click a button.

        Args:
            button_text: Text on the button
            exact: Whether to match text exactly

        Returns:
            True if successful, False otherwise
        """
        button = self.detector.find_button(button_text, exact=exact)

        if button:
            try:
                button.click()
                logger.info(f"Clicked button: {button_text}")
                time.sleep(1)  # Wait for any page transitions
                return True
            except Exception as e:
                logger.error(f"Error clicking button '{button_text}': {e}")
                return False
        else:
            logger.warning(f"Button not found: {button_text}")
            return False
