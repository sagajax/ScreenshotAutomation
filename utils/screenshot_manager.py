"""
Screenshot Manager for test automation
Provides organized screenshot capture with folder management
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Union
from playwright.sync_api import Page, BrowserContext


class ScreenshotManager:
    """Manages screenshot capture and organization for test automation."""
    
    def __init__(self, base_path: str = "screenshots"):
        """
        Initialize Screenshot Manager.
        
        Args:
            base_path: Base directory for storing screenshots
        """
        self.base_path = Path(base_path)
        self.current_test_name = None
        self.test_start_time = None
        
    def set_current_test(self, test_name: str) -> None:
        """
        Set the current test context for screenshot organization.
        
        Args:
            test_name: Name of the current test
        """
        self.current_test_name = test_name
        self.test_start_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        
    def _create_screenshot_directory(self, test_result: str) -> Path:
        """
        Create directory structure for screenshots.
        
        Args:
            test_result: 'passed' or 'failed'
            
        Returns:
            Path to the screenshot directory
        """
        if not self.current_test_name:
            raise ValueError("Test name not set. Call set_current_test() first.")
            
        # Create directory structure: screenshots/YYYYMMDD/test_name/passed_or_failed/
        date_dir = datetime.now().strftime("%Y%m%d")
        screenshot_dir = (
            self.base_path / 
            date_dir / 
            self.current_test_name / 
            test_result
        )
        
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        return screenshot_dir
        
    def capture_screenshot(
        self, 
        page: Page, 
        step_name: str, 
        test_result: str = "progress",
        full_page: bool = True
    ) -> str:
        """
        Capture screenshot with organized naming and storage.
        
        Args:
            page: Playwright page object
            step_name: Descriptive name for the screenshot step
            test_result: 'passed', 'failed', or 'progress'
            full_page: Whether to capture full page or viewport only
            
        Returns:
            Path to the saved screenshot
        """
        screenshot_dir = self._create_screenshot_directory(test_result)
        
        # Create filename with timestamp and step name
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"{timestamp}_{step_name.replace(' ', '_')}.png"
        screenshot_path = screenshot_dir / filename
        
        # Capture screenshot
        page.screenshot(
            path=str(screenshot_path),
            full_page=full_page
        )
        
        return str(screenshot_path)
        
    def capture_element_screenshot(
        self, 
        page: Page, 
        selector: str, 
        step_name: str, 
        test_result: str = "progress"
    ) -> str:
        """
        Capture screenshot of a specific element.
        
        Args:
            page: Playwright page object
            selector: CSS selector for the element
            step_name: Descriptive name for the screenshot step
            test_result: 'passed', 'failed', or 'progress'
            
        Returns:
            Path to the saved screenshot
        """
        screenshot_dir = self._create_screenshot_directory(test_result)
        
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"{timestamp}_{step_name.replace(' ', '_')}_element.png"
        screenshot_path = screenshot_dir / filename
        
        # Capture element screenshot
        element = page.locator(selector)
        element.screenshot(path=str(screenshot_path))
        
        return str(screenshot_path)
        
    def capture_comparison_screenshots(
        self, 
        page: Page, 
        step_name: str, 
        expected_selector: str = None,
        test_result: str = "progress"
    ) -> dict:
        """
        Capture before/after comparison screenshots.
        
        Args:
            page: Playwright page object
            step_name: Descriptive name for the screenshot step
            expected_selector: Optional selector for specific element comparison
            test_result: 'passed', 'failed', or 'progress'
            
        Returns:
            Dictionary with paths to before and after screenshots
        """
        screenshot_dir = self._create_screenshot_directory(test_result)
        timestamp = datetime.now().strftime("%H%M%S")
        
        # Capture full page screenshot
        before_path = screenshot_dir / f"{timestamp}_{step_name}_before.png"
        page.screenshot(path=str(before_path), full_page=True)
        
        screenshots = {
            'before': str(before_path),
            'after': None,
            'element': None
        }
        
        # If specific element selector provided, capture element screenshot too
        if expected_selector:
            element_path = screenshot_dir / f"{timestamp}_{step_name}_element.png"
            try:
                element = page.locator(expected_selector)
                element.screenshot(path=str(element_path))
                screenshots['element'] = str(element_path)
            except Exception as e:
                print(f"Could not capture element screenshot: {e}")
        
        return screenshots
        
    def finalize_comparison(
        self, 
        page: Page, 
        screenshots: dict, 
        step_name: str,
        test_result: str = "progress"
    ) -> dict:
        """
        Finalize comparison by capturing 'after' screenshot.
        
        Args:
            page: Playwright page object
            screenshots: Dictionary from capture_comparison_screenshots
            step_name: Descriptive name for the screenshot step
            test_result: 'passed', 'failed', or 'progress'
            
        Returns:
            Updated screenshots dictionary
        """
        screenshot_dir = self._create_screenshot_directory(test_result)
        timestamp = datetime.now().strftime("%H%M%S")
        
        after_path = screenshot_dir / f"{timestamp}_{step_name}_after.png"
        page.screenshot(path=str(after_path), full_page=True)
        
        screenshots['after'] = str(after_path)
        return screenshots
        
    def get_test_screenshots_summary(self) -> dict:
        """
        Get summary of screenshots captured for current test.
        
        Returns:
            Dictionary with screenshot paths organized by result type
        """
        if not self.current_test_name:
            return {}
            
        date_dir = datetime.now().strftime("%Y%m%d")
        test_dir = self.base_path / date_dir / self.current_test_name
        
        summary = {
            'passed': [],
            'failed': [],
            'progress': []
        }
        
        for result_type in ['passed', 'failed', 'progress']:
            result_dir = test_dir / result_type
            if result_dir.exists():
                summary[result_type] = [
                    str(f) for f in result_dir.glob("*.png")
                ]
        
        return summary
        
    def cleanup_old_screenshots(self, days_to_keep: int = 7) -> None:
        """
        Clean up screenshots older than specified days.
        
        Args:
            days_to_keep: Number of days to keep screenshots
        """
        if not self.base_path.exists():
            return
            
        cutoff_date = datetime.now().timestamp() - (days_to_keep * 24 * 60 * 60)
        
        for date_dir in self.base_path.iterdir():
            if date_dir.is_dir():
                try:
                    # Parse date from directory name (YYYYMMDD format)
                    dir_date = datetime.strptime(date_dir.name, "%Y%m%d").timestamp()
                    if dir_date < cutoff_date:
                        import shutil
                        shutil.rmtree(date_dir)
                        print(f"Cleaned up old screenshots: {date_dir}")
                except ValueError:
                    # Skip directories that don't match date format
                    continue