# Cyberthreat Analysis Dashboard

## Overview
An interactive R Shiny web dashboard that fetches live vulnerability data from the NIST National Vulnerability Database (NVD) API 2.0 and performs comprehensive analysis of cyberthreats, their severity factors, affected industries, and geographic origins. Includes an R Markdown report for formal documentation.

## Project Architecture
- **Framework**: R Shiny with shinydashboard layout
- **Main App**: app.R - Shiny UI/server with plotly interactive charts
- **Helpers**: R/helpers.R - NVD API fetching, data processing, analysis functions
- **Styling**: www/style.css - Dark cybersecurity theme (loaded via includeCSS)
- **R Markdown Report**: cyberthreat_analysis.Rmd - Formal analysis report with ggplot2 visualizations
- **Data Source**: NVD API 2.0 (https://services.nvd.nist.gov/rest/json/cves/2.0)
- **Cached Data**: data/analysis.json - Saved analysis results used by R Markdown

## Key Features
- Fetches recent CVEs from NVD API using lastModStartDate/lastModEndDate with rate limiting (6.5s between requests)
- Severity distribution analysis (CRITICAL/HIGH/MEDIUM/LOW) with donut chart
- Industry classification via keyword matching in CVE descriptions
- Geographic mapping via vendor-to-country lookup
- CVSS severity factor analysis (attack vector, complexity, privileges, impact metrics)
- Top critical vulnerability listing with links to NVD
- Interactive charts using plotly (dashboard) and ggplot2 (R report)
- Dark cybersecurity-themed UI with Inter font

## Tabs
1. Dashboard - Overview with info boxes, severity distribution pie, timeline
2. Data Capture - API configuration, fetch activity log, raw sample data, JSON structure preview
3. Data Cleansing - Processing pipeline steps, data quality metrics, cleaned data preview
4. Industry Impact - CVE counts and avg severity by industry
5. Geographic Impact - Vendor country of origin, top vendors
6. Severity Factors - 8 CVSS feature impact charts (attack vector, complexity, etc.)
7. Critical CVEs - DataTable of top critical vulnerabilities with NVD links
8. R Markdown Report - Rendered HTML report in iframe

## Running
- Workflow "Start application" runs `Rscript app.R` on port 5000
- User clicks "Load NVD Data" button to fetch and analyze data
- R Markdown report rendered via "Render R Report" button, output to www/cyberthreat_analysis.html

## Technical Notes
- R packages installed to ~/R/library; .libPaths() set in both app.R and R/helpers.R
- System packages: rPackages.curl, rPackages.openssl, pkg-config (via nix)
- NVD API date ranges target 2024-2025 data with multiple fallback ranges
- CSS embedded via includeCSS("www/style.css") to avoid Shiny static file serving issues

## Milestone Reports
- **milestone_1_report.Rmd**: Academic Milestone 1 report following rubric template
- Includes: Business Problem, Research Question, Dataset Description, Variable Table, Summary Stats, Sample Data, Reasoning/Hypothesis, References
- Renders to www/milestone_1_report.html
- Uses cached data from data/analysis.json for live stats

- **milestone_2_report.Rmd**: Academic Milestone 2 report (EDA & ML Methods)
- Includes: Introduction/Background, Research Question (with IV/DV/ML methods), Dataset Description (16-variable table), Data Preparation (null checks, feature encoding), Descriptive Statistics, Univariate Analysis (6 charts: severity bar, industry pie, attack vector donut, country bar, complexity count, privileges treemap), Bivariate Analysis (6 charts: vector vs score, severity box plot, industry vs score, country vs score, impact dimensions facet, user interaction vs score), Multivariate Analysis (pair plots, correlation heatmap), Data Understanding observations, ML Algorithms (Random Forest, SVM, Decision Tree, Logistic Regression, XGBoost), Evaluation Metrics (Accuracy, Precision, Recall, F1, AUC-ROC, Confusion Matrix), References
- Renders to www/milestone_2_report.html
- Accessible via "Milestone 2 Report" tab in dashboard

- **milestone_3_report.Rmd**: Academic Milestone 3 report (Initial ML Model)
- Includes: Analysis Approach (revised research question, feature engineering with ordinal encoding, model selection rationale), Train/Test Split (80/20), Decision Tree (CART with pruning/cp tuning), Random Forest (300 trees, mtry tuning, feature importance, OOB convergence), SVM (radial kernel, cost/gamma grid search), Performance Metrics (accuracy, macro precision/recall/F1), Confusion Matrices (3-panel), Per-Class Metrics (faceted bar), Accuracy Comparison, Evaluation of Results (reasonableness, missing elements, error sources), Next Steps (XGBoost, SMOTE, 10-fold CV, ROC/AUC), References
- Renders to www/milestone_3_report.html, .docx, .pdf
- Accessible via "Milestone 3 Report" tab in dashboard

- **milestone_4_report.Rmd**: Academic Milestone 4 report (Model Revision & Evaluation)
- Includes: Final Research Question (evolution table across milestones), Model Revision (revision summary table, 4 models: DT/RF/SVM/Logistic Regression), Final Results (accuracy comparison, confusion matrix, per-class metrics), Analysis of Model (feature importance Gini + accuracy, LOFO sensitivity, permutation sensitivity, 5-fold stratified CV, ROC curves with AUC, model diagnostics table, OOB convergence), Full Analysis & Initial Conclusion (data insights, model justification, limitations), References
- Renders to www/milestone_4_report.html, .docx, .pdf
- Accessible via "Milestone 4 Report" tab in dashboard

- **final_report.Rmd**: Final project report (comprehensive synthesis)
- Includes: Title Page, Abstract (300 words), Table of Contents, Introduction (with research question evolution), EDA/Data Appraisal (severity distribution, bivariate analysis, data preparation), ML Techniques (4 algorithms with tuning details, encoding scheme), Initial Evaluation (accuracy comparison, confusion matrices, per-class metrics, LOFO + permutation sensitivity, 5-fold CV), Final Model (Random Forest architecture, feature importance, selection justification), Final Results (ROC curves with AUC, final confusion matrix, model verdict table), Limitations (8 items: data, methodological, practical), Conclusion (5 key findings, future work), References (12 sources), Appendix (source code listing)
- Renders to www/final_report.html, .docx, .pdf
- Accessible via "Final Report" tab in dashboard

- **final_presentation.pptx**: Final data-exploratory PowerPoint presentation (28 slides, 16:9)
- Sections: Title (with shield medallion + tagline pills), Pipeline Overview (5-phase visual flow with arrows), (1) Intro & Background, (2) Research Questions, (3) Phase 1 Data Capture, (4) Phase 2 Data Cleansing, (5) Phase 3 Data Preparation, (6) Phase 4 Data Analysis, (7) Phase 5 Presentation & Visualization (5 native editable pptx charts), (8) Conclusion (RQs answered, future analysis, learning reflection), Thank You
- Each section has a richly graphical divider slide: large translucent section numeral, decorative dot grid, circular icon badge with thematic glyph (◆ ? ↓ ✦ ⚙ ∑ ▦ ✓), color accent dots, vertical accent band
- Title and Thank You slides feature dot-grid texture, corner accent bars, shield medallion, and pill-style tag badges
- Dark cybersecurity theme matching dashboard; native editable pptx charts (not images)
- Built via scripts/generate_presentation.py (python-pptx); pulls live stats from data/analysis.json
- Model metrics sourced from final_report.Rmd test-set results to ensure consistency
- Output: www/final_presentation.pptx

## Recent Changes
- Apr 16, 2026: Created final PowerPoint presentation (27 slides) covering Intro, RQs, all 5 project phases, and Conclusion; built with python-pptx using live NVD statistics from data/analysis.json; includes 5 native editable charts; generator at scripts/generate_presentation.py
- Mar 30, 2026: Created final project report (final_report.Rmd) — comprehensive synthesis of all milestones into a cohesive academic report with all required sections; added dashboard tab; renders to HTML/Word/PDF
- Mar 29, 2026: Created Milestone 4 report (milestone_4_report.Rmd) with: Final Research Question evolution, Model Revision (4 models: DT/RF/SVM/Logistic Regression), sensitivity analysis (LOFO + permutation), 5-fold cross-validation, ROC curves with AUC, model diagnostics, initial conclusion; added dashboard tab; renders to HTML/Word/PDF
- Mar 29, 2026: Created Milestone 3 report (milestone_3_report.Rmd) with: Analysis Approach (revised research question, feature engineering, model selection rationale), Decision Tree/Random Forest/SVM models with tuning, confusion matrices, per-class metrics, accuracy comparison; added dashboard tab; renders to HTML/Word/PDF
- Mar 29, 2026: Fixed all remaining hard-coded dark colors in milestone_2_report.Rmd for adaptive Word/PDF rendering; installed texliveMedium via Nix for PDF support; set highlight:null to avoid framed.sty dependency; verified all three output formats (HTML/Word/PDF) render successfully
- Mar 29, 2026: Created Milestone 2 report (milestone_2_report.Rmd) with full EDA (univariate/bivariate/multivariate), correlation heatmap, ML methods, evaluation metrics; added dashboard tab
- Mar 25, 2026: Added Stage 3 (Data Preparation) to cyberthreat_analysis.Rmd with: 5-step overview table, box plots (overall CVSS, by severity, by attack vector) with IQR outlier detection, feature engineering (10 new features), categorical encoding table + live demo, Min-Max feature scaling demo, train/test split (80/20) with class balance check; re-rendered to www/cyberthreat_analysis.html


- Feb 26, 2026: Created Milestone 1 academic report (milestone_1_report.Rmd) with research question, dataset description, variable table, summary stats, hypothesis
- Feb 19, 2026: Added live R code demos with head() to all 6 data cleansing steps in R Markdown report
- Feb 19, 2026: Added live API fetch and cached data loading code examples to Data Capture in R Markdown
- Feb 19, 2026: Restructured Data Cleansing into 6 steps: Profiling, Simplifying, Missing Values, Data Types, Outliers, Validation
- Feb 19, 2026: Fixed JSON code block rendering error in R Markdown
- Feb 12, 2026: Added Data Capture tab with API config, fetch log, raw sample table, JSON preview
- Feb 12, 2026: Added Data Cleansing tab with pipeline steps, quality metrics, cleaned data preview
- Feb 12, 2026: Added fetch logging to helpers.R via reactive fetch_log parameter
- Feb 12, 2026: Fixed CSS loading by switching to includeCSS for dark theme
- Feb 12, 2026: Converted entire project from Python Flask to R Shiny
- Feb 12, 2026: Built R Shiny dashboard with shinydashboard, plotly, DT
- Feb 12, 2026: Created R/helpers.R with NVD API fetching and data processing
- Feb 12, 2026: Initial build of cyberthreat analysis dashboard
