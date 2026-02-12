.libPaths(c(paste0(Sys.getenv("HOME"), "/R/library"), .libPaths()))

library(shiny)
library(shinydashboard)
library(plotly)
library(ggplot2)
library(DT)
library(dplyr)
library(scales)

source("R/helpers.R")

severity_colors <- c(
  "CRITICAL" = "#ef4444",
  "HIGH" = "#f97316",
  "MEDIUM" = "#eab308",
  "LOW" = "#22c55e",
  "UNKNOWN" = "#475569"
)

accent_palette <- c("#3b82f6", "#06b6d4", "#a855f7", "#f97316", "#22c55e",
                    "#ef4444", "#eab308", "#ec4899", "#8b5cf6", "#14b8a6")

theme_cyber <- function() {
  theme_minimal() +
    theme(
      plot.background = element_rect(fill = "#111827", color = NA),
      panel.background = element_rect(fill = "#111827", color = NA),
      panel.grid.major = element_line(color = "#1e293b", linewidth = 0.3),
      panel.grid.minor = element_blank(),
      text = element_text(color = "#e2e8f0", family = "sans"),
      plot.title = element_text(color = "#06b6d4", size = 14, face = "bold"),
      plot.subtitle = element_text(color = "#94a3b8", size = 10),
      axis.text = element_text(color = "#94a3b8", size = 9),
      axis.title = element_text(color = "#e2e8f0", size = 10),
      legend.background = element_rect(fill = "#111827", color = NA),
      legend.text = element_text(color = "#e2e8f0"),
      legend.title = element_text(color = "#e2e8f0")
    )
}

plot_ly_layout <- function(p) {
  p %>% layout(
    paper_bgcolor = "rgba(0,0,0,0)",
    plot_bgcolor = "rgba(0,0,0,0)",
    font = list(color = "#94a3b8", family = "Inter, sans-serif", size = 12),
    xaxis = list(gridcolor = "#1e293b", zerolinecolor = "#1e293b"),
    yaxis = list(gridcolor = "#1e293b", zerolinecolor = "#1e293b"),
    margin = list(l = 50, r = 20, t = 30, b = 50)
  ) %>% plotly::config(displayModeBar = FALSE)
}

make_feature_plot <- function(feat_df, title, subtitle_text, bar_color) {
  if (is.null(feat_df) || nrow(feat_df) == 0) return(NULL)

  feat_df <- feat_df %>% arrange(avg_score)
  feat_df$feature <- factor(feat_df$feature, levels = feat_df$feature)

  p <- plot_ly(feat_df, y = ~feature, x = ~avg_score, type = "bar",
               orientation = "h",
               marker = list(color = bar_color),
               text = ~paste0(avg_score, " (n=", format(count, big.mark = ","), ")"),
               textposition = "auto",
               textfont = list(color = "#e2e8f0", size = 11),
               hoverinfo = "text",
               hovertext = ~paste0(feature, ": ", avg_score, " avg CVSS (", count, " CVEs)")) %>%
    layout(
      title = list(text = paste0("<b>", title, "</b><br><sub>", subtitle_text, "</sub>"),
                   font = list(color = "#e2e8f0", size = 14)),
      paper_bgcolor = "rgba(0,0,0,0)",
      plot_bgcolor = "rgba(0,0,0,0)",
      font = list(color = "#94a3b8"),
      xaxis = list(range = c(0, 10), gridcolor = "#1e293b", zerolinecolor = "#1e293b",
                   title = "Avg CVSS Score"),
      yaxis = list(gridcolor = "#1e293b", title = ""),
      margin = list(l = 140, r = 20, t = 60, b = 40)
    ) %>% plotly::config(displayModeBar = FALSE)

  return(p)
}


ui <- dashboardPage(
  skin = "blue",
  dashboardHeader(title = "Cyberthreat Analysis"),
  dashboardSidebar(
    sidebarMenu(
      id = "tabs",
      menuItem("Dashboard", tabName = "dashboard", icon = icon("shield-alt")),
      menuItem("Industry Impact", tabName = "industry", icon = icon("industry")),
      menuItem("Geographic Impact", tabName = "geographic", icon = icon("globe")),
      menuItem("Severity Factors", tabName = "severity", icon = icon("chart-bar")),
      menuItem("Critical CVEs", tabName = "critical", icon = icon("exclamation-triangle")),
      menuItem("R Markdown Report", tabName = "report", icon = icon("file-alt"))
    ),
    tags$hr(style = "border-color: #1e293b;"),
    div(style = "padding: 10px 15px;",
        actionButton("fetch_btn", "Load NVD Data", icon = icon("download"),
                     class = "btn-primary btn-block"),
        tags$br(),
        actionButton("render_report", "Render R Report", icon = icon("file-code"),
                     class = "btn-success btn-block"),
        tags$br(),
        uiOutput("status_text")
    )
  ),
  dashboardBody(
    tags$head(
      includeCSS("www/style.css"),
      tags$link(href = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap",
                rel = "stylesheet")
    ),
    tabItems(
      tabItem(tabName = "dashboard",
              fluidRow(
                infoBoxOutput("total_box", width = 2),
                infoBoxOutput("critical_box", width = 2),
                infoBoxOutput("high_box", width = 2),
                infoBoxOutput("avg_box", width = 2),
                infoBoxOutput("kev_box", width = 2),
                infoBoxOutput("scored_box", width = 2)
              ),
              fluidRow(
                box(title = "Severity Distribution", width = 6, solidHeader = FALSE,
                    plotlyOutput("severity_chart", height = "350px")),
                box(title = "Vulnerability Timeline", width = 6, solidHeader = FALSE,
                    plotlyOutput("timeline_chart", height = "350px"))
              )
      ),
      tabItem(tabName = "industry",
              h3(class = "section-title", "Industry & Sector Impact"),
              fluidRow(
                box(title = "CVE Counts by Industry", width = 6, solidHeader = FALSE,
                    plotlyOutput("industry_chart", height = "400px")),
                box(title = "Average Severity by Industry", width = 6, solidHeader = FALSE,
                    plotlyOutput("industry_severity_chart", height = "400px"))
              )
      ),
      tabItem(tabName = "geographic",
              h3(class = "section-title", "Geographic & Vendor Impact"),
              fluidRow(
                box(title = "Vendor Country of Origin", width = 6, solidHeader = FALSE,
                    plotlyOutput("country_chart", height = "400px")),
                box(title = "Top Affected Vendors", width = 6, solidHeader = FALSE,
                    plotlyOutput("vendor_chart", height = "400px"))
              )
      ),
      tabItem(tabName = "severity",
              h3(class = "section-title", "What Drives Vulnerability Severity?"),
              p(style = "color: #94a3b8; margin-bottom: 15px;",
                "These charts show how each CVSS attack feature correlates with average severity score."),
              fluidRow(
                box(width = 6, solidHeader = FALSE,
                    plotlyOutput("av_chart", height = "280px")),
                box(width = 6, solidHeader = FALSE,
                    plotlyOutput("ac_chart", height = "280px"))
              ),
              fluidRow(
                box(width = 6, solidHeader = FALSE,
                    plotlyOutput("pr_chart", height = "280px")),
                box(width = 6, solidHeader = FALSE,
                    plotlyOutput("ui_chart", height = "280px"))
              ),
              fluidRow(
                box(width = 6, solidHeader = FALSE,
                    plotlyOutput("ci_chart", height = "280px")),
                box(width = 6, solidHeader = FALSE,
                    plotlyOutput("ii_chart", height = "280px"))
              ),
              fluidRow(
                box(width = 6, solidHeader = FALSE,
                    plotlyOutput("ai_chart", height = "280px")),
                box(width = 6, solidHeader = FALSE,
                    plotlyOutput("scope_chart", height = "280px"))
              )
      ),
      tabItem(tabName = "critical",
              h3(class = "section-title", "Top Critical Vulnerabilities"),
              box(width = 12, solidHeader = FALSE,
                  DT::dataTableOutput("cve_table"))
      ),
      tabItem(tabName = "report",
              h3(class = "section-title", "R Markdown Report"),
              p(style = "color: #94a3b8;",
                "Click 'Render R Report' in the sidebar to generate the report from current data."),
              uiOutput("report_frame")
      )
    )
  )
)


server <- function(input, output, session) {

  rv <- reactiveValues(
    vulns = NULL,
    analysis = NULL,
    df = NULL,
    status = "Click 'Load NVD Data' to begin",
    report_ready = file.exists("cyberthreat_analysis.html") || file.exists("www/cyberthreat_analysis.html")
  )

  observeEvent(input$fetch_btn, {
    rv$status <- "Fetching data from NVD..."
    shinyjs_disable <- function() {}

    withProgress(message = "Fetching NVD data...", value = 0, {
      progress_cb <- function(current, total) {
        setProgress(value = min(0.95, current / max(total, 1)),
                    detail = paste0(current, " CVEs loaded"))
      }

      tryCatch({
        vulns <- fetch_nvd_data(progress_callback = progress_cb)

        if (length(vulns) == 0) {
          rv$status <- "Error: Could not retrieve data from NVD."
          return()
        }

        setProgress(value = 0.96, detail = "Processing vulnerabilities...")
        rv$vulns <- vulns
        rv$df <- process_vulnerabilities(vulns)

        setProgress(value = 0.98, detail = "Building analysis...")
        rv$analysis <- build_analysis(rv$df)

        analysis_json <- jsonlite::toJSON(rv$analysis, auto_unbox = TRUE, pretty = TRUE)
        if (!dir.exists("data")) dir.create("data")
        writeLines(analysis_json, "data/analysis.json")

        rv$status <- paste0("Analysis complete - ", nrow(rv$df), " CVEs analyzed")
        setProgress(value = 1, detail = "Done!")
      }, error = function(e) {
        rv$status <- paste0("Error: ", e$message)
      })
    })
  })

  observeEvent(input$render_report, {
    if (is.null(rv$analysis)) {
      rv$status <- "Load NVD data first before rendering the report."
      return()
    }

    withProgress(message = "Rendering R Markdown report...", value = 0.5, {
      tryCatch({
        rmarkdown::render("cyberthreat_analysis.Rmd", output_dir = ".", quiet = TRUE)
        file.copy("cyberthreat_analysis.html", "www/cyberthreat_analysis.html", overwrite = TRUE)
        rv$report_ready <- TRUE
        rv$status <- "Report rendered successfully!"
        setProgress(value = 1, detail = "Done!")
      }, error = function(e) {
        rv$status <- paste0("Report error: ", e$message)
      })
    })
  })

  output$status_text <- renderUI({
    tags$p(style = "color: #94a3b8; font-size: 0.82rem;", rv$status)
  })

  output$total_box <- renderInfoBox({
    val <- if (!is.null(rv$analysis)) format(rv$analysis$summary$total_cves, big.mark = ",") else "---"
    infoBox("Total CVEs", val, icon = icon("database"), color = "aqua")
  })

  output$critical_box <- renderInfoBox({
    val <- if (!is.null(rv$analysis)) format(rv$analysis$summary$critical_count, big.mark = ",") else "---"
    infoBox("Critical", val, icon = icon("bolt"), color = "red")
  })

  output$high_box <- renderInfoBox({
    val <- if (!is.null(rv$analysis)) format(rv$analysis$summary$high_count, big.mark = ",") else "---"
    infoBox("High", val, icon = icon("exclamation-triangle"), color = "orange")
  })

  output$avg_box <- renderInfoBox({
    val <- if (!is.null(rv$analysis)) rv$analysis$summary$avg_cvss else "---"
    infoBox("Avg CVSS", val, icon = icon("chart-line"), color = "yellow")
  })

  output$kev_box <- renderInfoBox({
    val <- if (!is.null(rv$analysis)) rv$analysis$summary$kev_count else "---"
    infoBox("Exploited", val, icon = icon("skull-crossbones"), color = "purple")
  })

  output$scored_box <- renderInfoBox({
    val <- if (!is.null(rv$analysis)) format(rv$analysis$summary$scored_cves, big.mark = ",") else "---"
    infoBox("Scored", val, icon = icon("check-circle"), color = "green")
  })

  output$severity_chart <- renderPlotly({
    req(rv$analysis)
    sev <- rv$analysis$severity_distribution
    df <- data.frame(severity = names(sev), count = as.numeric(sev))
    clrs <- severity_colors[df$severity]
    clrs[is.na(clrs)] <- "#475569"

    plot_ly(df, labels = ~severity, values = ~count, type = "pie",
            marker = list(colors = clrs),
            textinfo = "label+percent",
            textfont = list(color = "#e2e8f0", size = 13),
            hole = 0.45) %>%
      layout(paper_bgcolor = "rgba(0,0,0,0)", plot_bgcolor = "rgba(0,0,0,0)",
             font = list(color = "#94a3b8"), showlegend = FALSE,
             margin = list(l = 20, r = 20, t = 10, b = 10)) %>%
      plotly::config(displayModeBar = FALSE)
  })

  output$timeline_chart <- renderPlotly({
    req(rv$analysis)
    tl <- rv$analysis$timeline

    plot_ly(tl, x = ~published, y = ~n, type = "scatter", mode = "lines",
            fill = "tozeroy", fillcolor = "rgba(59,130,246,0.15)",
            line = list(color = "#3b82f6", width = 2)) %>%
      plot_ly_layout() %>%
      layout(xaxis = list(title = "Date"), yaxis = list(title = "CVEs Published"))
  })

  output$industry_chart <- renderPlotly({
    req(rv$analysis)
    ind <- rv$analysis$industry_counts
    df <- data.frame(industry = names(ind), count = as.numeric(ind))
    df <- df[order(df$count), ]
    df$industry <- factor(df$industry, levels = df$industry)

    plot_ly(df, y = ~industry, x = ~count, type = "bar", orientation = "h",
            marker = list(color = "#06b6d4"),
            text = ~format(count, big.mark = ","), textposition = "auto",
            textfont = list(color = "#e2e8f0", size = 11)) %>%
      plot_ly_layout() %>%
      layout(margin = list(l = 160, r = 20, t = 10, b = 40),
             yaxis = list(title = ""), xaxis = list(title = "Number of CVEs"))
  })

  output$industry_severity_chart <- renderPlotly({
    req(rv$analysis)
    ind_sev <- rv$analysis$industry_avg_severity
    ind_sev <- ind_sev[order(ind_sev$avg_score), ]
    ind_sev$industry <- factor(ind_sev$industry, levels = ind_sev$industry)
    ind_sev$color <- ifelse(ind_sev$avg_score >= 8, "#ef4444",
                            ifelse(ind_sev$avg_score >= 6.5, "#f97316",
                                   ifelse(ind_sev$avg_score >= 4, "#eab308", "#22c55e")))

    plot_ly(ind_sev, y = ~industry, x = ~avg_score, type = "bar", orientation = "h",
            marker = list(color = ~color),
            text = ~sprintf("%.1f", avg_score), textposition = "auto",
            textfont = list(color = "#e2e8f0", size = 11)) %>%
      plot_ly_layout() %>%
      layout(margin = list(l = 160, r = 20, t = 10, b = 40),
             xaxis = list(range = c(0, 10), title = "Avg CVSS Score"),
             yaxis = list(title = ""))
  })

  output$country_chart <- renderPlotly({
    req(rv$analysis)
    cty <- rv$analysis$country_counts
    df <- data.frame(country = names(cty), count = as.numeric(cty))
    df <- head(df[order(-df$count), ], 10)

    plot_ly(df, labels = ~country, values = ~count, type = "pie",
            marker = list(colors = accent_palette[1:nrow(df)]),
            textinfo = "label+percent",
            textfont = list(color = "#e2e8f0", size = 11),
            hole = 0.4) %>%
      layout(paper_bgcolor = "rgba(0,0,0,0)", plot_bgcolor = "rgba(0,0,0,0)",
             font = list(color = "#94a3b8"), showlegend = FALSE,
             margin = list(l = 10, r = 10, t = 10, b = 10)) %>%
      plotly::config(displayModeBar = FALSE)
  })

  output$vendor_chart <- renderPlotly({
    req(rv$analysis)
    vnd <- rv$analysis$top_vendors
    df <- data.frame(vendor = names(vnd), count = as.numeric(vnd))
    df <- head(df[order(-df$count), ], 15)
    df <- df[order(df$count), ]
    df$vendor <- factor(df$vendor, levels = df$vendor)

    plot_ly(df, y = ~vendor, x = ~count, type = "bar", orientation = "h",
            marker = list(color = "#a855f7"),
            text = ~format(count, big.mark = ","), textposition = "auto",
            textfont = list(color = "#e2e8f0", size = 11)) %>%
      plot_ly_layout() %>%
      layout(margin = list(l = 140, r = 20, t = 10, b = 40),
             yaxis = list(title = ""), xaxis = list(title = "Number of CVEs"))
  })

  output$av_chart <- renderPlotly({
    req(rv$analysis)
    make_feature_plot(rv$analysis$attack_vector_impact, "Attack Vector",
                     "How the vulnerability is exploited", "#ef4444")
  })

  output$ac_chart <- renderPlotly({
    req(rv$analysis)
    make_feature_plot(rv$analysis$attack_complexity_impact, "Attack Complexity",
                     "Difficulty level to exploit", "#f97316")
  })

  output$pr_chart <- renderPlotly({
    req(rv$analysis)
    make_feature_plot(rv$analysis$privileges_required_impact, "Privileges Required",
                     "Access level needed", "#eab308")
  })

  output$ui_chart <- renderPlotly({
    req(rv$analysis)
    make_feature_plot(rv$analysis$user_interaction_impact, "User Interaction",
                     "Whether victim participation is needed", "#22c55e")
  })

  output$ci_chart <- renderPlotly({
    req(rv$analysis)
    make_feature_plot(rv$analysis$confidentiality_impact, "Confidentiality Impact",
                     "Data exposure risk", "#3b82f6")
  })

  output$ii_chart <- renderPlotly({
    req(rv$analysis)
    make_feature_plot(rv$analysis$integrity_impact, "Integrity Impact",
                     "Data modification risk", "#a855f7")
  })

  output$ai_chart <- renderPlotly({
    req(rv$analysis)
    make_feature_plot(rv$analysis$availability_impact, "Availability Impact",
                     "Service disruption risk", "#06b6d4")
  })

  output$scope_chart <- renderPlotly({
    req(rv$analysis)
    make_feature_plot(rv$analysis$scope_impact, "Scope",
                     "Whether impact extends beyond vulnerable component", "#ec4899")
  })

  output$cve_table <- DT::renderDataTable({
    req(rv$analysis)
    crit <- rv$analysis$top_critical_cves
    if (is.null(crit) || nrow(crit) == 0) return(NULL)

    crit$link <- paste0('<a href="https://nvd.nist.gov/vuln/detail/', crit$cve_id,
                        '" target="_blank" style="color:#3b82f6;">', crit$cve_id, '</a>')
    crit$sev_badge <- paste0('<span class="badge-critical">', crit$severity, '</span>')
    crit$description <- substr(crit$description, 1, 150)

    display <- crit[, c("link", "cvss_score", "sev_badge", "attack_vector", "published", "description")]
    colnames(display) <- c("CVE ID", "Score", "Severity", "Attack Vector", "Published", "Description")

    DT::datatable(display, escape = FALSE, rownames = FALSE,
                  options = list(
                    pageLength = 10,
                    dom = 'tip',
                    initComplete = DT::JS("function(settings, json) {",
                                          "$(this.api().table().container()).css({'background-color': '#111827'});",
                                          "}")
                  ))
  })

  output$report_frame <- renderUI({
    if (rv$report_ready && file.exists("cyberthreat_analysis.html")) {
      tags$iframe(src = "reports/cyberthreat_analysis.html",
                  width = "100%", height = "800px",
                  style = "border: 1px solid #1e293b; border-radius: 12px;")
    } else {
      tags$div(style = "text-align: center; padding: 60px; color: #94a3b8;",
               tags$h3("Report Not Yet Generated"),
               tags$p("Load NVD data first, then click 'Render R Report' in the sidebar."))
    }
  })
}

addResourcePath("reports", normalizePath("."))

options(shiny.host = "0.0.0.0", shiny.port = 5000)
shinyApp(ui = ui, server = server)
