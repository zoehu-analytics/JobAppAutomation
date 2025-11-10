"""
Application Controller
Orchestrates the job application automation flow.
"""

import logging
import time
from typing import Optional, Dict, Any

try:
    from playwright.sync_api import Page
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    Page = None

from .browser_controller import BrowserController
from .config_manager import ConfigManager
from .form_detector import FormDetector
from .form_filler import FormFiller

logger = logging.getLogger(__name__)


class ApplicationController:
    """Controls the end-to-end job application process."""

    def __init__(
        self,
        config_manager: ConfigManager,
        browser_controller: BrowserController
    ):
        """
        Initialize ApplicationController.

        Args:
            config_manager: ConfigManager instance
            browser_controller: BrowserController instance
        """
        self.config = config_manager
        self.browser = browser_controller
        self.page: Optional[Page] = None
        self.detector: Optional[FormDetector] = None
        self.filler: Optional[FormFiller] = None

        logger.info("ApplicationController initialized")

    def start(self) -> None:
        """Start the browser and initialize components."""
        logger.info("Starting application controller...")

        # Start browser
        self.page = self.browser.start()

        # Initialize detector and filler
        self.detector = FormDetector(self.page)
        self.filler = FormFiller(self.page, self.detector)

        logger.info("Application controller started")

    def navigate_to_job(self, job_url: str) -> bool:
        """
        Navigate to job posting.

        Args:
            job_url: URL of the job posting

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Navigating to job posting: {job_url}")
            self.browser.navigate(job_url)

            # Take screenshot
            self.browser.screenshot("01_job_posting")

            return True

        except Exception as e:
            logger.error(f"Error navigating to job: {e}")
            return False

    def click_apply_button(self) -> bool:
        """
        Click the "Apply" button to start application.

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Looking for Apply button...")

            # Common Apply button texts
            apply_texts = ['Apply', 'Apply Now', 'Apply for this job', 'Submit Application']

            for text in apply_texts:
                button = self.detector.find_button(text)
                if button:
                    logger.info(f"Found Apply button: {text}")
                    button.click()
                    time.sleep(2)  # Wait for page load

                    # Take screenshot
                    self.browser.screenshot("02_after_apply_click")

                    return True

            logger.warning("Apply button not found")
            return False

        except Exception as e:
            logger.error(f"Error clicking apply button: {e}")
            return False

    def fill_application_form(self) -> Dict[str, Any]:
        """
        Fill out the application form with user data.

        Returns:
            Dictionary with results of form filling
        """
        results = {
            'personal_info': {},
            'education': False,
            'resume': False
        }

        try:
            logger.info("Filling application form...")

            # Fill personal information
            personal_data = self.config.get_personal_info()
            results['personal_info'] = self.filler.fill_personal_info(personal_data)

            # Add human-like delay
            self.browser.human_delay(1, 2)

            # Take screenshot
            self.browser.screenshot("03_personal_info_filled")

            # Upload resume
            resume_path = self.config.get_resume_path()
            if resume_path:
                results['resume'] = self.filler.upload_resume(resume_path)
                self.browser.human_delay(1, 2)

            # Fill education
            education_data = self.config.get_education()
            if education_data:
                results['education'] = self.filler.fill_education(education_data)
                self.browser.human_delay(1, 2)

            # Take screenshot
            self.browser.screenshot("04_form_filled")

            logger.info("Application form filled")
            return results

        except Exception as e:
            logger.error(f"Error filling application form: {e}")
            return results

    def handle_next_page(self) -> bool:
        """
        Click "Next" or "Continue" button to move to next page.

        Returns:
            True if button found and clicked, False otherwise
        """
        try:
            # Common next button texts
            next_texts = ['Next', 'Continue', 'Save and Continue', 'Proceed']

            for text in next_texts:
                button = self.detector.find_button(text)
                if button and self.detector.is_field_visible(button):
                    logger.info(f"Found Next button: {text}")
                    button.click()
                    time.sleep(2)  # Wait for page load
                    return True

            logger.debug("Next button not found on this page")
            return False

        except Exception as e:
            logger.error(f"Error handling next page: {e}")
            return False

    def skip_voluntary_sections(self) -> bool:
        """
        Skip or decline voluntary demographic sections.

        Returns:
            True if section skipped, False otherwise
        """
        try:
            # Check if we're on a voluntary section
            page_text = self.page.content().lower()

            if 'voluntary' in page_text or 'self-identify' in page_text or 'equal opportunity' in page_text:
                logger.info("Detected voluntary section")

                # Try to find decline/skip button
                decline_texts = [
                    'Decline to Self Identify',
                    'Decline to Answer',
                    'Decline',
                    'Skip',
                    'I choose not to answer'
                ]

                for text in decline_texts:
                    button = self.detector.find_button(text)
                    if button:
                        logger.info(f"Clicking decline button: {text}")
                        button.click()
                        time.sleep(1)
                        return True

                # If no decline button, try to just go to next page
                return self.handle_next_page()

            return False

        except Exception as e:
            logger.error(f"Error skipping voluntary section: {e}")
            return False

    def is_review_page(self) -> bool:
        """
        Check if current page is the review/submit page.

        Returns:
            True if on review page, False otherwise
        """
        try:
            page_text = self.page.content().lower()

            review_indicators = [
                'review your application',
                'review and submit',
                'review application',
                'submit application',
                'confirm and submit'
            ]

            for indicator in review_indicators:
                if indicator in page_text:
                    logger.info("Detected review/submit page")
                    return True

            # Check for submit button
            submit_button = self.detector.find_button('Submit')
            if submit_button:
                logger.info("Found Submit button - likely review page")
                return True

            return False

        except Exception as e:
            logger.error(f"Error checking for review page: {e}")
            return False

    def pause_for_review(self) -> None:
        """
        Pause execution to allow user to review before submission.
        """
        logger.info("=" * 70)
        logger.info("PAUSED FOR REVIEW")
        logger.info("=" * 70)
        logger.info("Please review the application in the browser window.")
        logger.info("When you're ready, manually click the Submit button.")
        logger.info("Or close the browser to cancel.")
        logger.info("=" * 70)

        # Take final screenshot
        self.browser.screenshot("05_ready_to_submit")

        # Keep browser open
        input("\nPress Enter to close the browser...")

    def run(self, job_url: str) -> bool:
        """
        Run the complete application automation flow.

        Args:
            job_url: URL of the job posting

        Returns:
            True if successful, False otherwise
        """
        try:
            # Start browser
            self.start()

            # Navigate to job
            if not self.navigate_to_job(job_url):
                return False

            # Click apply button
            if not self.click_apply_button():
                logger.warning("Could not find Apply button - may need manual intervention")
                logger.info("Please manually click the Apply button if needed")
                time.sleep(5)

            # Fill application form
            results = self.fill_application_form()
            logger.info(f"Form filling results: {results}")

            # Navigate through multi-page application
            max_pages = 10  # Safety limit
            for page_num in range(max_pages):
                logger.info(f"Checking page {page_num + 1}...")

                # Check if we're on review page
                if self.is_review_page():
                    logger.info("Reached review page")
                    break

                # Try to skip voluntary sections
                if self.skip_voluntary_sections():
                    continue

                # Try to go to next page
                if self.handle_next_page():
                    continue

                # If we can't find next button, we might be done
                logger.info("No more pages to navigate")
                break

            # Pause for user review
            self.pause_for_review()

            logger.info("Application automation completed successfully")
            return True

        except Exception as e:
            logger.error(f"Error in application flow: {e}")
            return False

        finally:
            # Note: We don't stop the browser here to allow user to review
            # User can close browser manually or press Enter
            pass

    def stop(self) -> None:
        """Stop the browser and cleanup."""
        if self.browser:
            self.browser.stop()
        logger.info("Application controller stopped")
