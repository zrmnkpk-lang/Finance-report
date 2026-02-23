# Daily Market Report HTML Generator

## Description
Converts daily market analysis reports from Markdown to professional HTML format with interactive charts and responsive design. Integrates data from both fundamental news analysis and quantitative technical indicators.

## Features
- **Automatic Conversion**: Reads existing `daily-market-report-YYYY-MM-DD.md` files and converts to HTML
- **Interactive Charts**: Uses Chart.js for technical indicator visualization
- **Responsive Design**: Mobile-friendly layout that works on all devices
- **Dual Data Sources**: Combines fundamental market news with quantitative technical analysis
- **Scheduled Updates**: Can run automatically at 10 PM daily via cron job
- **On-demand Generation**: Can be triggered manually when requested

## Data Integration
- **Market Data**: A-share and US market indices from akshare and Finnhub
- **Technical Indicators**: RSI, MACD, volume ratios, and technical scores
- **News Analysis**: Chinese domestic news (East Money) and global news (Futu)
- **Sector Analysis**: Industry-specific performance and cycle information

## Output Format
- **HTML File**: `daily-market-report-YYYY-MM-DD.html` in the same directory as the markdown report
- **Assets**: Includes embedded CSS and JavaScript for standalone functionality
- **Charts**: Interactive technical indicator charts using Chart.js

## Usage Scenarios
- **Automatic Daily Update**: Runs at 10 PM to generate HTML version of the day's report
- **Manual Request**: User can request "generate HTML report" or "create web version"
- **Web Deployment**: Generated HTML files can be deployed to any static hosting service

## Dependencies
- **Python**: For data processing and template rendering
- **Chart.js**: For interactive charting (CDN hosted)
- **Bootstrap**: For responsive design (CDN hosted)

## Example Trigger Phrases
- "生成今日财经报告的网页版"
- "create HTML version of today's market report"
- "convert daily report to web format"
- "generate web dashboard for market analysis"

## Deployment Ready
Generated HTML files are completely self-contained and can be:
- Hosted on Vercel, Netlify, GitHub Pages, or any static hosting
- Shared directly as files
- Integrated into existing websites