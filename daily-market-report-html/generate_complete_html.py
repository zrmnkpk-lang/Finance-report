#!/usr/bin/env python3
"""
Complete Daily Market Report HTML Generator
Generates comprehensive HTML from full daily market report markdown files
"""

import re
import os
from pathlib import Path

def read_market_report():
    """Read the latest daily market report file"""
    # Look for the most recent daily market report
    workspace = Path.cwd().parent if 'skills' in str(Path.cwd()) else Path.cwd()
    
    # Find all daily market report files
    report_files = list(workspace.glob("daily-market-report-*.md"))
    if not report_files:
        # Try current directory
        report_files = list(Path.cwd().glob("daily-market-report-*.md"))
    
    if not report_files:
        raise FileNotFoundError("No daily market report files found")
    
    # Get the most recent file
    latest_file = max(report_files, key=lambda x: x.stat().st_mtime)
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    return content, latest_file.name

def extract_sections(content):
    """Extract different sections from the markdown content"""
    sections = {
        'header': '',
        'market_overview': '',
        'sector_analysis': '',
        'technical_analysis': '',
        'market_news': '',
        'investment_advice': '',
        'disclaimer': ''
    }
    
    # Extract header (report date and info)
    header_match = re.search(r'# 每日市场分析报告.*?(?=\n##|\Z)', content, re.DOTALL)
    if header_match:
        sections['header'] = header_match.group(0)
    
    # Extract market overview
    overview_match = re.search(r'## 📊 市场概览.*?(?=\n##|\Z)', content, re.DOTALL)
    if overview_match:
        sections['market_overview'] = overview_match.group(0)
    
    # Extract sector analysis
    sector_match = re.search(r'## 🔍 板块热点分析.*?(?=\n##|\Z)', content, re.DOTALL)
    if sector_match:
        sections['sector_analysis'] = sector_match.group(0)
    
    # Extract technical analysis
    tech_match = re.search(r'## 📈 技术分析.*?(?=\n##|\Z)', content, re.DOTALL)
    if tech_match:
        sections['technical_analysis'] = tech_match.group(0)
    
    # Extract market news
    news_match = re.search(r'## 🌐 市场资讯摘要.*?(?=\n##|\Z)', content, re.DOTALL)
    if news_match:
        sections['market_news'] = news_match.group(0)
    
    # Extract investment advice
    advice_match = re.search(r'## 📋 投资建议.*?(?=\n##|\Z)', content, re.DOTALL)
    if advice_match:
        sections['investment_advice'] = advice_match.group(0)
    
    # Extract disclaimer
    disclaimer_match = re.search(r'## ⚠️ 数据说明.*?(?=\n---|\Z)', content, re.DOTALL)
    if disclaimer_match:
        sections['disclaimer'] = disclaimer_match.group(0)
    
    return sections

def convert_markdown_to_html(content):
    """Convert basic markdown to HTML"""
    # Convert headers
    content = re.sub(r'^# (.+)$', r'<h1>\1</h1>', content, flags=re.MULTILINE)
    content = re.sub(r'^## (.+)$', r'<h2>\1</h2>', content, flags=re.MULTILINE)
    content = re.sub(r'^### (.+)$', r'<h3>\1</h3>', content, flags=re.MULTILINE)
    
    # Convert bold text
    content = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', content)
    content = re.sub(r'\*(.+?)\*', r'<em>\1</em>', content)
    
    # Convert lists
    content = re.sub(r'^- (.+)$', r'<li>\1</li>', content, flags=re.MULTILINE)
    
    # Wrap consecutive list items in ul tags
    content = re.sub(r'(<li>.+?</li>\s*)+', r'<ul>\g<0></ul>', content, flags=re.DOTALL)
    
    # Convert paragraphs
    paragraphs = []
    for line in content.split('\n'):
        line = line.strip()
        if line and not line.startswith('<'):
            paragraphs.append(f'<p>{line}</p>')
        elif line:
            paragraphs.append(line)
    
    return '\n'.join(paragraphs)

def generate_complete_html(sections):
    """Generate complete HTML with all sections"""
    # Extract date from header
    date_match = re.search(r'报告日期[：:]\s*(.+?)\s*\*\*', sections['header'])
    report_date = date_match.group(1) if date_match else "2026年02月23日"
    
    html_template = f"""
<!DOCTYPE html>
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
            padding: 40px 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.8em;
            margin-bottom: 15px;
            font-weight: 700;
        }}
        
        .header .date {{
            font-size: 1.3em;
            opacity: 0.9;
            font-weight: 300;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .section {{
            margin-bottom: 50px;
            padding: 25px;
            background: #f8f9fa;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }}
        
        .section h2 {{
            color: #2c3e50;
            margin-bottom: 25px;
            padding-bottom: 12px;
            border-bottom: 3px solid #3498db;
            font-size: 1.8em;
            font-weight: 600;
        }}
        
        .section h3 {{
            color: #34495e;
            margin: 20px 0 15px 0;
            font-size: 1.4em;
            font-weight: 600;
        }}
        
        .section p {{
            margin-bottom: 15px;
            color: #2c3e50;
            font-size: 1.1em;
        }}
        
        .section ul {{
            margin: 15px 0 20px 20px;
            padding-left: 10px;
        }}
        
        .section li {{
            margin-bottom: 10px;
            color: #2c3e50;
            font-size: 1.1em;
        }}
        
        .market-data {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
            border-left: 4px solid #3498db;
        }}
        
        .positive {{
            color: #27ae60;
            font-weight: bold;
        }}
        
        .negative {{
            color: #e74c3c;
            font-weight: bold;
        }}
        
        .footer {{
            text-align: center;
            padding: 30px;
            color: #7f8c8d;
            font-size: 0.95em;
            border-top: 2px solid #ecf0f1;
            background: #f8f9fa;
            margin-top: 20px;
        }}
        
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 2.2em;
            }}
            
            .content {{
                padding: 25px;
            }}
            
            .section {{
                padding: 20px;
            }}
            
            .section h2 {{
                font-size: 1.5em;
            }}
            
            .section p, .section li {{
                font-size: 1em;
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
"""
    
    # Add each section if it exists
    section_order = [
        ('market_overview', '📊 市场概览'),
        ('sector_analysis', '🔍 板块热点分析'),
        ('technical_analysis', '📈 技术分析'),
        ('market_news', '🌐 市场资讯摘要'),
        ('investment_advice', '📋 投资建议'),
        ('disclaimer', '⚠️ 数据说明')
    ]
    
    for section_key, section_title in section_order:
        if sections[section_key].strip():
            section_content = convert_markdown_to_html(sections[section_key])
            # Remove the original header since we're using our own
            section_content = re.sub(r'<h2>.*?</h2>', '', section_content, count=1)
            html_template += f'''
            <div class="section">
                <h2>{section_title}</h2>
                {section_content}
            </div>
'''
    
    html_template += """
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
    """Main function to generate complete HTML report"""
    try:
        print("Reading latest daily market report...")
        content, filename = read_market_report()
        print(f"Processing report: {filename}")
        
        # Extract sections
        sections = extract_sections(content)
        
        # Generate HTML
        html_content = generate_complete_html(sections)
        
        # Save HTML file
        output_dir = Path.cwd() / "html_reports"
        output_dir.mkdir(exist_ok=True)
        
        # Extract date from filename
        date_match = re.search(r'daily-market-report-(\d{4}-\d{2}-\d{2})', filename)
        if date_match:
            html_filename = f"daily-market-report-{date_match.group(1)}.html"
        else:
            html_filename = "daily-market-report-complete.html"
        
        html_path = output_dir / html_filename
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Complete HTML report generated successfully: {html_path}")
        return str(html_path)
        
    except Exception as e:
        print(f"❌ Error generating complete HTML report: {e}")
        return None

if __name__ == "__main__":
    main()