#!/usr/bin/env python3
"""
Daily Market Report HTML Generator - Main Entry Point
"""

import sys
import os
from pathlib import Path

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

try:
    from utils import load_latest_market_report, extract_market_data_from_md, create_html_output_dir, generate_styled_html
    
    def main():
        """Main function to generate HTML report from latest markdown report"""
        try:
            # Load latest markdown report
            md_file = load_latest_market_report()
            print(f"✓ Loading market report: {md_file}")
            
            with open(md_file, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # Extract structured data
            market_data = extract_market_data_from_md(md_content)
            
            # Generate HTML content
            html_content = generate_styled_html(market_data)
            
            # Create output directory and save HTML file
            output_dir = create_html_output_dir()
            
            if market_data['date']:
                html_filename = f"daily-market-report-{market_data['date']}.html"
            else:
                from datetime import datetime
                html_filename = f"daily-market-report-{datetime.now().strftime('%Y-%m-%d')}.html"
            
            html_path = output_dir / html_filename
            
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"✓ HTML report generated successfully: {html_path}")
            return str(html_path)
            
        except Exception as e:
            print(f"✗ Error in HTML report generation: {e}")
            return None

    if __name__ == "__main__":
        result = main()
        if result:
            sys.exit(0)
        else:
            sys.exit(1)

except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure all required files are in the same directory")
    sys.exit(1)