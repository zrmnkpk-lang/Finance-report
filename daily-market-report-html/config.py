"""
Configuration for Daily Market Report HTML Generator
"""

import os
from datetime import datetime

# Paths
MARKET_REPORT_BASE_PATH = r"C:\Users\xiaochuan\.openclaw\workspace\skills\daily-market-report\reports"
HTML_OUTPUT_BASE_PATH = r"C:\Users\xiaochuan\.openclaw\workspace\skills\daily-market-report-html\output"
TEMPLATE_PATH = r"C:\Users\xiaochuan\.openclaw\workspace\skills\daily-market-report-html\templates\report_template.html"

# Create output directory if it doesn't exist
os.makedirs(HTML_OUTPUT_BASE_PATH, exist_ok=True)

# Default date format
DATE_FORMAT = "%Y-%m-%d"

# Chart configuration
CHART_CONFIG = {
    "width": 800,
    "height": 400,
    "colors": {
        "positive": "#26A185",
        "negative": "#E74C3C",
        "neutral": "#3498DB"
    }
}

# News display limits
MAX_NEWS_ITEMS = 10
MAX_NEWS_TITLE_LENGTH = 80

# Technical analysis display
SHOW_TECHNICAL_ANALYSIS = True
TECHNICAL_INDICATORS = ["RSI", "MACD", "Volume Ratio"]

# Website metadata
WEBSITE_TITLE = "每日财经报告 - Daily Market Report"
WEBSITE_DESCRIPTION = "专业的每日财经市场分析报告，包含A股、美股市场数据、新闻分析和技术指标"