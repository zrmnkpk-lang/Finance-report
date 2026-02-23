# Daily Market Report HTML Generator

This skill converts daily market analysis reports from Markdown format to professional HTML web pages.

## Features

- **Automatic Conversion**: Converts existing daily market report markdown files to HTML
- **Responsive Design**: Mobile-friendly layout that works on all devices
- **Interactive Charts**: Embedded Chart.js visualizations for market data
- **Professional Styling**: Clean, modern design suitable for financial reporting
- **Flexible Triggering**: Can be run manually or scheduled via cron jobs
- **Data Integration**: Reads from existing market data JSON files for enhanced visualizations

## Usage

### Manual Generation
```bash
python -m daily-market-report-html.main --date 2026-02-23
```

### Automatic Generation (Scheduled)
The skill can be integrated with cron jobs to automatically generate HTML reports at specified times (e.g., daily at 10 PM).

### From OpenClaw
When triggered in OpenClaw, the skill will:
1. Look for the latest daily market report markdown file
2. Parse the market data and news content
3. Generate a professional HTML report
4. Save it to the `html_reports` directory
5. Return the file path for easy access

## Output Structure

```
html_reports/
├── 2026-02-23/
│   ├── daily_market_report_2026-02-23.html
│   └── assets/
│       ├── charts.js
│       └── styles.css
```

## Dependencies

- Python 3.8+
- markdown (for Markdown to HTML conversion)
- Jinja2 (for template rendering)
- json (for data parsing)

## Integration with Daily Market Report Skill

This skill is designed to work seamlessly with the existing `daily-market-report` skill:
1. The daily market report skill generates markdown and JSON files
2. This HTML generator skill reads those files and creates web-ready HTML versions
3. Both skills can be scheduled together for end-to-end automated reporting

## Customization

The HTML template can be customized by editing:
- `templates/report_template.html` - Main HTML structure
- `templates/styles.css` - Styling and colors
- `templates/charts.js` - Chart configurations and visualizations

## Example Trigger Phrases

- "Generate HTML report for today's market analysis"
- "Convert the daily market report to HTML"
- "Create a web version of the market report"
- "Show me the market report in HTML format"