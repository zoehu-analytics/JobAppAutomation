"""
Form Field Detector
Detects and locates form fields on job application pages.
"""

import logging
from typing import Optional, List, Dict, Any

try:
    from playwright.sync_api import Page, ElementHandle, Locator
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    Page = ElementHandle = Locator = None

logger = logging.getLogger(__name__)


class FormDetector:
    """Detects form fields using multiple strategies."""

    def __init__(self, page: Page):
        """
        Initialize FormDetector.

        Args:
            page: Playwright Page object
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright is not installed")

        self.page = page
        logger.debug("FormDetector initialized")

    def find_input_by_name(self, name: str) -> Optional[Locator]:
        """
        Find input field by name attribute.

        Args:
            name: Name attribute value

        Returns:
            Locator if found, None otherwise
        """
        try:
            selector = f'input[name="{name}"], textarea[name="{name}"], select[name="{name}"]'
            locator = self.page.locator(selector).first
            if locator.count() > 0:
                logger.debug(f"Found field by name: {name}")
                return locator
        except Exception as e:
            logger.debug(f"Error finding field by name '{name}': {e}")

        return None

    def find_input_by_label(self, label_text: str, exact: bool = False) -> Optional[Locator]:
        """
        Find input field by associated label text.

        Args:
            label_text: Text content of the label
            exact: Whether to match label text exactly

        Returns:
            Locator if found, None otherwise
        """
        try:
            # Try to find label with matching text
            if exact:
                label = self.page.locator(f'label:has-text("{label_text}")').first
            else:
                # Case-insensitive partial match
                label = self.page.locator('label').filter(has_text=label_text).first

            if label.count() > 0:
                # Try to get the 'for' attribute
                for_attr = label.get_attribute('for')
                if for_attr:
                    # Find input by id
                    input_field = self.page.locator(f'#{for_attr}').first
                    if input_field.count() > 0:
                        logger.debug(f"Found field by label (via for): {label_text}")
                        return input_field

                # Try to find input within or after the label
                input_field = label.locator('input, textarea, select').first
                if input_field.count() > 0:
                    logger.debug(f"Found field by label (nested): {label_text}")
                    return input_field

        except Exception as e:
            logger.debug(f"Error finding field by label '{label_text}': {e}")

        return None

    def find_input_by_placeholder(self, placeholder: str) -> Optional[Locator]:
        """
        Find input field by placeholder attribute.

        Args:
            placeholder: Placeholder text

        Returns:
            Locator if found, None otherwise
        """
        try:
            selector = f'input[placeholder*="{placeholder}" i], textarea[placeholder*="{placeholder}" i]'
            locator = self.page.locator(selector).first
            if locator.count() > 0:
                logger.debug(f"Found field by placeholder: {placeholder}")
                return locator
        except Exception as e:
            logger.debug(f"Error finding field by placeholder '{placeholder}': {e}")

        return None

    def find_input_by_aria_label(self, aria_label: str) -> Optional[Locator]:
        """
        Find input field by aria-label attribute.

        Args:
            aria_label: ARIA label text

        Returns:
            Locator if found, None otherwise
        """
        try:
            selector = f'input[aria-label*="{aria_label}" i], textarea[aria-label*="{aria_label}" i], select[aria-label*="{aria_label}" i]'
            locator = self.page.locator(selector).first
            if locator.count() > 0:
                logger.debug(f"Found field by aria-label: {aria_label}")
                return locator
        except Exception as e:
            logger.debug(f"Error finding field by aria-label '{aria_label}': {e}")

        return None

    def find_field(self, field_identifiers: List[str], strategies: List[str] = None) -> Optional[Locator]:
        """
        Find a field using multiple strategies and identifiers.

        Args:
            field_identifiers: List of possible identifiers (names, labels, placeholders)
            strategies: List of strategies to try. Defaults to all strategies.
                       Options: 'name', 'label', 'placeholder', 'aria-label'

        Returns:
            Locator if found, None otherwise
        """
        if strategies is None:
            strategies = ['name', 'label', 'placeholder', 'aria-label']

        logger.debug(f"Searching for field with identifiers: {field_identifiers}")

        for identifier in field_identifiers:
            for strategy in strategies:
                locator = None

                if strategy == 'name':
                    locator = self.find_input_by_name(identifier)
                elif strategy == 'label':
                    locator = self.find_input_by_label(identifier)
                elif strategy == 'placeholder':
                    locator = self.find_input_by_placeholder(identifier)
                elif strategy == 'aria-label':
                    locator = self.find_input_by_aria_label(identifier)

                if locator and locator.count() > 0:
                    logger.info(f"Found field using {strategy} strategy with '{identifier}'")
                    return locator

        logger.warning(f"Field not found for identifiers: {field_identifiers}")
        return None

    def find_button(self, button_text: str, exact: bool = False) -> Optional[Locator]:
        """
        Find a button by its text.

        Args:
            button_text: Text on the button
            exact: Whether to match text exactly

        Returns:
            Locator if found, None otherwise
        """
        try:
            # Try button element
            if exact:
                locator = self.page.locator(f'button:has-text("{button_text}")').first
            else:
                locator = self.page.locator('button').filter(has_text=button_text).first

            if locator.count() > 0:
                logger.debug(f"Found button: {button_text}")
                return locator

            # Try input type=submit/button
            locator = self.page.locator(f'input[type="submit"][value*="{button_text}" i]').first
            if locator.count() > 0:
                logger.debug(f"Found submit button: {button_text}")
                return locator

            # Try link that looks like a button
            locator = self.page.locator(f'a:has-text("{button_text}")').first
            if locator.count() > 0:
                logger.debug(f"Found link button: {button_text}")
                return locator

        except Exception as e:
            logger.debug(f"Error finding button '{button_text}': {e}")

        return None

    def is_field_visible(self, locator: Locator) -> bool:
        """
        Check if a field is visible.

        Args:
            locator: Field locator

        Returns:
            True if visible, False otherwise
        """
        try:
            return locator.is_visible()
        except Exception:
            return False

    def get_field_type(self, locator: Locator) -> str:
        """
        Get the type of a form field.

        Args:
            locator: Field locator

        Returns:
            Field type ('text', 'email', 'select', 'textarea', etc.)
        """
        try:
            tag_name = locator.evaluate('el => el.tagName.toLowerCase()')

            if tag_name == 'select':
                return 'select'
            elif tag_name == 'textarea':
                return 'textarea'
            elif tag_name == 'input':
                input_type = locator.get_attribute('type') or 'text'
                return input_type.lower()
            else:
                return 'unknown'

        except Exception as e:
            logger.debug(f"Error getting field type: {e}")
            return 'unknown'
