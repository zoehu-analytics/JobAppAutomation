"""
Browser Controller
Manages browser automation using Playwright.
"""

import logging
import time
from pathlib import Path
from typing import Optional, Literal
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext, Playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    Page = Browser = BrowserContext = Playwright = None

logger = logging.getLogger(__name__)


class BrowserController:
    """Controls browser automation for job applications."""

    def __init__(
        self,
        headless: bool = False,
        browser_type: Literal['chromium', 'firefox', 'webkit'] = 'chromium',
        screenshot_dir: Optional[str] = None
    ):
        """
        Initialize BrowserController.

        Args:
            headless: Run browser in headless mode
            browser_type: Type of browser to use
            screenshot_dir: Directory to save screenshots
        """
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError(
                "Playwright is not installed. Install it with: pip install playwright && playwright install"
            )

        self.headless = headless
        self.browser_type = browser_type
        self.screenshot_dir = Path(screenshot_dir) if screenshot_dir else Path("screenshots")
        self.screenshot_dir.mkdir(exist_ok=True)

        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

        logger.info(f"Initialized BrowserController (headless={headless}, browser={browser_type})")

    def start(self) -> Page:
        """
        Start browser and create a new page.

        Returns:
            Playwright Page object
        """
        logger.info("Starting browser...")

        self.playwright = sync_playwright().start()

        # Select browser type
        if self.browser_type == 'chromium':
            browser_launcher = self.playwright.chromium
        elif self.browser_type == 'firefox':
            browser_launcher = self.playwright.firefox
        elif self.browser_type == 'webkit':
            browser_launcher = self.playwright.webkit
        else:
            raise ValueError(f"Invalid browser type: {self.browser_type}")

        # Launch browser
        self.browser = browser_launcher.launch(headless=self.headless)

        # Create context with realistic settings
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        # Create new page
        self.page = self.context.new_page()

        logger.info("Browser started successfully")
        return self.page

    def navigate(self, url: str, wait_until: str = 'networkidle') -> None:
        """
        Navigate to a URL.

        Args:
            url: URL to navigate to
            wait_until: When to consider navigation succeeded
                       ('load', 'domcontentloaded', 'networkidle')
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        logger.info(f"Navigating to {url}")
        self.page.goto(url, wait_until=wait_until)
        logger.info("Navigation complete")

    def wait_for_selector(
        self,
        selector: str,
        timeout: int = 30000,
        state: str = 'visible'
    ) -> None:
        """
        Wait for a selector to appear.

        Args:
            selector: CSS selector or text selector
            timeout: Maximum time to wait in milliseconds
            state: State to wait for ('attached', 'detached', 'visible', 'hidden')
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        logger.debug(f"Waiting for selector: {selector}")
        self.page.wait_for_selector(selector, timeout=timeout, state=state)

    def screenshot(self, name: str = None) -> str:
        """
        Take a screenshot of current page.

        Args:
            name: Optional name for screenshot file

        Returns:
            Path to saved screenshot
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        if name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = f"screenshot_{timestamp}.png"
        elif not name.endswith('.png'):
            name = f"{name}.png"

        screenshot_path = self.screenshot_dir / name
        self.page.screenshot(path=str(screenshot_path), full_page=True)

        logger.info(f"Screenshot saved: {screenshot_path}")
        return str(screenshot_path)

    def human_delay(self, min_seconds: float = 0.5, max_seconds: float = 2.0) -> None:
        """
        Add a human-like delay between actions.

        Args:
            min_seconds: Minimum delay in seconds
            max_seconds: Maximum delay in seconds
        """
        import random
        delay = random.uniform(min_seconds, max_seconds)
        logger.debug(f"Human delay: {delay:.2f}s")
        time.sleep(delay)

    def stop(self) -> None:
        """Close browser and cleanup resources."""
        logger.info("Stopping browser...")

        if self.page:
            self.page.close()
            self.page = None

        if self.context:
            self.context.close()
            self.context = None

        if self.browser:
            self.browser.close()
            self.browser = None

        if self.playwright:
            self.playwright.stop()
            self.playwright = None

        logger.info("Browser stopped")

    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
        return False
