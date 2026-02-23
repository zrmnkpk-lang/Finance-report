#!/usr/bin/env python3
"""
Daily Market Report HTML Generator
Simplified version that directly reads from workspace root
"""

import os
import re
import json
from datetime import datetime
from pathlib import Path

def extract_market_data_from_md(md_content):
    """Extract structured market data from markdown content"""
    data = {
        'date': '',
        'ashare_indices': {},
        'us_indices': {},
        'news': [],
        'technical_analysis': {}
    }
    
    # Extract report date from title or header
    date_match = re.search(r'报告日期[：:]\s*(\d{4}年\d{1,2}月\d{1,2}日)', md_content)
    if date_match:
        date_str = date_match.group(1)
        # Convert to YYYY-MM-DD format
        year = re.search(r'(\d{4})年', date_str)
        month = re.search(r'(\d{1,2})月', date_str)
        day = re.search(r'(\d{1,2})日', date_str)
        if year and month and day:
            data['date'] = f"{year.group(1)}-{int(month.group(1)):02d}-{int(day.group(1)):02d}"
    
    # If no date found in header, try filename pattern from content
    if not data['date']:
        # Look for any date pattern in the file
        date_patterns = [
            r'daily-market-report-(\d{4}-\d{2}-\d{2})',
            r'(\d{4})-(\d{2})-(\d{2})'
        ]
        for pattern in date_patterns:
            match = re.search(pattern, md_content)
            if match:
                if len(match.groups()) == 3:
                    data['date'] = f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
                else:
                    data['date'] = match.group(1)
                break
    
    # Extract A-share data
    ashare_section = re.search(r'### A股市场.*?(- \*\*收盘价\*\*:\s*([^\n]+).*?- \*\*涨跌幅\*\*:\s*([^\n]+))', md_content, re.DOTALL)
    if ashare_section:
        price = ashare_section.group(2).strip()
        change = ashare_section.group(3).strip()
        data['ashare_indices']['上证指数'] = {'value': price, 'change': change}
    
    # Extract US market data using regex patterns
    us_patterns = [
        (r'- \*\*SPY \(标普500 ETF\)\*\*:\s*\$?([^\s]+)\s*\(([^)]+)\)', 'SPY'),
        (r'- \*\*DIA \(道琼斯ETF\)\*\*:\s*\$?([^\s]+)\s*\(([^)]+)\)', 'DIA'),
        (r'- \*\*QQQ \(纳斯达克100 ETF\)\*\*:\s*\$?([^\s]+)\s*\(([^)]+)\)', 'QQQ')
    ]
    
    for pattern, index_name in us_patterns:
        match = re.search(pattern, md_content)
        if match:
            value = match.group(1)
            change = match.group(2)
            # Add dollar sign back for display
            if not value.startswith('$'):
                value = f"${value}"
            data['us_indices'][index_name] = {'value': value, 'change': change}
    
    return data

def generate_html_template(data):
    """Generate HTML template with market data"""
    if data['date']:
        try:
            date_obj = datetime.strptime(data['date'], '%Y-%m-%d')
            formatted_date = date_obj.strftime('%Y年%m月%d日')
        except:
            formatted_date = "Unknown Date"
    else:
        formatted_date = datetime.now().strftime('%Y年%m月%d日')
    
    # Generate market tables
    ashare_table_rows = ""
    if data['ashare_indices']:
        for index, info in data['ashare_indices'].items():
            change_class = "positive" if '+' in info['change'] else "negative"
            ashare_table_rows += f"""
            <tr>
                <td class="index-name">{index}</td>
                <td class="index-value">{info['value']}</td>
                <td class="index-change {change_class}">{info['change']}</td>
            </tr>
            """
    else:
        ashare_table_rows = '<tr><td colspan="3" class="no-data">暂无数据</td></tr>'
    
    us_table_rows = ""
    if data['us_indices']:
        for index, info in data['us_indices'].items():
            change_class = "positive" if '+' in info['change'] else "negative"
            us_table_rows += f"""
            <tr>
                <td class="index-name">{index}</td>
                <td class="index-value">{info['value']}</td>
                <td class="index-change {change_class}">{info['change']}</td>
            </tr>
            """
    else:
        us_table_rows = '<tr><td colspan="3" class="no-data">暂无数据</td></tr>'
    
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
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            border-radius: 8px;
            overflow: hidden;
        }}
        
        .market-table th {{
            background: #3498db;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        
        .market-table td {{
            padding: 12px 15px;
            border-bottom: 1px solid #ecf0f1;
        }}
        
        .market-table tr:last-child td {{
            border-bottom: none;
        }}
        
        .index-name {{
            font-weight: bold;
            color: #2c3e50;
        }}
        
        .index-value {{
            font-family: 'Courier New', monospace;
            color: #27ae60;
            font-weight: 600;
        }}
        
        .index-change.positive {{
            color: #27ae60;
            font-weight: bold;
        }}
        
        .index-change.negative {{
            color: #e74c3c;
            font-weight: bold;
        }}
        
        .no-data {{
            text-align: center;
            color: #7f8c8d;
            font-style: italic;
            padding: 20px;
        }}
        
        .news-item {{
            background: #f8f9fa;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #3498db;
            border-radius: 5px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            color: #7f8c8d;
            font-size: 0.9em;
            border-top: 1px solid #ecf0f1;
            background: #f8f9fa;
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
            
            .header {{
                padding: 20px;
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
        # Look for the latest daily market report in workspace root
        workspace_root = Path(__file__).parent.parent.parent
        print(f"Looking for reports in: {workspace_root}")
        
        # Find all daily market report files
        md_files = list(workspace_root.glob("daily-market-report-*.md"))
        if not md_files:
            print("No daily market report files found in workspace root")
            return False
        
        # Get the latest file by modification time
        latest_file = max(md_files, key=lambda x: x.stat().st_mtime)
        print(f"Reading report: {latest_file.name}")
        
        # Read the markdown file
        with open(latest_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Extract structured data
        market_data = extract_market_data_from_md(md_content)
        
        # Generate HTML
        html_content = generate_html_template(market_data)
        
        # Save HTML file
        output_dir = Path(__file__).parent / "html_reports"
        output_dir.mkdir(exist_ok=True)
        
        if market_data['date']:
            html_filename = f"daily-market-report-{market_data['date']}.html"
        else:
            # Extract date from filename
            filename = latest_file.name
            date_part = filename.replace("daily-market-report-", "").replace(".md", "")
            html_filename = f"daily-market-report-{date_part}.html"
        
        html_path = output_dir / html_filename
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"HTML report generated successfully: {html_path}")
        return True
        
    except Exception as e:
        print(f"Error generating HTML report: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        exit(0)
    else:
        exit(1)