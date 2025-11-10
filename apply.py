#!/usr/bin/env python3
"""
Job Application Automation Tool
Main entry point for automating job applications on Workday.
"""

import sys
import click
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.logger import setup_logging
from src.config_manager import ConfigManager
from src.browser_controller import BrowserController
from src.application_controller import ApplicationController
import logging

logger = logging.getLogger(__name__)


@click.command()
@click.option(
    '--url',
    '-u',
    required=True,
    help='URL of the job posting to apply to'
)
@click.option(
    '--config',
    '-c',
    default='config/user_profile.json',
    help='Path to user profile configuration file'
)
@click.option(
    '--headless',
    is_flag=True,
    default=False,
    help='Run browser in headless mode (not recommended for MVP)'
)
@click.option(
    '--log-level',
    '-l',
    default='INFO',
    type=click.Choice(['DEBUG', 'INFO', 'WARNING', 'ERROR'], case_sensitive=False),
    help='Logging level'
)
@click.option(
    '--browser',
    '-b',
    default='chromium',
    type=click.Choice(['chromium', 'firefox', 'webkit'], case_sensitive=False),
    help='Browser to use'
)
def main(url: str, config: str, headless: bool, log_level: str, browser: str):
    """
    Job Application Automation Tool

    Automates job applications on Workday systems.

    Example:
        python apply.py --url https://company.wd5.myworkdayjobs.com/en-US/Career/job/123456
    """
    # Setup logging
    setup_logging(log_level=log_level)

    logger.info("=" * 70)
    logger.info("Job Application Automation Tool")
    logger.info("=" * 70)
    logger.info(f"Job URL: {url}")
    logger.info(f"Config: {config}")
    logger.info(f"Browser: {browser}")
    logger.info(f"Headless: {headless}")
    logger.info("=" * 70)

    try:
        # Load and validate configuration
        logger.info("Loading configuration...")
        config_manager = ConfigManager(config)
        config_manager.load()

        is_valid, errors = config_manager.validate()
        if not is_valid:
            logger.error("Configuration validation failed:")
            for error in errors:
                logger.error(f"  - {error}")
            sys.exit(1)

        logger.info("Configuration loaded and validated successfully")

        # Initialize browser controller
        browser_controller = BrowserController(
            headless=headless,
            browser_type=browser
        )

        # Initialize application controller
        app_controller = ApplicationController(
            config_manager=config_manager,
            browser_controller=browser_controller
        )

        # Run application automation
        logger.info("Starting application automation...")
        success = app_controller.run(url)

        if success:
            logger.info("Application automation completed successfully!")
            logger.info("Please review the application in the browser before submitting.")
        else:
            logger.error("Application automation failed. Please check the logs.")
            sys.exit(1)

    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        logger.info("\nTo get started:")
        logger.info("1. Copy config/user_profile.template.json to config/user_profile.json")
        logger.info("2. Fill in your information in config/user_profile.json")
        logger.info("3. Run this command again")
        sys.exit(1)

    except KeyboardInterrupt:
        logger.info("\nApplication cancelled by user")
        sys.exit(0)

    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        sys.exit(1)

    finally:
        # Cleanup
        try:
            if 'app_controller' in locals():
                app_controller.stop()
        except Exception as e:
            logger.debug(f"Error during cleanup: {e}")


@click.command()
def validate_config():
    """Validate user profile configuration without running automation."""
    setup_logging(log_level='INFO')

    logger.info("Validating configuration...")

    try:
        config_manager = ConfigManager()
        config_manager.load()

        is_valid, errors = config_manager.validate()

        if is_valid:
            logger.info("✓ Configuration is valid!")

            # Print summary
            personal = config_manager.get_personal_info()
            education = config_manager.get_education()

            logger.info(f"\nProfile Summary:")
            logger.info(f"  Name: {personal.get('first_name')} {personal.get('last_name')}")
            logger.info(f"  Email: {personal.get('email')}")
            logger.info(f"  Education entries: {len(education)}")
            logger.info(f"  Resume: {config_manager.get_resume_path()}")

        else:
            logger.error("✗ Configuration validation failed:")
            for error in errors:
                logger.error(f"  - {error}")
            sys.exit(1)

    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
