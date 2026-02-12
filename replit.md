# Cyberthreat Analysis Dashboard

## Overview
An interactive web dashboard that fetches live vulnerability data from the NIST National Vulnerability Database (NVD) API 2.0 and performs comprehensive analysis of cyberthreats, their severity factors, affected industries, and geographic origins.

## Project Architecture
- **Backend**: Python Flask (app.py) - Handles NVD API data fetching, processing, and analysis
- **Frontend**: HTML/CSS/JS with Plotly.js charts (templates/index.html, static/style.css)
- **Data Source**: NVD API 2.0 (https://services.nvd.nist.gov/rest/json/cves/2.0)

## Key Features
- Fetches recent CVEs (last 120 days) from NVD API
- Severity distribution analysis (CRITICAL/HIGH/MEDIUM/LOW)
- Industry classification via keyword matching in CVE descriptions
- Geographic mapping via vendor-to-country lookup
- CVSS severity factor analysis (attack vector, complexity, privileges, impact metrics)
- Top critical vulnerability listing with links to NVD
- Interactive charts using Plotly.js

## Running
- Workflow "Start application" runs `python app.py` on port 5000
- User clicks "Load NVD Data" button to fetch and analyze data

## Recent Changes
- Feb 12, 2026: Initial build of cyberthreat analysis dashboard
