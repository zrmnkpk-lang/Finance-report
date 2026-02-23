#!/usr/bin/env python3
"""
Enhanced Daily Market Report HTML Generator
Converts complete daily market report markdown files to professional HTML format
with full content including technical analysis, market interpretation, and outlook.
"""

import re
import json
from datetime import datetime
from pathlib import Path

def extract_complete_market_data(md_content):
    """Extract comprehensive market data from complete markdown report"""
    data = {
        'report_date': '',
        'trading_dates': {'ashare': '', 'us': ''},
        'market_overview': {'ashare': {}, 'us': {}},
        'technical_analysis': {'ashare': '', 'us': ''},
        'market_interpretation': {'ashare': '', 'us': ''},
        'sector_analysis': {'ashare': '', 'us': ''},
        'outlook': {'ashare': '', 'us': ''},
        'risk_warnings': [],
        'data_sources': ''
    }
    
    # Extract report date
    date_match = re.search(r'报告日期[：:]\s*(\d{4}年\d{1,2}月\d{1,2}日)', md_content)
    if date_match:
        data['report_date'] = date_match.group(1)
    
    # Extract trading dates
    trading_match = re.search(r'实际交易日期[：:]\s*(\d{4}年\d{1,2}月\d{1,2}日).*?(\d{4}年\d{1,2}月\d{1,2}日)', md_content)
    if trading_match:
        data['trading_dates']['ashare'] = trading_match.group(1)
        data['trading_dates']['us'] = trading_match.group(2)
    
    # Extract A-share market overview
    ashare_overview = re.search(r'### A股市场表现.*?(- \*\*上证指数\*\*:\s*([^\n]+).*?- \*\*深证成指\*\*:\s*([^\n]+))', md_content, re.DOTALL)
    if ashare_overview:
        shanghai = ashare_overview.group(2).strip()
        shenzhen = ashare_overview.group(3).strip()
        data['market_overview']['ashare'] = {
            'shanghai': shanghai,
            'shenzhen': shenzhen
        }
    
    # Extract US market overview
    us_overview = re.search(r'### 美股市场表现.*?(- \*\*SPY.*?\n- \*\*DIA.*?\n- \*\*QQQ.*?)(?:\n\n|\Z)', md_content, re.DOTALL)
    if us_overview:
        us_lines = us_overview.group(1).strip().split('\n')
        us_data = {}
        for line in us_lines:
            if '**SPY' in line:
                spy_match = re.search(r'\*\*SPY.*?:\s*\$?([^\s]+)\s*\(([^)]+)\)', line)
                if spy_match:
                    us_data['spy'] = f"${spy_match.group(1)} ({spy_match.group(2)})"
            elif '**DIA' in line:
                dia_match = re.search(r'\*\*DIA.*?:\s*\$?([^\s]+)\s*\(([^)]+)\)', line)
                if dia_match:
                    us_data['dia'] = f"${dia_match.group(1)} ({dia_match.group(2)})"
            elif '**QQQ' in line:
                qqq_match = re.search(r'\*\*QQQ.*?:\s*\$?([^\s]+)\s*\(([^)]+)\)', line)
                if qqq_match:
                    us_data['qqq'] = f"${qqq_match.group(1)} ({qqq_match.group(2)})"
        data['market_overview']['us'] = us_data
    
    # Extract technical analysis sections
    tech_ashare = re.search(r'### A股技术面.*?(.*?)(?:\n\n###|\Z)', md_content, re.DOTALL)
    if tech_ashare:
        data['technical_analysis']['ashare'] = tech_ashare.group(1).strip()
    
    tech_us = re.search(r'### 美股技术面.*?(.*?)(?:\n\n##|\Z)', md_content, re.DOTALL)
    if tech_us:
        data['technical_analysis']['us'] = tech_us.group(1).strip()
    
    # Extract market interpretation
    interp_ashare = re.search(r'### A股市场.*?(.*?)(?:\n\n### 美股市场|\Z)', md_content, re.DOTALL)
    if interp_ashare:
        data['market_interpretation']['ashare'] = interp_ashare.group(1).strip()
    
    interp_us = re.search(r'### 美股市场.*?(.*?)(?:\n\n## 板块热点分析|\Z)', md_content, re.DOTALL)
    if interp_us:
        data['market_interpretation']['us'] = interp_us.group(1).strip()
    
    # Extract sector analysis
    sector_ashare = re.search(r'### A股板块.*?(.*?)(?:\n\n### 美股板块|\Z)', md_content, re.DOTALL)
    if sector_ashare:
        data['sector_analysis']['ashare'] = sector_ashare.group(1).strip()
    
    sector_us = re.search(r'### 美股板块.*?(.*?)(?:\n\n## 后市展望|\Z)', md_content, re.DOTALL)
    if sector_us:
        data['sector_analysis']['us'] = sector_us.group(1).strip()
    
    # Extract outlook
    outlook_ashare = re.search(r'### A股.*?(.*?)(?:\n\n### 美股|\Z)', md_content, re.DOTALL)
    if outlook_ashare:
        data['outlook']['ashare'] = outlook_ashare.group(1).strip()
    
    outlook_us = re.search(r'### 美股.*?(.*?)(?:\n\n## 风险提示|\Z)', md_content, re.DOTALL)
    if outlook_us:
        data['outlook']['us'] = outlook_us.group(1).strip()
    
    # Extract risk warnings
    risk_section = re.search(r'## 风险提示.*?(.*?)(?:\n\n---|\Z)', md_content, re.DOTALL)
    if risk_section:
        risk_lines = risk_section.group(1).strip().split('\n')
        for line in risk_lines:
            if line.strip().startswith('1.') or line.strip().startswith('2.') or line.strip().startswith('3.'):
                data['risk_warnings'].append(line.strip())
    
    # Extract data sources
    sources_match = re.search(r'\*本报告基于.*?(\*数据截止时间.*?)\*', md_content, re.DOTALL)
    if sources_match:
        data['data_sources'] = sources_match.group(1).strip()
    
    return data

def load_latest_complete_report():
    """Load the latest complete daily market report"""
    workspace_root = Path.cwd().parent if 'skills' in str(Path.cwd()) else Path.cwd()
    
    # Look for the most recent daily market report
    md_files = []
    for pattern in ["daily-market-report-*.md", "corrected_daily_market_report_*.md"]:
        md_files.extend(list(workspace_root.glob(pattern)))
    
    if not md_files:
        # Check current directory too
        md_files = list(Path.cwd().glob("daily-market-report-*.md"))
    
    if not md_files:
        raise FileNotFoundError("No daily market report files found")
    
    # Get the most recently modified file
    latest_file = max(md_files, key=lambda x: x.stat().st_mtime)
    return latest_file

def clean_text(text):
    """Clean and format text for HTML display"""
    if not text:
        return ""
    # Remove markdown bullet points and clean up
    text = re.sub(r'^[-*]\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    text = text.replace('\n', '<br>')
    return text.strip()

def generate_enhanced_html(data):
    """Generate comprehensive HTML report with all content sections"""
    # Format dates for display
    report_date_display = data['report_date'] if data['report_date'] else '2026年02月23日'
    
    # Market Overview Section
    market_overview_html = ""
    if data['market_overview']['ashare']:
        ashare = data['market_overview']['ashare']
        market_overview_html += f'''
        <div class="market-section">
            <h3>🇨🇳 A股市场表现</h3>
            <div class="market-cards">
                <div class="market-card">
                    <div class="card-title">上证指数</div>
                    <div class="card-value">{ashare.get('shanghai', 'N/A')}</div>
                </div>
                <div class="market-card">
                    <div class="card-title">深证成指</div>
                    <div class="card-value">{ashare.get('shenzhen', 'N/A')}</div>
                </div>
            </div>
        </div>
        '''
    
    if data['market_overview']['us']:
        us = data['market_overview']['us']
        market_overview_html += f'''
        <div class="market-section">
            <h3>🇺🇸 美股市场表现</h3>
            <div class="market-cards">
                <div class="market-card">
                    <div class="card-title">SPY (标普500)</div>
                    <div class="card-value">{us.get('spy', 'N/A')}</div>
                </div>
                <div class="market-card">
                    <div class="card-title">DIA (道琼斯)</div>
                    <div class="card-value">{us.get('dia', 'N/A')}</div>
                </div>
                <div class="market-card">
                    <div class="card-title">QQQ (纳斯达克100)</div>
                    <div class="card-value">{us.get('qqq', 'N/A')}</div>
                </div>
            </div>
        </div>
        '''
    
    # Technical Analysis Section
    technical_html = ""
    if data['technical_analysis']['ashare'] or data['technical_analysis']['us']:
        technical_html = '<div class="section"><h2>🔍 技术分析</h2>'
        if data['technical_analysis']['ashare']:
            technical_html += f'<div class="analysis-block"><h3>📈 A股技术面</h3><div class="analysis-content">{clean_text(data["technical_analysis"]["ashare"])}</div></div>'
        if data['technical_analysis']['us']:
            technical_html += f'<div class="analysis-block"><h3>📈 美股技术面</h3><div class="analysis-content">{clean_text(data["technical_analysis"]["us"])}</div></div>'
        technical_html += '</div>'
    
    # Market Interpretation Section
    interpretation_html = ""
    if data['market_interpretation']['ashare'] or data['market_interpretation']['us']:
        interpretation_html = '<div class="section"><h2>📊 市场解读</h2>'
        if data['market_interpretation']['ashare']:
            interpretation_html += f'<div class="analysis-block"><h3>🇨🇳 A股市场</h3><div class="analysis-content">{clean_text(data["market_interpretation"]["ashare"])}</div></div>'
        if data['market_interpretation']['us']:
            interpretation_html += f'<div class="analysis-block"><h3>🇺🇸 美股市场</h3><div class="analysis-content">{clean_text(data["market_interpretation"]["us"])}</div></div>'
        interpretation_html += '</div>'
    
    # Sector Analysis Section
    sector_html = ""
    if data['sector_analysis']['ashare'] or data['sector_analysis']['us']:
        sector_html = '<div class="section"><h2>🏢 板块热点分析</h2>'
        if data['sector_analysis']['ashare']:
            sector_html += f'<div class="analysis-block"><h3>🇨🇳 A股板块</h3><div class="analysis-content">{clean_text(data["sector_analysis"]["ashare"])}</div></div>'
        if data['sector_analysis']['us']:
            sector_html += f'<div class="analysis-block"><h3>🇺🇸 美股板块</h3><div class="analysis-content">{clean_text(data["sector_analysis"]["us"])}</div></div>'
        sector_html += '</div>'
    
    # Outlook Section
    outlook_html = ""
    if data['outlook']['ashare'] or data['outlook']['us']:
        outlook_html = '<div class="section"><h2>🔮 后市展望</h2>'
        if data['outlook']['ashare']:
            outlook_html += f'<div class="analysis-block"><h3>🇨🇳 A股</h3><div class="analysis-content">{clean_text(data["outlook"]["ashare"])}</div></div>'
        if data['outlook']['us']:
            outlook_html += f'<div class="analysis-block"><h3>🇺🇸 美股</h3><div class="analysis-content">{clean_text(data["outlook"]["us"])}</div></div>'
        outlook_html += '</div>'
    
    # Risk Warnings Section
    risk_html = ""
    if data['risk_warnings']:
        risk_items = ''.join([f'<li>{warning}</li>' for warning in data['risk_warnings']])
        risk_html = f'''
        <div class="section">
            <h2>⚠️ 风险提示</h2>
            <ul class="risk-list">
                {risk_items}
            </ul>
        </div>
        '''
    
    # Data Sources
    sources_html = ""
    if data['data_sources']:
        sources_html = f'<div class="data-sources">{clean_text(data["data_sources"])}</div>'
    
    # Complete HTML template
    html_template = f'''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>每日财经报告 - {report_date_display}</title>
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
            color: #333;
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
        }}
        
        .section h2 {{
            color: #2c3e50;
            margin-bottom: 25px;
            padding-bottom: 12px;
            border-bottom: 4px solid #3498db;
            font-size: 1.8em;
            font-weight: 600;
        }}
        
        .section h3 {{
            color: #34495e;
            margin: 25px 0 20px 0;
            padding-left: 15px;
            border-left: 5px solid #3498db;
            font-size: 1.4em;
            font-weight: 600;
        }}
        
        .market-section {{
            margin-bottom: 30px;
        }}
        
        .market-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .market-card {{
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s ease;
        }}
        
        .market-card:hover {{
            transform: translateY(-5px);
        }}
        
        .card-title {{
            font-size: 1.1em;
            color: #495057;
            margin-bottom: 15px;
            font-weight: 600;
        }}
        
        .card-value {{
            font-size: 1.4em;
            font-weight: 700;
            color: #2c3e50;
            font-family: 'Courier New', monospace;
        }}
        
        .positive {{
            color: #27ae60;
        }}
        
        .negative {{
            color: #e74c3c;
        }}
        
        .analysis-block {{
            background: #f8f9fa;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 25px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            border-left: 4px solid #3498db;
        }}
        
        .analysis-content {{
            line-height: 1.6;
            color: #495057;
            font-size: 1.1em;
        }}
        
        .analysis-content strong {{
            color: #2c3e50;
            font-weight: 600;
        }}
        
        .risk-list {{
            list-style: none;
            padding-left: 0;
        }}
        
        .risk-list li {{
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            font-weight: 500;
            color: #856404;
        }}
        
        .data-sources {{
            background: #e9ecef;
            padding: 20px;
            border-radius: 10px;
            margin-top: 30px;
            font-style: italic;
            color: #6c757d;
            line-height: 1.5;
        }}
        
        .footer {{
            text-align: center;
            padding: 30px;
            color: #6c757d;
            font-size: 0.95em;
            border-top: 2px solid #e9ecef;
            background: #f8f9fa;
        }}
        
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 2.2em;
            }}
            
            .content {{
                padding: 25px;
            }}
            
            .market-cards {{
                grid-template-columns: 1fr;
            }}
            
            .card-value {{
                font-size: 1.2em;
            }}
            
            .section h2 {{
                font-size: 1.6em;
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
            <div class="date">{report_date_display}</div>
        </div>
        
        <div class="content">
            <div class="section">
                <h2>📈 市场概览</h2>
                {market_overview_html}
            </div>
            
            {technical_html}
            {interpretation_html}
            {sector_html}
            {outlook_html}
            {risk_html}
            
            {sources_html}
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
        # Load the latest complete market report
        md_file = load_latest_complete_report()
        print(f"Reading complete report: {md_file.name}")
        
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Extract comprehensive data
        market_data = extract_complete_market_data(md_content)
        
        # Generate enhanced HTML
        html_content = generate_enhanced_html(market_data)
        
        # Save HTML file
        output_dir = Path.cwd() / "html_reports"
        output_dir.mkdir(exist_ok=True)
        
        # Use report date for filename, fallback to current date
        if market_data['report_date']:
            # Extract YYYY-MM-DD from Chinese date format
            date_match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', market_data['report_date'])
            if date_match:
                year, month, day = date_match.groups()
                filename = f"daily-market-report-{year}-{int(month):02d}-{int(day):02d}.html"
            else:
                filename = f"daily-market-report-enhanced-{datetime.now().strftime('%Y-%m-%d')}.html"
        else:
            filename = f"daily-market-report-enhanced-{datetime.now().strftime('%Y-%m-%d')}.html"
        
        html_path = output_dir / filename
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Enhanced HTML report generated successfully: {html_path}")
        return str(html_path)
        
    except Exception as e:
        print(f"❌ Error generating enhanced HTML report: {e}")
        return None

if __name__ == "__main__":
    main()