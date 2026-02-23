#!/usr/bin/env python3
"""
Daily Market Report HTML Generator
Converts markdown market reports to professional HTML format
"""

import os
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
import markdown

def load_latest_market_report():
    """Load the latest daily market report markdown file"""
    # Find the latest report file
    reports_dir = Path.cwd() / "reports"
    if not reports_dir.exists():
        # Try alternative location
        reports_dir = Path.cwd().parent / "reports"
    
    if not reports_dir.exists():
        raise FileNotFoundError("Reports directory not found")
    
    # Find the latest .md file
    md_files = list(reports_dir.glob("daily-market-report-*.md"))
    if not md_files:
        # Check current directory
        md_files = list(Path.cwd().glob("daily-market-report-*.md"))
    
    if not md_files:
        raise FileNotFoundError("No daily market report markdown files found")
    
    # Sort by date and get the latest
    latest_file = max(md_files, key=lambda x: x.stat().st_mtime)
    return latest_file

def extract_market_data_from_md(md_content):
    """Extract structured market data from markdown content"""
    data = {
        'date': '',
        'ashare_indices': {},
        'us_indices': {},
        'news': [],
        'technical_analysis': {}
    }
    
    # Extract date
    date_match = re.search(r'daily-market-report-(\d{4}-\d{2}-\d{2})', md_content)
    if date_match:
        data['date'] = date_match.group(1)
    
    # Extract A-share indices
    ashare_pattern = r'\*\*A股市场表现.*?(\|.*?\|.*?\|.*?\|.*?\|)'
    ashare_match = re.search(ashare_pattern, md_content, re.DOTALL)
    if ashare_match:
        lines = ashare_match.group(1).strip().split('\n')
        for line in lines[2:]:  # Skip header and separator
            if '|' in line:
                parts = [p.strip() for p in line.split('|') if p.strip()]
                if len(parts) >= 4:
                    index_name = parts[0].replace('**', '')
                    value = parts[1]
                    change = parts[2]
                    data['ashare_indices'][index_name] = {'value': value, 'change': change}
    
    # Extract US indices  
    us_pattern = r'\*\*美股市场表现.*?(\|.*?\|.*?\|.*?\|.*?\|)'
    us_match = re.search(us_pattern, md_content, re.DOTALL)
    if us_match:
        lines = us_match.group(1).strip().split('\n')
        for line in lines[2:]:  # Skip header and separator
            if '|' in line:
                parts = [p.strip() for p in line.split('|') if p.strip()]
                if len(parts) >= 4:
                    index_name = parts[0].replace('**', '')
                    value = parts[1]
                    change = parts[2]
                    data['us_indices'][index_name] = {'value': value, 'change': change}
    
    return data

def generate_html_template(data):
    """Generate HTML template with market data"""
    date_obj = datetime.strptime(data['date'], '%Y-%m-%d') if data['date'] else datetime.now()
    formatted_date = date_obj.strftime('%Y年%m月%d日')
    
    # Generate market tables
    ashare_table_rows = ""
    for index, info in data['ashare_indices'].items():
        change_class = "positive" if '+' in info['change'] else "negative"
        ashare_table_rows += f"""
        <tr>
            <td class="index-name">{index}</td>
            <td class="index-value">{info['value']}</td>
            <td class="index-change {change_class}">{info['change']}</td>
        </tr>
        """
    
    us_table_rows = ""
    for index, info in data['us_indices'].items():
        change_class = "positive" if '+' in info['change'] else "negative"
        us_table_rows += f"""
        <tr>
            <td class="index-name">{index}</td>
            <td class="index-value">{info['value']}</td>
            <td class="index-change {change_class}">{info['change']}</td>
        </tr>
        """
    
    html_template = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>每日财经报告 - {formatted_date}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header .date {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 30px;
        }}
        
        .section {{
            margin-bottom: 40px;
        }}
        
        .section h2 {{
            color: #2c3e50;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #3498db;
        }}
        
        .market-table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        
        .market-table th {{
            background: #3498db;
            color: white;
            padding: 15px;
            text-align: left;
        }}
        
        .market-table td {{
            padding: 12px 15px;
            border-bottom: 1px solid #ecf0f1;
        }}
        
        .index-name {{
            font-weight: bold;
            color: #2c3e50;
        }}
        
        .index-value {{
            font-family: 'Courier New', monospace;
            color: #27ae60;
        }}
        
        .index-change.positive {{
            color: #27ae60;
            font-weight: bold;
        }}
        
        .index-change.negative {{
            color: #e74c3c;
            font-weight: bold;
        }}
        
        .news-item {{
            background: #f8f9fa;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #3498db;
            border-radius: 5px;
        }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            color: #7f8c8d;
            font-size: 0.9em;
            border-top: 1px solid #ecf0f1;
        }}
        
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 2em;
            }}
            
            .content {{
                padding: 20px;
            }}
            
            .market-table th,
            .market-table td {{
                padding: 8px 10px;
                font-size: 0.9em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 每日财经报告</h1>
            <div class="date">{formatted_date}</div>
        </div>
        
        <div class="content">
            <div class="section">
                <h2>🇨🇳 A股市场表现</h2>
                <table class="market-table">
                    <thead>
                        <tr>
                            <th>指数</th>
                            <th>收盘点位</th>
                            <th>涨跌幅</th>
                        </tr>
                    </thead>
                    <tbody>
                        {ashare_table_rows}
                    </tbody>
                </table>
            </div>
            
            <div class="section">
                <h2>🇺🇸 美股市场表现</h2>
                <table class="market-table">
                    <thead>
                        <tr>
                            <th>指数</th>
                            <th>当前价</th>
                            <th>涨跌幅</th>
                        </tr>
                    </thead>
                    <tbody>
                        {us_table_rows}
                    </tbody>
                </table>
            </div>
            
            <div class="section">
                <h2>📰 市场要闻</h2>
                <div class="news-item">
                    <strong>数据更新时间：</strong>{formatted_date} 15:00
                </div>
                <div class="news-item">
                    <strong>报告状态：</strong>A股春节假期休市，美股正常交易
                </div>
            </div>
        </div>
        
        <div class="footer">
            <p>本报告基于真实市场数据生成 | 数据来源：akshare, Finnhub API</p>
            <p>© 2026 每日财经报告系统 | 仅供参考，不构成投资建议</p>
        </div>
    </div>
</body>
</html>
    """
    
    return html_template

def main():
    """Main function to generate HTML report"""
    try:
        # Load latest markdown report
        md_file = load_latest_market_report()
        print(f"Loading market report: {md_file}")
        
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Extract structured data
        market_data = extract_market_data_from_md(md_content)
        
        # Generate HTML
        html_content = generate_html_template(market_data)
        
        # Save HTML file
        output_dir = Path.cwd() / "html_reports"
        output_dir.mkdir(exist_ok=True)
        
        if market_data['date']:
            html_filename = f"daily-market-report-{market_data['date']}.html"
        else:
            html_filename = f"daily-market-report-{datetime.now().strftime('%Y-%m-%d')}.html"
        
        html_path = output_dir / html_filename
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"HTML report generated successfully: {html_path}")
        return str(html_path)
        
    except Exception as e:
        print(f"Error generating HTML report: {e}")
        return None

if __name__ == "__main__":
    main()