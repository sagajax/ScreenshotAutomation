"""
Basic functionality tests demonstrating screenshot automation framework.
These tests show how to capture screenshots for both passed and failed scenarios.
"""

import pytest
from playwright.sync_api import Page, expect
from utils import BaseTest, ScreenshotManager


class TestBasicFunctionality(BaseTest):
    """Test class demonstrating basic screenshot automation features."""
    
    def test_google_search_success(self, page: Page):
        """Test successful Google search with screenshot capture."""
        # Navigate to Google
        self.navigate_and_screenshot(page, "https://www.google.com", "google_homepage")
        
        # Verify Google logo is present
        self.assert_with_screenshot(
            page,
            page.locator('img[alt="Google"]').is_visible(),
            "Google logo should be visible",
            "google_logo_verification"
        )
        
        # Fill search field
        search_query = "Playwright automation"
        self.fill_form_field_with_screenshot(
            page, 
            'input[name="q"]', 
            search_query, 
            "search_field"
        )
        
        # Click search button or press Enter
        page.keyboard.press("Enter")
        page.wait_for_load_state('networkidle')
        
        # Capture search results
        self.capture_screenshot(page, "search_results", "progress")
        
        # Verify search results contain our query
        self.assert_with_screenshot(
            page,
            search_query.lower() in page.content().lower(),
            f"Search results should contain '{search_query}'",
            "search_results_verification"
        )
        
        # Mark test as passed
        self.capture_test_completion_screenshot(page, True)
        
    def test_navigation_failure_scenario(self, page: Page):
        """Test navigation to invalid URL to demonstrate failure screenshots."""
        try:
            # Try to navigate to an invalid URL
            invalid_url = "https://this-is-definitely-not-a-real-website-12345.com"
            
            # This should fail and capture failure screenshot
            page.goto(invalid_url, timeout=5000)
            self.capture_screenshot(page, "invalid_url_loaded", "failed")
            
            # This assertion will fail
            self.assert_with_screenshot(
                page,
                False,  # This will always fail
                "This test is designed to fail for demonstration",
                "intentional_failure"
            )
            
        except Exception as e:
            # Capture failure state
            self.capture_screenshot(page, "navigation_error", "failed")
            self.capture_test_completion_screenshot(page, False)
            # Re-raise to maintain test failure
            raise e
    
    def test_element_interaction_with_screenshots(self, page: Page):
        """Test element interactions with detailed screenshot capture."""
        # Navigate to example.com
        self.navigate_and_screenshot(page, "https://example.com", "example_homepage")
        
        # Verify page title
        expected_title = "Example Domain"
        actual_title = page.title()
        
        self.assert_with_screenshot(
            page,
            expected_title in actual_title,
            f"Title should contain '{expected_title}'",
            "title_verification"
        )
        
        # Check for specific elements and capture screenshots
        elements_to_check = [
            ("h1", "main_heading"),
            ("p", "paragraph_text"),
            ("a", "more_info_link")
        ]
        
        for selector, element_name in elements_to_check:
            if self.verify_element_exists(page, selector, step_name=element_name):
                self.capture_element_screenshot(
                    page, selector, f"{element_name}_found", "progress"
                )
            else:
                self.capture_screenshot(
                    page, f"{element_name}_missing", "failed"
                )
        
        # Test click interaction on the "More information" link
        more_info_link = page.locator('a[href*="iana.org"]')
        if more_info_link.count() > 0:
            self.click_and_screenshot(
                page, 
                'a[href*="iana.org"]', 
                "more_info_link",
                wait_for_navigation=True
            )
            
            # Verify we navigated to IANA website
            self.assert_with_screenshot(
                page,
                "iana.org" in page.url,
                "Should navigate to IANA website",
                "iana_navigation"
            )
        
        self.capture_test_completion_screenshot(page, True)


class TestFormInteractions(BaseTest):
    """Test class for form interaction scenarios with screenshots."""
    
    def test_search_form_interaction(self, page: Page):
        """Test search form interactions with before/after screenshots."""
        # Navigate to DuckDuckGo (alternative to Google for testing)
        self.navigate_and_screenshot(page, "https://duckduckgo.com", "duckduckgo_homepage")
        
        # Capture initial state
        search_selector = 'input[name="q"]'
        self.capture_element_screenshot(page, search_selector, "search_field_initial", "progress")
        
        # Fill search field with multiple steps
        search_steps = [
            ("Python", "python_search"),
            (" automation", "automation_added"),
            (" testing", "testing_added")
        ]
        
        current_text = ""
        for text_to_add, step_name in search_steps:
            current_text += text_to_add
            page.fill(search_selector, current_text)
            self.capture_element_screenshot(page, search_selector, step_name, "progress")
        
        # Submit search
        page.keyboard.press("Enter")
        page.wait_for_load_state('networkidle')
        
        # Capture search results
        self.capture_screenshot(page, "search_results_loaded", "progress")
        
        # Verify results contain expected content
        page_content = page.content().lower()
        expected_keywords = ["python", "automation", "testing"]
        
        for keyword in expected_keywords:
            self.assert_with_screenshot(
                page,
                keyword in page_content,
                f"Results should contain '{keyword}'",
                f"verify_{keyword}"
            )
        
        self.capture_test_completion_screenshot(page, True)
    
    @pytest.mark.slow
    def test_multi_step_workflow_with_comparison(self, page: Page):
        """Test multi-step workflow with comparison screenshots."""
        # Navigate to GitHub
        self.navigate_and_screenshot(page, "https://github.com", "github_homepage")
        
        # Capture comparison screenshots for homepage
        comparison_screenshots = self.screenshot_manager.capture_comparison_screenshots(
            page, "github_homepage_comparison"
        )
        
        # Look for sign in link
        signin_selectors = [
            'a[href="/login"]',
            '[data-ga-click*="Sign in"]',
            'text="Sign in"'
        ]
        
        signin_found = False
        for selector in signin_selectors:
            try:
                if page.locator(selector).count() > 0:
                    self.capture_element_screenshot(page, selector, "signin_button_found", "progress")
                    signin_found = True
                    break
            except:
                continue
        
        if not signin_found:
            self.capture_screenshot(page, "signin_button_not_found", "progress")
        
        # Finalize comparison
        final_screenshots = self.screenshot_manager.finalize_comparison(
            page, comparison_screenshots, "github_homepage_comparison"
        )
        
        # Verify GitHub branding elements
        github_elements = [
            ('[aria-label="Homepage"]', "github_logo"),
            ('text="GitHub"', "github_text"),
            ('[placeholder*="Search"]', "search_field")
        ]
        
        for selector, element_name in github_elements:
            try:
                if page.locator(selector).count() > 0:
                    self.capture_element_screenshot(page, selector, f"{element_name}_found", "progress")
                else:
                    self.capture_screenshot(page, f"{element_name}_missing", "progress")
            except:
                self.capture_screenshot(page, f"{element_name}_error", "failed")
        
        self.capture_test_completion_screenshot(page, True)


class TestErrorScenarios(BaseTest):
    """Test class specifically for error scenarios and failure screenshots."""
    
    def test_element_not_found_scenario(self, page: Page):
        """Test scenario where expected elements are not found."""
        # Navigate to a simple page
        self.navigate_and_screenshot(page, "https://example.com", "simple_page")
        
        # Try to find elements that don't exist
        non_existent_elements = [
            ("button#submit", "submit_button"),
            ("form#login", "login_form"),
            (".navigation-menu", "nav_menu")
        ]
        
        for selector, element_name in non_existent_elements:
            exists = self.verify_element_exists(page, selector, step_name=element_name)
            
            # This will create failure screenshots for elements that don't exist
            self.assert_with_screenshot(
                page,
                not exists,  # We expect these NOT to exist
                f"Element {selector} should not exist on example.com",
                f"verify_{element_name}_absent"
            )
        
        self.capture_test_completion_screenshot(page, True)
    
    def test_timeout_scenario(self, page: Page):
        """Test timeout scenarios with failure capture."""
        # Navigate to example.com
        self.navigate_and_screenshot(page, "https://example.com", "timeout_test_start")
        
        try:
            # Try to wait for an element that will never appear
            page.wait_for_selector('button#never-exists', timeout=2000)
            
            # This should not be reached
            self.capture_screenshot(page, "unexpected_success", "failed")
            assert False, "Should not reach this point"
            
        except Exception as e:
            # Capture the timeout failure
            self.capture_screenshot(page, "expected_timeout", "progress")
            
            # Verify the error is a timeout
            self.assert_with_screenshot(
                page,
                "timeout" in str(e).lower() or "waiting" in str(e).lower(),
                "Should get a timeout error",
                "timeout_error_verification"
            )
        
        self.capture_test_completion_screenshot(page, True)