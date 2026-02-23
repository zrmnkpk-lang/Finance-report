#!/usr/bin/env python3
"""
Simple Enhanced HTML Generator for Daily Market Reports
Directly processes the latest daily market report markdown file
"""

import re
import os
from pathlib import Path

def read_market_report():
    """Read the latest daily market report"""
    # Direct path to the workspace root
    workspace_root = Path("C:/Users/xiaochuan/.openclaw/workspace")
    
    # Look for the most recent daily market report
    report_files = list(workspace_root.glob("daily-market-report-*.md"))
    
    if not report_files:
        # Try current directory as fallback
        report_files = list(Path(".").glob("daily-market-report-*.md"))
    
    if not report_files:
        raise FileNotFoundError("No daily market report files found")
    
    # Get the most recent file by modification time
    latest_report = max(report_files, key=lambda f: f.stat().st_mtime)
    print(f"Reading report: {latest_report}")
    
    with open(latest_report, 'r', encoding='utf-8') as f:
        content = f.read()
    
    return content, latest_report.name

def extract_report_date(md_content):
    """Extract report date from markdown content"""
    # Try to find date in the format "报告日期**: 2026年2月23日"
    date_match = re.search(r'报告日期[：:]\s*(\d{4}年\d{1,2}月\d{1,2}日)', md_content)
    if date_match:
        return date_match.group(1)
    
    # Fallback: extract from filename
    filename_match = re.search(r'daily-market-report-(\d{4})-(\d{2})-(\d{2})', md_content)
    if filename_match:
        year, month, day = filename_match.groups()
        return f"{year}年{int(month)}月{int(day)}日"
    
    return "2026年02月23日"

def extract_market_indices(md_content):
    """Extract A-share and US market indices"""
    ashare_data = {}
    us_data = {}
    
    # Extract A-share indices
    ashare_pattern = r'\*\*A股市场表现.*?-\s*\*\*(.*?)\*\*:\s*([^\n]+)'
    ashare_matches = re.findall(ashare_pattern, md_content, re.DOTALL)
    for name, value in ashare_matches:
        ashare_data[name.strip()] = value.strip()
    
    # Extract US indices
    us_pattern = r'\*\*美股市场表现.*?-\s*\*\*(.*?)\*\*:\s*([^\n]+)'
    us_matches = re.findall(us_pattern, md_content, re.DOTALL)
    for name, value in us_matches:
        us_data[name.strip()] = value.strip()
    
    return ashare_data, us_data

def extract_sections(md_content):
    """Extract all major sections from the report"""
    sections = {}
    
    # Define section patterns
    section_patterns = [
        (r'## 技术分析.*?(?=##|$)', 'technical_analysis'),
        (r'## 市场解读.*?(?=##|$)', 'market_interpretation'),
        (r'## 板块热点分析.*?(?=##|$)', 'sector_analysis'),
        (r'## 后市展望.*?(?=##|$)', 'outlook'),
        (r'## 风险提示.*?(?=---|$)', 'risk_warnings')
    ]
    
    for pattern, section_name in section_patterns:
        match = re.search(pattern, md_content, re.DOTALL | re.MULTILINE)
        if match:
            content = match.group(0)
            # Clean up the section content
            content = re.sub(r'^#+\s*', '', content)  # Remove header markers
            content = content.strip()
            sections[section_name] = content
        else:
            sections[section_name] = "暂无详细分析"
    
    return sections

def clean_markdown_content(content):
    """Clean markdown formatting for HTML display"""
    # Remove markdown bold markers but keep the text
    content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
    content = re.sub(r'\*(.*?)\*', r'<em>\1</em>', content)
    
    # Convert markdown lists to HTML
    lines = content.split('\n')
    html_lines = []
    in_list = False
    
    for line in lines:
        line = line.strip()
        if line.startswith('- ') or line.startswith('* '):
            if not in_list:
                html_lines.append('<ul>')
                in_list = True
            item_text = line[2:].strip()
            html_lines.append(f'<li>{item_text}</li>')
        else:
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            if line:
                html_lines.append(f'<p>{line}</p>')
    
    if in_list:
        html_lines.append('</ul>')
    
    return '\n'.join(html_lines)

def generate_enhanced_html(report_content, report_filename):
    """Generate comprehensive HTML report"""
    # Extract data
    report_date = extract_report_date(report_content)
    ashare_indices, us_indices = extract_market_indices(report_content)
    sections = extract_sections(report_content)
    
    # Clean section content
    cleaned_sections = {}
    for section_name, content in sections.items():
        cleaned_sections[section_name] = clean_markdown_content(content)
    
    # Generate HTML
    html_template = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>每日财经报告 - {report_date}</title>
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
            line-height: 1.6;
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
            font-size: 1.8em;
        }}
        
        .section h3 {{
            color: #34495e;
            margin: 20px 0 15px 0;
            padding-left: 10px;
            border-left: 4px solid #3498db;
            font-size: 1.4em;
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
        
        .positive {{
            color: #27ae60;
            font-weight: bold;
        }}
        
        .negative {{
            color: #e74c3c;
            font-weight: bold;
        }}
        
        .content p {{
            margin: 10px 0;
            color: #34495e;
        }}
        
        .content ul {{
            margin: 10px 0;
            padding-left: 20px;
        }}
        
        .content li {{
            margin: 5px 0;
            color: #34495e;
        }}
        
        .content strong {{
            color: #2c3e50;
        }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            color: #7f8c8d;
            font-size: 0.9em;
            border-top: 1px solid #ecf0f1;
            background: #f8f9fa;
        }
        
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
            
            .section h2 {{
                font-size: 1.5em;
            }}
            
            .section h3 {{
                font-size: 1.2em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 每日财经报告</h1>
            <div class="date">{report_date}</div>
        </div>
        
        <div class="content">
            <!-- Market Indices Section -->
            <div class="section">
                <h2>📈 市场指数表现</h2>
                
                <h3>🇨🇳 A股市场</h3>
                <table class="market-table">
                    <thead>
                        <tr>
                            <th>指数</th>
                            <th>收盘点位</th>
                            <th>涨跌幅</th>
                        </tr>
                    </thead>
                    <tbody>
'''
    
    # Add A-share data
    if ashare_indices:
        for index_name, value_str in ashare_indices.items():
            # Parse value and change
            parts = value_str.split()
            if len(parts) >= 2:
                value = parts[0]
                change = parts[1] if len(parts) > 1 else ""
                change_class = "positive" if "+" in change else "negative"
                html_template += f'''
                        <tr>
                            <td class="index-name">{index_name}</td>
                            <td class="index-value">{value}</td>
                            <td class="{change_class}">{change}</td>
                        </tr>
'''
            else:
                html_template += f'''
                        <tr>
                            <td class="index-name">{index_name}</td>
                            <td colspan="2">{value_str}</td>
                        </tr>
'''
    else:
        html_template += '''
                        <tr>
                            <td colspan="3" style="text-align: center; color: #7f8c8d;">暂无A股数据</td>
                        </tr>
'''
    
    html_template += '''
                    </tbody>
                </table>
                
                <h3>🇺🇸 美股市场</h3>
                <table class="market-table">
                    <thead>
                        <tr>
                            <th>指数</th>
                            <th>当前价</th>
                            <th>涨跌幅</th>
                        </tr>
                    </thead>
                    <tbody>
'''
    
    # Add US data
    if us_indices:
        for index_name, value_str in us_indices.items():
            # Parse value and change
            parts = value_str.split()
            if len(parts) >= 2:
                value = parts[0]
                change = parts[1] if len(parts) > 1 else ""
                change_class = "positive" if "+" in change else "negative"
                html_template += f'''
                        <tr>
                            <td class="index-name">{index_name}</td>
                            <td class="index-value">{value}</td>
                            <td class="{change_class}">{change}</td>
                        </tr>
'''
            else:
                html_template += f'''
                        <tr>
                            <td class="index-name">{index_name}</td>
                            <td colspan="2">{value_str}</td>
                        </tr>
'''
    else:
        html_template += '''
                        <tr>
                            <td colspan="3" style="text-align: center; color: #7f8c8d;">暂无美股数据</td>
                        </tr>
'''
    
    html_template += '''
                    </tbody>
                </table>
            </div>
            
            <!-- Technical Analysis -->
            <div class="section">
                <h2>🔍 技术分析</h2>
                ''' + cleaned_sections.get('technical_analysis', '<p>暂无技术分析</p>') + '''
            </div>
            
            <!-- Market Interpretation -->
            <div class="section">
                <h2>📊 市场解读</h2>
                ''' + cleaned_sections.get('market_interpretation', '<p>暂无市场解读</p>') + '''
            </div>
            
            <!-- Sector Analysis -->
            <div class="section">
                <h2>🏢 板块热点分析</h2>
                ''' + cleaned_sections.get('sector_analysis', '<p>暂无板块分析</p>') + '''
            </div>
            
            <!-- Outlook -->
            <div class="section">
                <h2>🔮 后市展望</h2>
                ''' + cleaned_sections.get('outlook', '<p>暂无后市展望</p>') + '''
            </div>
            
            <!-- Risk Warnings -->
            <div class="section">
                <h2>⚠️ 风险提示</h2>
                ''' + cleaned_sections.get('risk_warnings', '<p>暂无风险提示</p>') + '''
            </div>
        </div>
        
        <div class="footer">
            <p>本报告基于真实市场数据生成 | 数据来源：akshare, Finnhub API</p>
            <p>© 2026 每日财经报告系统 | 仅供参考，不构成投资建议</p>
        </div>
    </div>
</body>
</html>
'''
    
    return html_template

def main():
    """Main function to generate enhanced HTML report"""
    try:
        # Read the market report
        report_content, filename = read_market_report()
        
        # Generate HTML
        html_content = generate_enhanced_html(report_content, filename)
        
        # Create output directory
        output_dir = Path("C:/Users/xiaochuan/.openclaw/workspace/skills/daily-market-report-html/html_reports")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save HTML file
        html_filename = filename.replace('.md', '.html')
        html_path = output_dir / html_filename
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"Enhanced HTML report generated successfully: {html_path}")
        return str(html_path)
        
    except Exception as e:
        print(f"Error generating enhanced HTML report: {e}")
        return None

if __name__ == "__main__":
    main()