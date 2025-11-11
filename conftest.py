"""
Pytest configuration and fixtures for screenshot automation framework
"""

import pytest
import os
from pathlib import Path
from playwright.sync_api import Playwright, Browser, BrowserContext, Page
from utils.screenshot_manager import ScreenshotManager
from datetime import datetime


# Browser fixtures
@pytest.fixture(scope="session")
def playwright():
    """Session-scoped Playwright fixture."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser_type(playwright):
    """Session-scoped browser type fixture."""
    return playwright.chromium


@pytest.fixture(scope="session") 
def browser(browser_type):
    """Session-scoped browser fixture."""
    browser = browser_type.launch(
        headless=False,  # Set to True for headless mode
        slow_mo=100,     # Slow down operations for better visibility
        args=['--start-maximized']  # Start browser maximized
    )
    yield browser
    browser.close()


@pytest.fixture(scope="function")
def context(browser):
    """Function-scoped browser context fixture."""
    context = browser.new_context(
        viewport={'width': 1920, 'height': 1080},
        record_video_dir="reports/videos/",
        record_video_size={'width': 1920, 'height': 1080}
    )
    yield context
    context.close()


@pytest.fixture(scope="function")
def page(context):
    """Function-scoped page fixture."""
    page = context.new_page()
    yield page
    page.close()


# Screenshot fixtures
@pytest.fixture(scope="function")
def screenshot_manager(request):
    """Function-scoped screenshot manager fixture."""
    test_name = request.node.name
    manager = ScreenshotManager()
    manager.set_current_test(test_name)
    
    yield manager
    
    # Cleanup after test if needed
    # manager.cleanup_old_screenshots(days_to_keep=7)


@pytest.fixture(autouse=True)
def setup_test_environment(request):
    """Auto-use fixture to setup test environment."""
    # Create necessary directories
    Path("screenshots").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)
    Path("reports/videos").mkdir(exist_ok=True)
    
    yield
    
    # Cleanup or post-test operations can go here


# Pytest hooks for screenshot automation
def pytest_runtest_makereport(item, call):
    """
    Pytest hook to capture screenshots on test failure.
    """
    if call.when == "call":
        # Get the test result
        test_passed = call.excinfo is None
        
        # Try to get page fixture from test
        if hasattr(item, 'funcargs') and 'page' in item.funcargs:
            page = item.funcargs['page']
            screenshot_manager = item.funcargs.get('screenshot_manager')
            
            if screenshot_manager and page:
                try:
                    result_type = "passed" if test_passed else "failed"
                    screenshot_manager.capture_screenshot(
                        page, 
                        "test_result", 
                        result_type
                    )
                except Exception as e:
                    print(f"Failed to capture test result screenshot: {e}")


def pytest_configure(config):
    """
    Pytest configuration hook.
    """
    # Add custom markers
    config.addinivalue_line(
        "markers", "screenshot: mark test to capture screenshots"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


def pytest_collection_modifyitems(config, items):
    """
    Modify test collection to add markers based on test names.
    """
    for item in items:
        # Auto-mark screenshot tests
        if "screenshot" in item.name.lower():
            item.add_marker(pytest.mark.screenshot)
        
        # Auto-mark slow tests
        if "slow" in item.name.lower() or "load" in item.name.lower():
            item.add_marker(pytest.mark.slow)


# Utility fixtures
@pytest.fixture
def test_data():
    """Fixture providing test data."""
    return {
        'test_urls': {
            'google': 'https://www.google.com',
            'github': 'https://github.com',
            'example': 'https://example.com'
        },
        'test_credentials': {
            'username': 'testuser@example.com',
            'password': 'TestPassword123!'
        },
        'selectors': {
            'google_search': 'input[name="q"]',
            'google_search_btn': 'input[value="Google Search"]',
            'github_signin': '[href="/login"]'
        }
    }


@pytest.fixture
def wait_for_element():
    """Fixture providing element wait utility."""
    def _wait_for_element(page, selector, timeout=10000, visible=True):
        """
        Wait for element to be available.
        
        Args:
            page: Playwright page object
            selector: CSS selector
            timeout: Timeout in milliseconds
            visible: Whether element should be visible
            
        Returns:
            Element locator
        """
        state = "visible" if visible else "attached"
        return page.wait_for_selector(selector, timeout=timeout, state=state)
    
    return _wait_for_element


@pytest.fixture
def custom_assertions():
    """Fixture providing custom assertion utilities."""
    class CustomAssertions:
        @staticmethod
        def assert_text_contains(page, selector, expected_text, screenshot_manager=None):
            """Assert element contains expected text with screenshot."""
            element = page.locator(selector)
            actual_text = element.text_content()
            
            if screenshot_manager:
                step_name = f"assert_text_{expected_text[:20]}"
                if expected_text.lower() in actual_text.lower():
                    screenshot_manager.capture_element_screenshot(
                        page, selector, f"{step_name}_passed", "progress"
                    )
                else:
                    screenshot_manager.capture_element_screenshot(
                        page, selector, f"{step_name}_failed", "failed"
                    )
            
            assert expected_text.lower() in actual_text.lower(), \
                f"Expected text '{expected_text}' not found in '{actual_text}'"
        
        @staticmethod
        def assert_url_contains(page, expected_url_part, screenshot_manager=None):
            """Assert URL contains expected part with screenshot."""
            current_url = page.url
            
            if screenshot_manager:
                step_name = f"assert_url_{expected_url_part[:20]}"
                if expected_url_part in current_url:
                    screenshot_manager.capture_screenshot(
                        page, f"{step_name}_passed", "progress"
                    )
                else:
                    screenshot_manager.capture_screenshot(
                        page, f"{step_name}_failed", "failed"
                    )
            
            assert expected_url_part in current_url, \
                f"Expected URL part '{expected_url_part}' not found in '{current_url}'"
    
    return CustomAssertions()