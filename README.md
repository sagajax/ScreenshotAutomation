# Screenshot Capture Automation Framework

A comprehensive web testing framework that automates screenshot capture for both passed and failed test scenarios using Python, Playwright, and pytest.

## 🚀 Features

- **Automated Screenshot Capture**: Automatically captures screenshots at key test points
- **Organized Storage**: Screenshots are stored in organized folders by date, test name, and result status
- **Multiple Screenshot Types**: Full page, element-specific, and comparison screenshots
- **HTML Reports**: Beautiful HTML reports with embedded screenshots
- **Failure Detection**: Automatic screenshot capture on test failures
- **Responsive Testing**: Support for different viewport sizes and responsive design testing
- **Easy Integration**: Simple base class for quick test development

## 📁 Project Structure

```
ScreenshotAutomation/
├── tests/                          # Test files
│   ├── __init__.py
│   ├── test_basic_functionality.py # Basic test examples
│   └── test_advanced_scenarios.py  # Advanced test scenarios
├── utils/                          # Utility classes
│   ├── __init__.py
│   ├── screenshot_manager.py       # Screenshot management
│   └── base_test.py               # Base test class
├── config/                         # Configuration files
│   └── html_report.py             # HTML report customization
├── screenshots/                    # Auto-generated screenshots
│   └── YYYYMMDD/                  # Organized by date
│       └── test_name/
│           ├── passed/
│           ├── failed/
│           └── progress/
├── reports/                        # Test reports
│   ├── report.html               # Main HTML report
│   └── videos/                   # Recorded videos
├── requirements.txt               # Python dependencies
├── pytest.ini                   # Pytest configuration
└── conftest.py                  # Pytest fixtures
```

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.8 or higher
- Node.js (for Playwright browser installation)

### Step 1: Install Dependencies

```bash
# Install Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install
```

### Step 2: Verify Installation

```bash
# Check if Playwright is installed correctly
playwright --version

# Run a quick test to verify setup
pytest --version
```

## 🏃‍♂️ Quick Start

### Running Tests

```bash
# Run all tests
pytest

# Run tests with live browser (non-headless)
pytest --headed

# Run specific test file
pytest tests/test_basic_functionality.py

# Run tests with custom markers
pytest -m screenshot
pytest -m "not slow"

# Run with verbose output
pytest -v

# Generate HTML report
pytest --html=reports/report.html --self-contained-html
```

### Basic Test Example

```python
from utils import BaseTest

class TestExample(BaseTest):
    def test_google_search(self, page):
        # Navigate and capture screenshot
        self.navigate_and_screenshot(page, "https://google.com", "homepage")

        # Fill form with screenshots
        self.fill_form_field_with_screenshot(
            page, 'input[name="q"]', "Playwright testing", "search_field"
        )

        # Assert with automatic screenshot on pass/fail
        self.assert_with_screenshot(
            page,
            "Google" in page.title(),
            "Should be on Google",
            "title_verification"
        )
```

## 📊 Screenshot Organization

Screenshots are automatically organized in the following structure:

```
screenshots/
├── 20251111/                    # Date (YYYYMMDD)
│   ├── test_google_search/      # Test name
│   │   ├── passed/              # Successful assertions
│   │   │   ├── 143022_homepage_loaded.png
│   │   │   └── 143025_title_verification_passed.png
│   │   ├── failed/              # Failed assertions
│   │   │   └── 143030_search_failed.png
│   │   └── progress/            # Test progress steps
│   │       ├── 143020_search_field_filled.png
│   │       └── 143024_results_loaded.png
```

## 🎯 Available Test Methods

### Navigation & Screenshots

```python
# Navigate with screenshot
self.navigate_and_screenshot(page, url, step_name)

# Basic screenshot capture
self.capture_screenshot(page, step_name, result_type)

# Element-specific screenshot
self.capture_element_screenshot(page, selector, step_name)
```

### Form Interactions

```python
# Fill field with before/after screenshots
self.fill_form_field_with_screenshot(page, selector, value, field_name)

# Click with before/after screenshots
self.click_and_screenshot(page, selector, element_name)
```

### Assertions & Verifications

```python
# Assert with automatic failure screenshots
self.assert_with_screenshot(page, condition, message, step_name)

# Verify element exists with screenshots
self.verify_element_exists(page, selector, timeout, step_name)
```

### Advanced Screenshots

```python
# Comparison screenshots (before/after)
screenshots = self.screenshot_manager.capture_comparison_screenshots(page, step_name)
# ... perform actions ...
final_screenshots = self.screenshot_manager.finalize_comparison(page, screenshots, step_name)

# Test completion screenshot
self.capture_test_completion_screenshot(page, test_passed)
```

## ⚙️ Configuration Options

### Pytest Configuration (`pytest.ini`)

```ini
[tool:pytest]
# Browser settings
playwright_browser = chromium        # chromium, firefox, webkit
playwright_headless = false         # true for headless mode
playwright_slow_mo = 100           # Slow down for visibility

# Report settings
addopts =
    --html=reports/report.html
    --screenshot=on
    --video=on
```

### Browser Context Settings (`conftest.py`)

```python
# Viewport size
viewport={'width': 1920, 'height': 1080}

# Video recording
record_video_dir="reports/videos/"
```

## 📈 Reports & Analysis

### HTML Reports

- **Main Report**: `reports/report.html` - Overview of all test results
- **Individual Reports**: Custom detailed reports for each test with embedded screenshots
- **Video Recordings**: Automatic video capture of test execution

### Accessing Reports

```bash
# Open main HTML report
start reports/report.html          # Windows
open reports/report.html           # macOS
xdg-open reports/report.html       # Linux
```

## 🔧 Advanced Usage

### Custom Screenshot Manager

```python
# Initialize with custom base path
screenshot_manager = ScreenshotManager(base_path="custom_screenshots")

# Set test context
screenshot_manager.set_current_test("my_test")

# Cleanup old screenshots
screenshot_manager.cleanup_old_screenshots(days_to_keep=7)
```

### Responsive Testing

```python
def test_responsive_design(self, page):
    viewports = [
        (1920, 1080, "desktop"),
        (768, 1024, "tablet"),
        (375, 667, "mobile")
    ]

    for width, height, device in viewports:
        page.set_viewport_size({"width": width, "height": height})
        self.capture_screenshot(page, f"responsive_{device}")
```

### Custom Test Scenarios

```python
def test_with_custom_scenario(self, page):
    def search_workflow(page):
        page.fill('input[name="q"]', "test query")
        page.keyboard.press("Enter")
        page.wait_for_load_state('networkidle')

    # Run scenario with automatic screenshot handling
    self.run_test_scenario(page, search_workflow, "search_workflow")
```

## 🐛 Troubleshooting

### Common Issues

1. **Playwright Installation Issues**

   ```bash
   # Reinstall browsers
   playwright install --force
   ```

2. **Permission Errors**

   ```bash
   # Ensure write permissions for screenshot and report directories
   chmod 755 screenshots reports
   ```

3. **Test Timeout Issues**
   ```python
   # Increase timeout in test methods
   page.wait_for_selector(selector, timeout=10000)
   ```

### Browser Issues

```bash
# Run with different browser
pytest --browser chromium
pytest --browser firefox
pytest --browser webkit

# Run in headed mode for debugging
pytest --headed --slowmo 1000
```

## 📝 Test Markers

Available pytest markers:

- `@pytest.mark.screenshot` - Tests requiring screenshot validation
- `@pytest.mark.slow` - Long-running tests
- `@pytest.mark.smoke` - Smoke tests for basic functionality
- `@pytest.mark.regression` - Regression tests

```bash
# Run only screenshot tests
pytest -m screenshot

# Skip slow tests
pytest -m "not slow"

# Run smoke tests only
pytest -m smoke
```

## 🤝 Contributing

1. Follow the existing code structure
2. Add tests for new features
3. Ensure all tests pass with screenshots
4. Update documentation for new functionality

## 📄 License

This project is open source and available under the MIT License.

---

## 🚀 Ready to Start Testing!

Your screenshot automation framework is ready to use. Start by running the example tests:

```bash
pytest tests/test_basic_functionality.py -v
```

Check the generated screenshots in the `screenshots/` directory and HTML report in `reports/report.html`!
