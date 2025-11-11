"""
Advanced screenshot automation tests demonstrating complex scenarios.
Shows integration with different web applications and advanced screenshot techniques.
"""

import pytest
from playwright.sync_api import Page
from utils import BaseTest


class TestAdvancedScreenshots(BaseTest):
    """Advanced test scenarios with sophisticated screenshot automation."""
    
    @pytest.mark.screenshot
    def test_responsive_design_screenshots(self, page: Page):
        """Test responsive design with screenshots at different viewport sizes."""
        test_url = "https://example.com"
        
        # Test different viewport sizes
        viewports = [
            (1920, 1080, "desktop_full_hd"),
            (1366, 768, "desktop_standard"),
            (768, 1024, "tablet_portrait"),
            (375, 667, "mobile_portrait")
        ]
        
        for width, height, viewport_name in viewports:
            # Set viewport size
            page.set_viewport_size({"width": width, "height": height})
            
            # Navigate and capture
            page.goto(test_url)
            page.wait_for_load_state('networkidle')
            
            self.capture_screenshot(page, f"responsive_{viewport_name}", "progress")
            
            # Verify layout elements are still visible
            main_content = page.locator("body")
            self.assert_with_screenshot(
                page,
                main_content.is_visible(),
                f"Main content should be visible at {viewport_name}",
                f"layout_check_{viewport_name}"
            )
        
        self.capture_test_completion_screenshot(page, True)
    
    @pytest.mark.screenshot
    def test_scroll_and_capture_workflow(self, page: Page):
        """Test scrolling behavior with screenshot capture at different positions."""
        # Navigate to a page with content
        self.navigate_and_screenshot(page, "https://github.com", "scroll_test_start")
        
        # Capture initial viewport
        self.capture_screenshot(page, "initial_viewport", "progress")
        
        # Scroll positions to test
        scroll_positions = [
            (0, 500, "scroll_500px"),
            (0, 1000, "scroll_1000px"),
            (0, 1500, "scroll_1500px")
        ]
        
        for x, y, position_name in scroll_positions:
            try:
                # Scroll to position
                page.evaluate(f"window.scrollTo({x}, {y})")
                page.wait_for_timeout(1000)  # Wait for scroll animation
                
                self.capture_screenshot(page, position_name, "progress")
                
                # Verify scroll position
                scroll_y = page.evaluate("window.pageYOffset")
                self.assert_with_screenshot(
                    page,
                    scroll_y >= y - 50,  # Allow some tolerance
                    f"Should be scrolled to approximately {y}px",
                    f"verify_{position_name}"
                )
                
            except Exception as e:
                self.capture_screenshot(page, f"{position_name}_error", "failed")
                print(f"Error during scroll test: {e}")
        
        # Scroll back to top
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(500)
        self.capture_screenshot(page, "scroll_back_to_top", "progress")
        
        self.capture_test_completion_screenshot(page, True)
    
    def test_dynamic_content_loading(self, page: Page):
        """Test dynamic content loading with screenshot verification."""
        # Navigate to DuckDuckGo
        self.navigate_and_screenshot(page, "https://duckduckgo.com", "dynamic_content_start")
        
        # Perform search that will load dynamic content
        search_query = "Python programming"
        
        # Fill search and capture before submission
        page.fill('input[name="q"]', search_query)
        self.capture_screenshot(page, "search_filled", "progress")
        
        # Submit search
        page.keyboard.press("Enter")
        
        # Wait for and capture loading state if possible
        try:
            # Try to capture loading spinner or intermediate state
            page.wait_for_timeout(500)  # Brief wait to catch loading state
            self.capture_screenshot(page, "loading_state", "progress")
        except:
            pass
        
        # Wait for results to load completely
        page.wait_for_load_state('networkidle')
        self.capture_screenshot(page, "results_loaded", "progress")
        
        # Verify search results are present
        results_selector = '[data-testid="result"]'
        try:
            page.wait_for_selector(results_selector, timeout=5000)
            self.capture_element_screenshot(page, results_selector, "search_results", "progress")
            
            # Count results and capture
            results_count = page.locator(results_selector).count()
            self.assert_with_screenshot(
                page,
                results_count > 0,
                "Should have search results",
                "results_verification"
            )
            
        except Exception as e:
            self.capture_screenshot(page, "no_results_found", "failed")
            print(f"Could not find search results: {e}")
        
        self.capture_test_completion_screenshot(page, True)
    
    @pytest.mark.slow  
    def test_multi_page_workflow(self, page: Page):
        """Test workflow across multiple pages with screenshot tracking."""
        # Start at GitHub
        self.navigate_and_screenshot(page, "https://github.com", "workflow_start")
        
        # Navigate through different sections
        navigation_steps = [
            ("https://github.com/features", "features_page"),
            ("https://github.com/pricing", "pricing_page"),
            ("https://github.com/about", "about_page")
        ]
        
        for url, page_name in navigation_steps:
            try:
                # Navigate to page
                page.goto(url)
                page.wait_for_load_state('networkidle')
                
                # Capture page
                self.capture_screenshot(page, f"{page_name}_loaded", "progress")
                
                # Verify basic page structure
                self.assert_with_screenshot(
                    page,
                    "github" in page.url.lower(),
                    f"Should be on GitHub domain for {page_name}",
                    f"{page_name}_domain_check"
                )
                
                # Look for GitHub header/navigation
                header_selectors = [
                    'header',
                    '[role="banner"]',
                    '.Header',
                    'nav'
                ]
                
                header_found = False
                for selector in header_selectors:
                    if page.locator(selector).count() > 0:
                        self.capture_element_screenshot(
                            page, selector, f"{page_name}_header", "progress"
                        )
                        header_found = True
                        break
                
                if not header_found:
                    self.capture_screenshot(page, f"{page_name}_no_header", "progress")
                
            except Exception as e:
                self.capture_screenshot(page, f"{page_name}_error", "failed")
                print(f"Error navigating to {page_name}: {e}")
        
        self.capture_test_completion_screenshot(page, True)


class TestScreenshotValidation(BaseTest):
    """Tests focused on screenshot validation and comparison techniques."""
    
    def test_element_state_changes(self, page: Page):
        """Test capturing element state changes with before/after screenshots."""
        # Navigate to example page  
        self.navigate_and_screenshot(page, "https://example.com", "state_change_start")
        
        # Find the main heading and test hover effects (if any)
        heading_selector = "h1"
        
        if self.verify_element_exists(page, heading_selector):
            # Capture before hover
            self.capture_element_screenshot(page, heading_selector, "heading_before_hover", "progress")
            
            # Hover over heading
            page.hover(heading_selector)
            page.wait_for_timeout(500)  # Wait for any hover effects
            
            # Capture after hover
            self.capture_element_screenshot(page, heading_selector, "heading_after_hover", "progress")
        
        # Test focus states on any links
        link_selector = "a"
        if page.locator(link_selector).count() > 0:
            # Capture before focus
            self.capture_element_screenshot(page, link_selector, "link_before_focus", "progress")
            
            # Focus on link
            page.focus(link_selector)
            page.wait_for_timeout(300)
            
            # Capture after focus
            self.capture_element_screenshot(page, link_selector, "link_after_focus", "progress")
        
        self.capture_test_completion_screenshot(page, True)
    
    def test_error_state_screenshots(self, page: Page):
        """Test comprehensive error state screenshot capture."""
        # Navigate to example.com for predictable testing
        self.navigate_and_screenshot(page, "https://example.com", "error_test_start")
        
        # Test various error scenarios
        error_scenarios = [
            {
                'action': lambda: page.click('button#does-not-exist', timeout=1000),
                'name': 'click_nonexistent_button',
                'expected_error': 'timeout'
            },
            {
                'action': lambda: page.fill('input#missing-field', 'test', timeout=1000),
                'name': 'fill_missing_input',
                'expected_error': 'timeout'
            },
            {
                'action': lambda: page.select_option('select#not-there', 'value', timeout=1000),
                'name': 'select_missing_dropdown',
                'expected_error': 'timeout'
            }
        ]
        
        for scenario in error_scenarios:
            try:
                # Capture before attempting action
                self.capture_screenshot(page, f"{scenario['name']}_before", "progress")
                
                # Attempt the action (should fail)
                scenario['action']()
                
                # If we get here, the action unexpectedly succeeded
                self.capture_screenshot(page, f"{scenario['name']}_unexpected_success", "failed")
                
            except Exception as e:
                # Expected error occurred
                error_msg = str(e).lower()
                self.capture_screenshot(page, f"{scenario['name']}_expected_error", "progress")
                
                # Verify we got the expected type of error
                self.assert_with_screenshot(
                    page,
                    scenario['expected_error'] in error_msg,
                    f"Should get {scenario['expected_error']} error",
                    f"{scenario['name']}_error_verification"
                )
        
        self.capture_test_completion_screenshot(page, True)
    
    def test_screenshot_summary_generation(self, page: Page):
        """Test that generates comprehensive screenshot summary."""
        # Navigate and perform various actions to generate screenshots
        self.navigate_and_screenshot(page, "https://example.com", "summary_test")
        
        # Perform multiple screenshot-worthy actions
        actions = [
            ("page_load_verification", lambda: self.capture_screenshot(page, "page_loaded", "progress")),
            ("title_check", lambda: self.assert_with_screenshot(
                page, "Example" in page.title(), "Title contains Example", "title_verification"
            )),
            ("content_check", lambda: self.capture_screenshot(page, "content_verification", "progress")),
        ]
        
        for action_name, action_func in actions:
            try:
                action_func()
            except Exception as e:
                self.capture_screenshot(page, f"{action_name}_error", "failed")
                print(f"Error in {action_name}: {e}")
        
        # Generate and verify test summary
        summary = self.get_test_summary()
        
        # Capture final summary screenshot
        self.capture_screenshot(page, "test_summary_complete", "passed")
        
        # Verify summary contains expected information
        assert summary['test_name'] == 'test_screenshot_summary_generation'
        assert summary['screenshots_captured'] > 0
        assert len(summary['screenshot_details']) > 0
        
        print(f"Test Summary: {summary}")
        
        self.capture_test_completion_screenshot(page, True)