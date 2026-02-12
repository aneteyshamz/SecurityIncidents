# Cyberthreat Analysis Dashboard

## Overview
An interactive web dashboard that fetches live vulnerability data from the NIST National Vulnerability Database (NVD) API 2.0 and performs comprehensive analysis of cyberthreats, their severity factors, affected industries, and geographic origins. Includes an R Markdown report for formal documentation.

## Project Architecture
- **Backend**: Python Flask (app.py) - Handles NVD API data fetching, processing, and analysis
- **Frontend**: HTML/CSS/JS with Plotly.js charts (templates/index.html, static/style.css)
- **R Markdown Report**: cyberthreat_analysis.Rmd - Formal analysis report with ggplot2 visualizations
- **Data Source**: NVD API 2.0 (https://services.nvd.nist.gov/rest/json/cves/2.0)
- **Cached Data**: data/analysis.json - Saved analysis results used by R Markdown

## Key Features
- Fetches recent CVEs from NVD API using lastModStartDate/lastModEndDate
- Severity distribution analysis (CRITICAL/HIGH/MEDIUM/LOW)
- Industry classification via keyword matching in CVE descriptions
- Geographic mapping via vendor-to-country lookup
- CVSS severity factor analysis (attack vector, complexity, privileges, impact metrics)
- Top critical vulnerability listing with links to NVD
- Interactive charts using Plotly.js (dashboard) and ggplot2 (R report)
- R Markdown report viewable at /report

## Running
- Workflow "Start application" runs `python app.py` on port 5000
- User clicks "Load NVD Data" button to fetch and analyze data
- R Markdown report available at /report route
- To re-render R Markdown: `R -e "rmarkdown::render('cyberthreat_analysis.Rmd')"`

## Recent Changes
- Feb 12, 2026: Added R Markdown report (cyberthreat_analysis.Rmd) with ggplot2 charts
- Feb 12, 2026: Fixed NVD API date handling to use lastModStartDate with valid date ranges
- Feb 12, 2026: Initial build of cyberthreat analysis dashboard
