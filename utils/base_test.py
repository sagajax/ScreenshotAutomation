"""
Base Test class for screenshot automation framework
Provides common test setup and screenshot integration
"""

import pytest
from playwright.sync_api import Page, BrowserContext, Browser
from utils.screenshot_manager import ScreenshotManager
from typing import Optional
import traceback


class BaseTest:
    """Base test class with screenshot automation capabilities."""
    
    def setup_method(self, method):
        """Setup method called before each test method."""
        self.test_name = method.__name__
        self.screenshot_manager = ScreenshotManager()
        self.screenshot_manager.set_current_test(self.test_name)
        self.screenshots_captured = []
        
    def teardown_method(self, method):
        """Teardown method called after each test method."""
        # Clean up any test-specific resources if needed
        pass
        
    def capture_screenshot(
        self, 
        page: Page, 
        step_name: str, 
        test_result: str = "progress"
    ) -> str:
        """
        Capture screenshot and track it.
        
        Args:
            page: Playwright page object
            step_name: Descriptive name for the screenshot
            test_result: 'passed', 'failed', or 'progress'
            
        Returns:
            Path to captured screenshot
        """
        screenshot_path = self.screenshot_manager.capture_screenshot(
            page, step_name, test_result
        )
        self.screenshots_captured.append({
            'path': screenshot_path,
            'step': step_name,
            'result': test_result
        })
        return screenshot_path
        
    def capture_element_screenshot(
        self, 
        page: Page, 
        selector: str, 
        step_name: str, 
        test_result: str = "progress"
    ) -> str:
        """
        Capture element screenshot and track it.
        
        Args:
            page: Playwright page object
            selector: CSS selector for element
            step_name: Descriptive name for the screenshot
            test_result: 'passed', 'failed', or 'progress'
            
        Returns:
            Path to captured screenshot
        """
        screenshot_path = self.screenshot_manager.capture_element_screenshot(
            page, selector, step_name, test_result
        )
        self.screenshots_captured.append({
            'path': screenshot_path,
            'step': step_name,
            'result': test_result,
            'type': 'element'
        })
        return screenshot_path
        
    def assert_with_screenshot(
        self, 
        page: Page, 
        condition: bool, 
        message: str, 
        step_name: str = None
    ):
        """
        Assert with automatic screenshot capture on failure.
        
        Args:
            page: Playwright page object
            condition: Condition to assert
            message: Assertion message
            step_name: Optional step name for screenshot
        """
        if step_name is None:
            step_name = f"assertion_{message.replace(' ', '_')[:30]}"
            
        if condition:
            self.capture_screenshot(page, f"{step_name}_passed", "progress")
        else:
            # Capture failure screenshot before assertion fails
            self.capture_screenshot(page, f"{step_name}_failed", "failed")
            
        assert condition, message
        
    def verify_element_exists(
        self, 
        page: Page, 
        selector: str, 
        timeout: int = 5000,
        step_name: str = None
    ) -> bool:
        """
        Verify element exists with screenshot capture.
        
        Args:
            page: Playwright page object
            selector: CSS selector for element
            timeout: Timeout in milliseconds
            step_name: Optional step name for screenshot
            
        Returns:
            True if element exists, False otherwise
        """
        if step_name is None:
            step_name = f"verify_element_{selector.replace(' ', '_')[:30]}"
            
        try:
            page.wait_for_selector(selector, timeout=timeout)
            self.capture_element_screenshot(page, selector, f"{step_name}_found", "progress")
            return True
        except Exception:
            self.capture_screenshot(page, f"{step_name}_not_found", "failed")
            return False
            
    def navigate_and_screenshot(
        self, 
        page: Page, 
        url: str, 
        step_name: str = "navigation"
    ):
        """
        Navigate to URL and capture screenshot.
        
        Args:
            page: Playwright page object
            url: URL to navigate to
            step_name: Step name for screenshot
        """
        try:
            page.goto(url)
            page.wait_for_load_state('networkidle')
            self.capture_screenshot(page, f"{step_name}_loaded", "progress")
        except Exception as e:
            self.capture_screenshot(page, f"{step_name}_failed", "failed")
            raise e
            
    def fill_form_field_with_screenshot(
        self, 
        page: Page, 
        selector: str, 
        value: str, 
        field_name: str = None
    ):
        """
        Fill form field and capture before/after screenshots.
        
        Args:
            page: Playwright page object
            selector: CSS selector for form field
            value: Value to fill
            field_name: Optional field name for screenshot
        """
        if field_name is None:
            field_name = selector.replace('#', '').replace('.', '').replace(' ', '_')[:20]
            
        # Screenshot before filling
        self.capture_element_screenshot(
            page, selector, f"{field_name}_before_fill", "progress"
        )
        
        # Fill the field
        page.fill(selector, value)
        
        # Screenshot after filling
        self.capture_element_screenshot(
            page, selector, f"{field_name}_after_fill", "progress"
        )
        
    def click_and_screenshot(
        self, 
        page: Page, 
        selector: str, 
        element_name: str = None,
        wait_for_navigation: bool = False
    ):
        """
        Click element and capture before/after screenshots.
        
        Args:
            page: Playwright page object
            selector: CSS selector for element to click
            element_name: Optional element name for screenshot
            wait_for_navigation: Whether to wait for navigation after click
        """
        if element_name is None:
            element_name = selector.replace('#', '').replace('.', '').replace(' ', '_')[:20]
            
        # Screenshot before click
        self.capture_element_screenshot(
            page, selector, f"{element_name}_before_click", "progress"
        )
        
        # Click the element
        page.click(selector)
        
        if wait_for_navigation:
            page.wait_for_load_state('networkidle')
            
        # Screenshot after click
        self.capture_screenshot(page, f"{element_name}_after_click", "progress")
        
    def capture_test_completion_screenshot(
        self, 
        page: Page, 
        test_passed: bool
    ):
        """
        Capture final screenshot indicating test completion status.
        
        Args:
            page: Playwright page object
            test_passed: Whether the test passed or failed
        """
        result = "passed" if test_passed else "failed"
        self.capture_screenshot(page, "test_completion", result)
        
    def run_test_scenario(self, page: Page, scenario_function, scenario_name: str):
        """
        Run a test scenario with automatic screenshot handling.
        
        Args:
            page: Playwright page object
            scenario_function: Function containing test scenario logic
            scenario_name: Name of the scenario for screenshots
        """
        try:
            # Capture initial state
            self.capture_screenshot(page, f"{scenario_name}_start", "progress")
            
            # Run the scenario
            scenario_function(page)
            
            # Capture success state
            self.capture_screenshot(page, f"{scenario_name}_success", "passed")
            
        except Exception as e:
            # Capture failure state
            self.capture_screenshot(page, f"{scenario_name}_failure", "failed")
            
            # Re-raise the exception to maintain test failure
            raise e
            
    def get_test_summary(self) -> dict:
        """
        Get summary of current test execution.
        
        Returns:
            Dictionary with test execution summary
        """
        return {
            'test_name': self.test_name,
            'screenshots_captured': len(self.screenshots_captured),
            'screenshot_details': self.screenshots_captured,
            'screenshot_summary': self.screenshot_manager.get_test_screenshots_summary()
        }