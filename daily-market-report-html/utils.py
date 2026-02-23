#!/usr/bin/env python3
"""
Utility functions for Daily Market Report HTML Generator
"""

import re
import json
from datetime import datetime
from pathlib import Path

def extract_market_data_from_md(md_content):
    """Extract structured market data from markdown content with improved parsing"""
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
    
    # If no date found in header, try filename pattern
    if not data['date']:
        date_match = re.search(r'daily-market-report-(\d{4}-\d{2}-\d{2})', md_content)
        if date_match:
            data['date'] = date_match.group(1)
    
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
    
    # Alternative extraction for US data if above fails
    if not data['us_indices']:
        us_section = re.search(r'### 美股市场.*?(- \*\*SPY.*?)(?:\n\n|\Z)', md_content, re.DOTALL)
        if us_section:
            us_lines = us_section.group(1).split('\n')
            for line in us_lines:
                if '**SPY' in line:
                    # Parse SPY line
                    spy_match = re.search(r'\*\*SPY.*?:\s*\$?([^\s]+)\s*\(([^)]+)\)', line)
                    if spy_match:
                        data['us_indices']['SPY'] = {'value': f"${spy_match.group(1)}", 'change': spy_match.group(2)}
                elif '**DIA' in line:
                    dia_match = re.search(r'\*\*DIA.*?:\s*\$?([^\s]+)\s*\(([^)]+)\)', line)
                    if dia_match:
                        data['us_indices']['DIA'] = {'value': f"${dia_match.group(1)}", 'change': dia_match.group(2)}
                elif '**QQQ' in line:
                    qqq_match = re.search(r'\*\*QQQ.*?:\s*\$?([^\s]+)\s*\(([^)]+)\)', line)
                    if qqq_match:
                        data['us_indices']['QQQ'] = {'value': f"${qqq_match.group(1)}", 'change': qqq_match.group(2)}
    
    return data

def load_latest_market_report():
    """Load the latest daily market report markdown file from workspace"""
    # Check workspace root first
    workspace_root = Path.cwd().parent if 'skills' in str(Path.cwd()) else Path.cwd()
    
    # Look for daily-market-report files
    md_files = list(workspace_root.glob("daily-market-report-*.md"))
    
    if not md_files:
        # Also check current directory
        md_files = list(Path.cwd().glob("daily-market-report-*.md"))
    
    if not md_files:
        raise FileNotFoundError("No daily market report markdown files found")
    
    # Sort by date and get the latest
    latest_file = max(md_files, key=lambda x: x.stat().st_mtime)
    return latest_file

def create_html_output_dir():
    """Create output directory for HTML reports"""
    output_dir = Path.cwd() / "html_reports"
    output_dir.mkdir(exist_ok=True)
    return output_dir

def generate_styled_html(data):
    """Generate professional HTML with proper styling and responsive design"""
    date_obj = datetime.strptime(data['date'], '%Y-%m-%d') if data['date'] else datetime.now()
    formatted_date = date_obj.strftime('%Y年%m月%d日')
    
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
    
    html_content = f"""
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
    
    return html_content