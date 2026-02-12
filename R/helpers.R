.libPaths(c(paste0(Sys.getenv("HOME"), "/R/library"), .libPaths()))

library(jsonlite)
library(httr)
library(dplyr)
library(tidyr)

if (!exists("%||%")) {
  `%||%` <- function(x, y) if (is.null(x)) y else x
}

NVD_API_URL <- "https://services.nvd.nist.gov/rest/json/cves/2.0"

INDUSTRY_KEYWORDS <- list(
  "Healthcare" = c("medical", "health", "hospital", "patient", "clinical", "pharma", "dicom", "hl7", "epic", "cerner"),
  "Finance" = c("bank", "financial", "payment", "trading", "credit", "debit", "swift", "atm", "pos", "fintech"),
  "Energy" = c("scada", "ics", "power", "energy", "grid", "oil", "gas", "utility", "smart meter", "turbine"),
  "Government" = c("government", "federal", "military", "defense", "civic", "election", "voting", "agency"),
  "Telecommunications" = c("telecom", "5g", "lte", "cellular", "voip", "sip", "carrier", "mobile network"),
  "Manufacturing" = c("industrial", "plc", "manufacturing", "factory", "automation", "robotics", "cnc"),
  "Retail" = c("retail", "e-commerce", "ecommerce", "shopping", "merchant", "point of sale", "inventory"),
  "Education" = c("university", "school", "education", "academic", "student", "learning", "lms"),
  "Technology" = c("cloud", "saas", "software", "web application", "browser", "api", "server", "database", "linux", "windows"),
  "Transportation" = c("automotive", "vehicle", "aviation", "railway", "shipping", "logistics", "fleet")
)

VENDOR_COUNTRY_MAP <- list(
  "microsoft" = "United States", "google" = "United States", "apple" = "United States",
  "adobe" = "United States", "cisco" = "United States", "oracle" = "United States",
  "ibm" = "United States", "vmware" = "United States", "fortinet" = "United States",
  "paloaltonetworks" = "United States", "juniper" = "United States",
  "qualcomm" = "United States", "intel" = "United States", "amd" = "United States",
  "dell" = "United States", "hp" = "United States", "broadcom" = "United States",
  "mozilla" = "United States", "jenkins" = "United States", "apache" = "United States",
  "linux" = "Global (Open Source)", "debian" = "Global (Open Source)",
  "fedoraproject" = "Global (Open Source)", "redhat" = "United States",
  "canonical" = "United Kingdom", "ubuntu" = "United Kingdom",
  "samsung" = "South Korea", "lg" = "South Korea",
  "huawei" = "China", "lenovo" = "China", "zte" = "China", "tencent" = "China",
  "alibaba" = "China", "baidu" = "China", "xiaomi" = "China", "oppo" = "China",
  "siemens" = "Germany", "sap" = "Germany", "bosch" = "Germany",
  "schneider_electric" = "France", "thales" = "France", "dassault" = "France",
  "sony" = "Japan", "panasonic" = "Japan", "fujitsu" = "Japan", "nec" = "Japan",
  "toyota" = "Japan", "hitachi" = "Japan", "toshiba" = "Japan",
  "ericsson" = "Sweden", "nokia" = "Finland",
  "kaspersky" = "Russia",
  "trendmicro" = "Japan", "asus" = "Taiwan", "dlink" = "Taiwan", "zyxel" = "Taiwan",
  "netgear" = "United States", "tp-link" = "China",
  "wordpress" = "United States", "drupal" = "Global (Open Source)",
  "nextcloud" = "Germany", "gitlab" = "United States",
  "elastic" = "Netherlands", "grafana" = "United States"
)

paginate_nvd <- function(params, max_records = 6000, progress_callback = NULL) {
  all_vulns <- list()

  resp <- GET(NVD_API_URL, query = params, timeout(60))
  if (status_code(resp) != 200) return(list())

  data <- content(resp, as = "parsed", simplifyVector = FALSE)
  total_results <- data$totalResults %||% 0
  all_vulns <- c(all_vulns, data$vulnerabilities %||% list())

  if (!is.null(progress_callback)) {
    progress_callback(length(all_vulns), total_results)
  }

  while (length(all_vulns) < total_results && length(all_vulns) < max_records) {
    Sys.sleep(6.5)
    params$startIndex <- length(all_vulns)
    resp <- GET(NVD_API_URL, query = params, timeout(60))
    if (status_code(resp) != 200) break

    data <- content(resp, as = "parsed", simplifyVector = FALSE)
    new_vulns <- data$vulnerabilities %||% list()
    if (length(new_vulns) == 0) break

    all_vulns <- c(all_vulns, new_vulns)

    if (!is.null(progress_callback)) {
      progress_callback(length(all_vulns), total_results)
    }
  }

  return(all_vulns)
}

fetch_nvd_data <- function(progress_callback = NULL, fetch_log = NULL) {
  candidates <- list(
    list(start_key = "lastModStartDate", end_key = "lastModEndDate",
         sd = "2025-03-01T00:00:00.000", ed = "2025-04-03T23:59:59.999"),
    list(start_key = "lastModStartDate", end_key = "lastModEndDate",
         sd = "2025-01-01T00:00:00.000", ed = "2025-03-01T23:59:59.999"),
    list(start_key = "lastModStartDate", end_key = "lastModEndDate",
         sd = "2024-10-01T00:00:00.000", ed = "2025-01-01T23:59:59.999"),
    list(start_key = "lastModStartDate", end_key = "lastModEndDate",
         sd = "2024-07-01T00:00:00.000", ed = "2024-10-01T23:59:59.999")
  )

  all_vulns <- list()

  log_entry <- function(msg) {
    if (!is.null(fetch_log)) {
      current <- isolate(fetch_log())
      fetch_log(c(current, paste0("[", format(Sys.time(), "%H:%M:%S"), "] ", msg)))
    }
  }

  log_entry("Starting NVD API data fetch")
  log_entry(paste0("API Endpoint: ", NVD_API_URL))
  log_entry(paste0("Attempting ", length(candidates), " date ranges"))

  for (i in seq_along(candidates)) {
    candidate <- candidates[[i]]
    params <- list(
      resultsPerPage = 2000,
      startIndex = 0
    )
    params[[candidate$start_key]] <- candidate$sd
    params[[candidate$end_key]] <- candidate$ed

    log_entry(paste0("Request #", i, ": ", candidate$start_key, "=", candidate$sd,
                     " to ", candidate$end_key, "=", candidate$ed))

    tryCatch({
      vulns <- paginate_nvd(params, max_records = 6000 - length(all_vulns),
                            progress_callback = progress_callback)
      log_entry(paste0("  Response: ", length(vulns), " CVEs returned"))
      if (length(vulns) > 0) {
        all_vulns <- c(all_vulns, vulns)
        log_entry(paste0("  Running total: ", length(all_vulns), " CVEs"))
        if (length(all_vulns) >= 2000) {
          log_entry("  Reached 2000 CVE target, stopping fetch")
          break
        }
      }
    }, error = function(e) {
      log_entry(paste0("  Error: ", e$message))
      Sys.sleep(6.5)
    })
  }

  log_entry(paste0("Fetch complete: ", length(all_vulns), " total CVEs retrieved"))
  return(all_vulns)
}

build_raw_sample <- function(vulns, n = 5) {
  if (length(vulns) == 0) return(data.frame())
  sample_items <- vulns[1:min(n, length(vulns))]
  rows <- lapply(sample_items, function(item) {
    cve <- item$cve %||% list()
    desc <- ""
    for (d in (cve$descriptions %||% list())) {
      if ((d$lang %||% "") == "en") { desc <- d$value %||% ""; break }
    }
    metrics <- cve$metrics %||% list()
    has_v31 <- !is.null(metrics$cvssMetricV31)
    has_v30 <- !is.null(metrics$cvssMetricV30)
    has_v2 <- !is.null(metrics$cvssMetricV2)
    configs <- cve$configurations %||% list()
    cpe_count <- 0
    for (cfg in configs) {
      for (nd in (cfg$nodes %||% list())) {
        cpe_count <- cpe_count + length(nd$cpeMatch %||% list())
      }
    }
    data.frame(
      cve_id = cve$id %||% "N/A",
      published = substr(cve$published %||% "", 1, 10),
      last_modified = substr(cve$lastModified %||% "", 1, 10),
      source = cve$sourceIdentifier %||% "N/A",
      description_length = nchar(desc),
      has_cvss_v31 = has_v31,
      has_cvss_v30 = has_v30,
      has_cvss_v2 = has_v2,
      cpe_matches = cpe_count,
      description_preview = substr(desc, 1, 120),
      stringsAsFactors = FALSE
    )
  })
  do.call(rbind, rows)
}

classify_industry <- function(description) {
  desc_lower <- tolower(description)
  industries <- character(0)
  for (industry in names(INDUSTRY_KEYWORDS)) {
    for (kw in INDUSTRY_KEYWORDS[[industry]]) {
      if (grepl(kw, desc_lower, fixed = TRUE)) {
        industries <- c(industries, industry)
        break
      }
    }
  }
  if (length(industries) == 0) industries <- "General/Cross-Industry"
  return(industries)
}

get_vendor_from_cve <- function(cve_data) {
  vendors <- character(0)
  configs <- cve_data$configurations %||% list()
  for (config in configs) {
    nodes <- config$nodes %||% list()
    for (node in nodes) {
      matches <- node$cpeMatch %||% list()
      for (m in matches) {
        criteria <- m$criteria %||% ""
        parts <- strsplit(criteria, ":")[[1]]
        if (length(parts) > 3) {
          vendors <- c(vendors, parts[4])
        }
      }
    }
  }
  if (length(vendors) == 0) {
    source_id <- cve_data$sourceIdentifier %||% ""
    if (grepl("@", source_id)) {
      domain <- strsplit(strsplit(source_id, "@")[[1]][2], "\\.")[[1]][1]
      vendors <- c(vendors, domain)
    }
  }
  return(unique(vendors))
}

get_country_from_vendors <- function(vendors) {
  countries <- character(0)
  vendor_keys <- names(VENDOR_COUNTRY_MAP)

  for (v in vendors) {
    v_lower <- tolower(gsub("[-_]", "", v))
    found <- FALSE
    for (vk in vendor_keys) {
      vk_clean <- gsub("[-_]", "", vk)
      if (grepl(vk_clean, v_lower, fixed = TRUE) || grepl(v_lower, vk_clean, fixed = TRUE)) {
        countries <- c(countries, VENDOR_COUNTRY_MAP[[vk]])
        found <- TRUE
        break
      }
    }
    if (!found) countries <- c(countries, "Other")
  }
  return(unique(countries))
}

extract_cvss <- function(metrics) {
  result <- list(
    cvss_score = NA_real_,
    severity = "UNKNOWN",
    attack_vector = "UNKNOWN",
    attack_complexity = "UNKNOWN",
    privileges_required = "UNKNOWN",
    user_interaction = "UNKNOWN",
    confidentiality_impact = "UNKNOWN",
    integrity_impact = "UNKNOWN",
    availability_impact = "UNKNOWN",
    scope = "UNKNOWN"
  )

  for (version_key in c("cvssMetricV31", "cvssMetricV30")) {
    metric_list <- metrics[[version_key]]
    if (!is.null(metric_list) && length(metric_list) > 0) {
      cvss_data <- metric_list[[1]]$cvssData
      if (!is.null(cvss_data)) {
        result$cvss_score <- cvss_data$baseScore %||% NA_real_
        result$severity <- cvss_data$baseSeverity %||% "UNKNOWN"
        result$attack_vector <- cvss_data$attackVector %||% "UNKNOWN"
        result$attack_complexity <- cvss_data$attackComplexity %||% "UNKNOWN"
        result$privileges_required <- cvss_data$privilegesRequired %||% "UNKNOWN"
        result$user_interaction <- cvss_data$userInteraction %||% "UNKNOWN"
        result$confidentiality_impact <- cvss_data$confidentialityImpact %||% "UNKNOWN"
        result$integrity_impact <- cvss_data$integrityImpact %||% "UNKNOWN"
        result$availability_impact <- cvss_data$availabilityImpact %||% "UNKNOWN"
        result$scope <- cvss_data$scope %||% "UNKNOWN"
        return(result)
      }
    }
  }

  v2_list <- metrics$cvssMetricV2
  if (!is.null(v2_list) && length(v2_list) > 0) {
    cvss_data <- v2_list[[1]]$cvssData
    if (!is.null(cvss_data)) {
      result$cvss_score <- cvss_data$baseScore %||% NA_real_
      result$attack_vector <- cvss_data$accessVector %||% "UNKNOWN"
      result$attack_complexity <- cvss_data$accessComplexity %||% "UNKNOWN"
      result$severity <- v2_list[[1]]$baseSeverity %||% "UNKNOWN"
    }
  }

  return(result)
}

process_vulnerabilities <- function(vulns) {
  records <- lapply(vulns, function(item) {
    cve <- item$cve %||% list()
    cve_id <- cve$id %||% "Unknown"
    published <- cve$published %||% ""
    if (nchar(published) > 10) published <- substr(published, 1, 10)

    desc <- ""
    for (d in (cve$descriptions %||% list())) {
      if ((d$lang %||% "") == "en") {
        desc <- d$value %||% ""
        break
      }
    }

    metrics <- cve$metrics %||% list()
    cvss <- extract_cvss(metrics)

    vendors <- get_vendor_from_cve(cve)
    countries <- get_country_from_vendors(vendors)
    industries <- classify_industry(desc)

    is_kev <- !is.null(cve$cisaExploitAdd)

    data.frame(
      cve_id = cve_id,
      published = published,
      description = substr(desc, 1, 300),
      cvss_score = cvss$cvss_score,
      severity = cvss$severity,
      attack_vector = cvss$attack_vector,
      attack_complexity = cvss$attack_complexity,
      privileges_required = cvss$privileges_required,
      user_interaction = cvss$user_interaction,
      confidentiality_impact = cvss$confidentiality_impact,
      integrity_impact = cvss$integrity_impact,
      availability_impact = cvss$availability_impact,
      scope = cvss$scope,
      vendors = paste(vendors, collapse = "; "),
      countries = paste(countries, collapse = "; "),
      industries = paste(industries, collapse = "; "),
      is_kev = is_kev,
      stringsAsFactors = FALSE
    )
  })

  do.call(rbind, records)
}

build_analysis <- function(df) {
  if (is.null(df) || nrow(df) == 0) return(NULL)

  severity_dist <- table(df$severity)

  ind_long <- df %>%
    mutate(industry = strsplit(industries, "; ")) %>%
    unnest(industry)
  industry_counts <- sort(table(ind_long$industry), decreasing = TRUE)
  industry_avg <- ind_long %>%
    filter(!is.na(cvss_score)) %>%
    group_by(industry) %>%
    summarise(avg_score = round(mean(cvss_score, na.rm = TRUE), 2), .groups = "drop") %>%
    arrange(desc(avg_score))

  country_long <- df %>%
    mutate(country = strsplit(countries, "; ")) %>%
    unnest(country)
  country_counts <- sort(table(country_long$country), decreasing = TRUE)

  vendor_long <- df %>%
    mutate(vendor = strsplit(vendors, "; ")) %>%
    unnest(vendor) %>%
    filter(vendor != "")
  top_vendors <- sort(table(vendor_long$vendor), decreasing = TRUE)

  scored <- df %>% filter(!is.na(cvss_score))

  feature_analysis <- function(col_name) {
    scored %>%
      filter(.data[[col_name]] != "UNKNOWN") %>%
      group_by(feature = .data[[col_name]]) %>%
      summarise(avg_score = round(mean(cvss_score, na.rm = TRUE), 2),
                count = n(), .groups = "drop") %>%
      arrange(desc(avg_score))
  }

  timeline <- df %>%
    filter(published != "") %>%
    count(published) %>%
    arrange(published)

  top_critical <- df %>%
    filter(severity == "CRITICAL") %>%
    arrange(desc(cvss_score)) %>%
    head(10) %>%
    select(cve_id, cvss_score, severity, description, attack_vector, published)

  total <- nrow(df)
  scored_count <- nrow(scored)
  avg_score <- if (scored_count > 0) round(mean(scored$cvss_score, na.rm = TRUE), 2) else 0

  list(
    summary = list(
      total_cves = total,
      scored_cves = scored_count,
      avg_cvss = avg_score,
      critical_count = sum(df$severity == "CRITICAL"),
      high_count = sum(df$severity == "HIGH"),
      kev_count = sum(df$is_kev)
    ),
    severity_distribution = severity_dist,
    industry_counts = industry_counts,
    industry_avg_severity = industry_avg,
    country_counts = country_counts,
    attack_vector_impact = feature_analysis("attack_vector"),
    attack_complexity_impact = feature_analysis("attack_complexity"),
    privileges_required_impact = feature_analysis("privileges_required"),
    user_interaction_impact = feature_analysis("user_interaction"),
    confidentiality_impact = feature_analysis("confidentiality_impact"),
    integrity_impact = feature_analysis("integrity_impact"),
    availability_impact = feature_analysis("availability_impact"),
    scope_impact = feature_analysis("scope"),
    timeline = timeline,
    top_vendors = top_vendors,
    top_critical_cves = top_critical
  )
}
