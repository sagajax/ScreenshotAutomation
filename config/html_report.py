"""
HTML Report Configuration and Custom Reporting Utilities
"""

import os
import base64
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


def pytest_html_report_title(report):
    """Customize the HTML report title."""
    report.title = "Screenshot Automation Test Report"


def pytest_html_results_summary(prefix, summary, postfix):
    """Customize the results summary in HTML report."""
    prefix.extend([
        "<h2>Screenshot Automation Framework</h2>",
        f"<p><strong>Report Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>",
        "<p><strong>Framework:</strong> Playwright + Pytest + Screenshot Automation</p>"
    ])


def pytest_html_results_table_header(cells):
    """Customize the results table header."""
    cells.insert(2, "<th>Screenshots</th>")
    cells.insert(3, "<th>Duration</th>")


def pytest_html_results_table_row(report, cells):
    """Customize the results table rows to include screenshots."""
    # Add screenshot count
    screenshot_count = getattr(report, 'screenshot_count', 0)
    cells.insert(2, f"<td>{screenshot_count}</td>")
    
    # Add duration
    duration = getattr(report, 'duration', 0)
    cells.insert(3, f"<td>{duration:.2f}s</td>")


class ScreenshotReportGenerator:
    """Generate custom HTML reports with embedded screenshots."""
    
    def __init__(self, output_dir: str = "reports"):
        """
        Initialize the report generator.
        
        Args:
            output_dir: Directory to store reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
    def generate_test_report(
        self, 
        test_name: str, 
        screenshots: List[Dict], 
        test_result: str,
        test_duration: float = 0
    ) -> str:
        """
        Generate detailed HTML report for a single test.
        
        Args:
            test_name: Name of the test
            screenshots: List of screenshot information
            test_result: 'passed', 'failed', or 'skipped'
            test_duration: Test execution time in seconds
            
        Returns:
            Path to generated report
        """
        report_path = self.output_dir / f"{test_name}_report.html"
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Test Report: {test_name}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    margin: 0;
                    padding: 20px;
                    background-color: #f5f5f5;
                }}
                .container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background-color: white;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                    overflow: hidden;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    text-align: center;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 2.5em;
                }}
                .status {{
                    display: inline-block;
                    padding: 8px 16px;
                    border-radius: 20px;
                    font-weight: bold;
                    margin-top: 10px;
                }}
                .status.passed {{
                    background-color: #4CAF50;
                    color: white;
                }}
                .status.failed {{
                    background-color: #f44336;
                    color: white;
                }}
                .status.skipped {{
                    background-color: #ff9800;
                    color: white;
                }}
                .content {{
                    padding: 30px;
                }}
                .test-info {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 20px;
                    margin-bottom: 30px;
                }}
                .info-card {{
                    background-color: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    border-left: 4px solid #667eea;
                }}
                .screenshots-section {{
                    margin-top: 30px;
                }}
                .screenshot-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                    gap: 20px;
                    margin-top: 20px;
                }}
                .screenshot-item {{
                    border: 1px solid #ddd;
                    border-radius: 8px;
                    overflow: hidden;
                    background-color: white;
                }}
                .screenshot-header {{
                    padding: 15px;
                    background-color: #f8f9fa;
                    border-bottom: 1px solid #ddd;
                }}
                .screenshot-image {{
                    width: 100%;
                    height: auto;
                    display: block;
                }}
                .screenshot-info {{
                    padding: 15px;
                    font-size: 0.9em;
                    color: #666;
                }}
                .step-badge {{
                    display: inline-block;
                    padding: 4px 8px;
                    border-radius: 12px;
                    font-size: 0.8em;
                    font-weight: bold;
                }}
                .step-badge.progress {{
                    background-color: #e3f2fd;
                    color: #1976d2;
                }}
                .step-badge.passed {{
                    background-color: #e8f5e8;
                    color: #2e7d32;
                }}
                .step-badge.failed {{
                    background-color: #ffebee;
                    color: #c62828;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Test Report</h1>
                    <p>{test_name}</p>
                    <span class="status {test_result}">{test_result.upper()}</span>
                </div>
                
                <div class="content">
                    <div class="test-info">
                        <div class="info-card">
                            <h3>Test Name</h3>
                            <p>{test_name}</p>
                        </div>
                        <div class="info-card">
                            <h3>Result</h3>
                            <p><span class="status {test_result}">{test_result.upper()}</span></p>
                        </div>
                        <div class="info-card">
                            <h3>Duration</h3>
                            <p>{test_duration:.2f} seconds</p>
                        </div>
                        <div class="info-card">
                            <h3>Screenshots</h3>
                            <p>{len(screenshots)} captured</p>
                        </div>
                    </div>
                    
                    <div class="screenshots-section">
                        <h2>Screenshots Timeline</h2>
                        <div class="screenshot-grid">
        """
        
        # Add screenshots to the report
        for i, screenshot in enumerate(screenshots):
            screenshot_path = screenshot.get('path', '')
            step_name = screenshot.get('step', f'Step {i+1}')
            result_type = screenshot.get('result', 'progress')
            
            # Try to embed image as base64
            image_data = self._get_image_base64(screenshot_path)
            if image_data:
                html_content += f"""
                            <div class="screenshot-item">
                                <div class="screenshot-header">
                                    <h4>{step_name}</h4>
                                    <span class="step-badge {result_type}">{result_type.upper()}</span>
                                </div>
                                <img src="data:image/png;base64,{image_data}" alt="{step_name}" class="screenshot-image">
                                <div class="screenshot-info">
                                    <strong>File:</strong> {Path(screenshot_path).name}<br>
                                    <strong>Type:</strong> {result_type}
                                </div>
                            </div>
                """
            else:
                html_content += f"""
                            <div class="screenshot-item">
                                <div class="screenshot-header">
                                    <h4>{step_name}</h4>
                                    <span class="step-badge {result_type}">{result_type.upper()}</span>
                                </div>
                                <div class="screenshot-info">
                                    <strong>File:</strong> {screenshot_path}<br>
                                    <strong>Type:</strong> {result_type}<br>
                                    <em>Image could not be loaded</em>
                                </div>
                            </div>
                """
        
        html_content += """
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Write the report
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return str(report_path)
    
    def _get_image_base64(self, image_path: str) -> str:
        """
        Convert image to base64 for embedding in HTML.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Base64 encoded image string
        """
        try:
            if not os.path.exists(image_path):
                return ""
                
            with open(image_path, 'rb') as f:
                image_data = f.read()
                return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            print(f"Error encoding image {image_path}: {e}")
            return ""
    
    def generate_summary_report(self, test_results: List[Dict]) -> str:
        """
        Generate summary report for all tests.
        
        Args:
            test_results: List of test result dictionaries
            
        Returns:
            Path to generated summary report
        """
        report_path = self.output_dir / "test_summary.html"
        
        total_tests = len(test_results)
        passed_tests = sum(1 for t in test_results if t.get('result') == 'passed')
        failed_tests = sum(1 for t in test_results if t.get('result') == 'failed')
        total_screenshots = sum(len(t.get('screenshots', [])) for t in test_results)
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Test Summary Report</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    margin: 0;
                    padding: 20px;
                    background-color: #f5f5f5;
                }}
                .container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background-color: white;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    text-align: center;
                }}
                .stats {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 20px;
                    padding: 30px;
                }}
                .stat-card {{
                    text-align: center;
                    padding: 20px;
                    border-radius: 8px;
                    color: white;
                }}
                .stat-card.total {{ background: linear-gradient(45deg, #667eea, #764ba2); }}
                .stat-card.passed {{ background: linear-gradient(45deg, #4CAF50, #45a049); }}
                .stat-card.failed {{ background: linear-gradient(45deg, #f44336, #da190b); }}
                .stat-card.screenshots {{ background: linear-gradient(45deg, #ff9800, #f57c00); }}
                .stat-number {{
                    font-size: 2.5em;
                    font-weight: bold;
                    margin: 0;
                }}
                .test-list {{
                    padding: 30px;
                }}
                .test-item {{
                    border: 1px solid #ddd;
                    border-radius: 8px;
                    margin-bottom: 15px;
                    overflow: hidden;
                }}
                .test-header {{
                    padding: 15px;
                    background-color: #f8f9fa;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }}
                .status {{
                    padding: 4px 12px;
                    border-radius: 12px;
                    font-weight: bold;
                    font-size: 0.9em;
                }}
                .status.passed {{ background-color: #4CAF50; color: white; }}
                .status.failed {{ background-color: #f44336; color: white; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Test Summary Report</h1>
                    <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="stats">
                    <div class="stat-card total">
                        <p class="stat-number">{total_tests}</p>
                        <p>Total Tests</p>
                    </div>
                    <div class="stat-card passed">
                        <p class="stat-number">{passed_tests}</p>
                        <p>Passed</p>
                    </div>
                    <div class="stat-card failed">
                        <p class="stat-number">{failed_tests}</p>
                        <p>Failed</p>
                    </div>
                    <div class="stat-card screenshots">
                        <p class="stat-number">{total_screenshots}</p>
                        <p>Screenshots</p>
                    </div>
                </div>
                
                <div class="test-list">
                    <h2>Test Details</h2>
        """
        
        for test in test_results:
            test_name = test.get('name', 'Unknown Test')
            result = test.get('result', 'unknown')
            screenshot_count = len(test.get('screenshots', []))
            duration = test.get('duration', 0)
            
            html_content += f"""
                    <div class="test-item">
                        <div class="test-header">
                            <div>
                                <strong>{test_name}</strong>
                                <br>
                                <small>Duration: {duration:.2f}s | Screenshots: {screenshot_count}</small>
                            </div>
                            <span class="status {result}">{result.upper()}</span>
                        </div>
                    </div>
            """
        
        html_content += """
                </div>
            </div>
        </body>
        </html>
        """
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return str(report_path)