import json
import time
import threading
from datetime import datetime, timedelta

import requests
import pandas as pd
from flask import Flask, render_template, jsonify

app = Flask(__name__)

NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"

INDUSTRY_KEYWORDS = {
    "Healthcare": ["medical", "health", "hospital", "patient", "clinical", "pharma", "dicom", "hl7", "epic", "cerner"],
    "Finance": ["bank", "financial", "payment", "trading", "credit", "debit", "swift", "atm", "pos", "fintech"],
    "Energy": ["scada", "ics", "power", "energy", "grid", "oil", "gas", "utility", "smart meter", "turbine"],
    "Government": ["government", "federal", "military", "defense", "civic", "election", "voting", "agency"],
    "Telecommunications": ["telecom", "5g", "lte", "cellular", "voip", "sip", "carrier", "mobile network"],
    "Manufacturing": ["industrial", "plc", "manufacturing", "factory", "automation", "robotics", "cnc"],
    "Retail": ["retail", "e-commerce", "ecommerce", "shopping", "merchant", "point of sale", "inventory"],
    "Education": ["university", "school", "education", "academic", "student", "learning", "lms"],
    "Technology": ["cloud", "saas", "software", "web application", "browser", "api", "server", "database", "linux", "windows"],
    "Transportation": ["automotive", "vehicle", "aviation", "railway", "shipping", "logistics", "fleet"],
}

VENDOR_COUNTRY_MAP = {
    "microsoft": "United States", "google": "United States", "apple": "United States",
    "adobe": "United States", "cisco": "United States", "oracle": "United States",
    "ibm": "United States", "vmware": "United States", "fortinet": "United States",
    "paloaltonetworks": "United States", "juniper": "United States",
    "qualcomm": "United States", "intel": "United States", "amd": "United States",
    "dell": "United States", "hp": "United States", "broadcom": "United States",
    "mozilla": "United States", "jenkins": "United States", "apache": "United States",
    "linux": "Global (Open Source)", "debian": "Global (Open Source)",
    "fedoraproject": "Global (Open Source)", "redhat": "United States",
    "canonical": "United Kingdom", "ubuntu": "United Kingdom",
    "samsung": "South Korea", "lg": "South Korea",
    "huawei": "China", "lenovo": "China", "zte": "China", "tencent": "China",
    "alibaba": "China", "baidu": "China", "xiaomi": "China", "oppo": "China",
    "siemens": "Germany", "sap": "Germany", "bosch": "Germany",
    "schneider_electric": "France", "thales": "France", "dassault": "France",
    "sony": "Japan", "panasonic": "Japan", "fujitsu": "Japan", "nec": "Japan",
    "toyota": "Japan", "hitachi": "Japan", "toshiba": "Japan",
    "ericsson": "Sweden", "nokia": "Finland",
    "kaspersky": "Russia",
    "trendmicro": "Japan", "asus": "Taiwan", "dlink": "Taiwan", "zyxel": "Taiwan",
    "netgear": "United States", "tp-link": "China",
    "wordpress": "United States", "drupal": "Global (Open Source)",
    "nextcloud": "Germany", "gitlab": "United States",
    "elastic": "Netherlands", "grafana": "United States",
}

ATTACK_VECTOR_LABELS = {
    "NETWORK": "Network",
    "ADJACENT_NETWORK": "Adjacent Network",
    "LOCAL": "Local",
    "PHYSICAL": "Physical",
}

cached_data = {
    "vulnerabilities": [],
    "last_fetched": None,
    "is_fetching": False,
    "fetch_progress": 0,
    "error": None
}


def fetch_nvd_data():
    cached_data["is_fetching"] = True
    cached_data["fetch_progress"] = 0
    cached_data["error"] = None

    all_vulns = []
    try:
        end_date = datetime(2025, 10, 1)
        start_date = end_date - timedelta(days=120)

        date_ranges = [
            ("lastModStartDate", "lastModEndDate"),
            ("pubStartDate", "pubEndDate"),
        ]

        success = False
        for start_key, end_key in date_ranges:
            params = {
                start_key: start_date.strftime("%Y-%m-%dT00:00:00.000"),
                end_key: end_date.strftime("%Y-%m-%dT23:59:59.999"),
                "resultsPerPage": 2000,
                "startIndex": 0
            }
            try:
                response = requests.get(NVD_API_URL, params=params, timeout=60)
                if response.status_code == 404:
                    continue
                response.raise_for_status()
                data = response.json()
                total_results = data.get("totalResults", 0)
                if total_results > 0:
                    all_vulns.extend(data.get("vulnerabilities", []))
                    cached_data["fetch_progress"] = min(100, int(len(all_vulns) / max(total_results, 1) * 100))
                    success = True

                    while len(all_vulns) < total_results and len(all_vulns) < 6000:
                        time.sleep(6.5)
                        params["startIndex"] = len(all_vulns)
                        resp = requests.get(NVD_API_URL, params=params, timeout=60)
                        if resp.status_code != 200:
                            break
                        page_data = resp.json()
                        new_vulns = page_data.get("vulnerabilities", [])
                        if not new_vulns:
                            break
                        all_vulns.extend(new_vulns)
                        cached_data["fetch_progress"] = min(100, int(len(all_vulns) / max(total_results, 1) * 100))
                    break
            except requests.exceptions.RequestException:
                continue

        if not success and not all_vulns:
            for offset_months in [3, 6, 9, 12]:
                try_end = datetime(2025, 10, 1) - timedelta(days=30 * (offset_months - 3))
                try_start = try_end - timedelta(days=120)
                params = {
                    "pubStartDate": try_start.strftime("%Y-%m-%dT00:00:00.000"),
                    "pubEndDate": try_end.strftime("%Y-%m-%dT23:59:59.999"),
                    "resultsPerPage": 2000,
                    "startIndex": 0
                }
                try:
                    response = requests.get(NVD_API_URL, params=params, timeout=60)
                    if response.status_code != 200:
                        continue
                    data = response.json()
                    total_results = data.get("totalResults", 0)
                    if total_results > 0:
                        all_vulns.extend(data.get("vulnerabilities", []))
                        cached_data["fetch_progress"] = min(100, int(len(all_vulns) / max(total_results, 1) * 100))

                        while len(all_vulns) < total_results and len(all_vulns) < 6000:
                            time.sleep(6.5)
                            params["startIndex"] = len(all_vulns)
                            resp = requests.get(NVD_API_URL, params=params, timeout=60)
                            if resp.status_code != 200:
                                break
                            page_data = resp.json()
                            new_vulns = page_data.get("vulnerabilities", [])
                            if not new_vulns:
                                break
                            all_vulns.extend(new_vulns)
                            cached_data["fetch_progress"] = min(100, int(len(all_vulns) / max(total_results, 1) * 100))
                        break
                except requests.exceptions.RequestException:
                    time.sleep(6.5)
                    continue

        if not all_vulns:
            cached_data["error"] = "Could not retrieve data from NVD API. The service may be temporarily unavailable. Please try again later."
        else:
            cached_data["vulnerabilities"] = all_vulns
            cached_data["last_fetched"] = datetime.utcnow().isoformat()
            cached_data["fetch_progress"] = 100

    except Exception as e:
        cached_data["error"] = str(e)
    finally:
        cached_data["is_fetching"] = False


def classify_industry(description):
    desc_lower = description.lower()
    industries = []
    for industry, keywords in INDUSTRY_KEYWORDS.items():
        for kw in keywords:
            if kw in desc_lower:
                industries.append(industry)
                break
    if not industries:
        industries.append("General/Cross-Industry")
    return industries


def get_vendor_from_cve(cve_data):
    configs = cve_data.get("configurations", [])
    vendors = set()
    for config in configs:
        for node in config.get("nodes", []):
            for match in node.get("cpeMatch", []):
                criteria = match.get("criteria", "")
                parts = criteria.split(":")
                if len(parts) > 3:
                    vendors.add(parts[3])
    if not vendors:
        source = cve_data.get("sourceIdentifier", "")
        if "@" in source:
            domain = source.split("@")[1].split(".")[0]
            vendors.add(domain)
    return list(vendors)


def get_country_from_vendors(vendors):
    countries = set()
    for v in vendors:
        v_lower = v.lower().replace("-", "").replace("_", "")
        for vendor_key, country in VENDOR_COUNTRY_MAP.items():
            if vendor_key.replace("-", "").replace("_", "") in v_lower or v_lower in vendor_key:
                countries.add(country)
                break
        else:
            countries.add("Other")
    return list(countries)


def process_vulnerabilities(vulns):
    records = []
    for item in vulns:
        cve = item.get("cve", {})
        cve_id = cve.get("id", "Unknown")
        published = cve.get("published", "")
        descriptions = cve.get("descriptions", [])
        desc = ""
        for d in descriptions:
            if d.get("lang") == "en":
                desc = d.get("value", "")
                break

        metrics = cve.get("metrics", {})
        cvss_score = None
        cvss_severity = "UNKNOWN"
        attack_vector = "UNKNOWN"
        attack_complexity = "UNKNOWN"
        privileges_required = "UNKNOWN"
        user_interaction = "UNKNOWN"
        confidentiality_impact = "UNKNOWN"
        integrity_impact = "UNKNOWN"
        availability_impact = "UNKNOWN"
        scope = "UNKNOWN"

        for v31 in metrics.get("cvssMetricV31", []):
            cvss_data = v31.get("cvssData", {})
            cvss_score = cvss_data.get("baseScore")
            cvss_severity = cvss_data.get("baseSeverity", "UNKNOWN")
            attack_vector = cvss_data.get("attackVector", "UNKNOWN")
            attack_complexity = cvss_data.get("attackComplexity", "UNKNOWN")
            privileges_required = cvss_data.get("privilegesRequired", "UNKNOWN")
            user_interaction = cvss_data.get("userInteraction", "UNKNOWN")
            confidentiality_impact = cvss_data.get("confidentialityImpact", "UNKNOWN")
            integrity_impact = cvss_data.get("integrityImpact", "UNKNOWN")
            availability_impact = cvss_data.get("availabilityImpact", "UNKNOWN")
            scope = cvss_data.get("scope", "UNKNOWN")
            break

        if cvss_score is None:
            for v30 in metrics.get("cvssMetricV30", []):
                cvss_data = v30.get("cvssData", {})
                cvss_score = cvss_data.get("baseScore")
                cvss_severity = cvss_data.get("baseSeverity", "UNKNOWN")
                attack_vector = cvss_data.get("attackVector", "UNKNOWN")
                attack_complexity = cvss_data.get("attackComplexity", "UNKNOWN")
                privileges_required = cvss_data.get("privilegesRequired", "UNKNOWN")
                user_interaction = cvss_data.get("userInteraction", "UNKNOWN")
                confidentiality_impact = cvss_data.get("confidentialityImpact", "UNKNOWN")
                integrity_impact = cvss_data.get("integrityImpact", "UNKNOWN")
                availability_impact = cvss_data.get("availabilityImpact", "UNKNOWN")
                scope = cvss_data.get("scope", "UNKNOWN")
                break

        if cvss_score is None:
            for v2 in metrics.get("cvssMetricV2", []):
                cvss_data = v2.get("cvssData", {})
                cvss_score = cvss_data.get("baseScore")
                attack_vector = cvss_data.get("accessVector", "UNKNOWN")
                attack_complexity = cvss_data.get("accessComplexity", "UNKNOWN")
                sev = v2.get("baseSeverity", "UNKNOWN")
                cvss_severity = sev
                break

        vendors = get_vendor_from_cve(cve)
        countries = get_country_from_vendors(vendors)
        industries = classify_industry(desc)

        is_kev = "cisaExploitAdd" in cve

        records.append({
            "cve_id": cve_id,
            "published": published[:10] if published else "",
            "description": desc[:300],
            "cvss_score": cvss_score,
            "severity": cvss_severity,
            "attack_vector": attack_vector,
            "attack_complexity": attack_complexity,
            "privileges_required": privileges_required,
            "user_interaction": user_interaction,
            "confidentiality_impact": confidentiality_impact,
            "integrity_impact": integrity_impact,
            "availability_impact": availability_impact,
            "scope": scope,
            "vendors": vendors,
            "countries": countries,
            "industries": industries,
            "is_kev": is_kev,
        })
    return records


def build_analysis(records):
    if not records:
        return {}

    df = pd.DataFrame(records)
    df["cvss_score"] = pd.to_numeric(df["cvss_score"], errors="coerce")

    severity_dist = df["severity"].value_counts().to_dict()

    industry_rows = df.explode("industries")
    industry_counts = industry_rows["industries"].value_counts().head(12).to_dict()
    industry_severity = industry_rows.groupby("industries")["cvss_score"].mean().dropna().sort_values(ascending=False).head(12).round(2).to_dict()

    country_rows = df.explode("countries")
    country_counts = country_rows["countries"].value_counts().head(15).to_dict()

    scored = df.dropna(subset=["cvss_score"])

    av_impact = scored.groupby("attack_vector")["cvss_score"].agg(["mean", "count"]).reset_index()
    av_impact.columns = ["feature", "avg_score", "count"]
    av_impact = av_impact[av_impact["feature"] != "UNKNOWN"].sort_values("avg_score", ascending=False)

    ac_impact = scored.groupby("attack_complexity")["cvss_score"].agg(["mean", "count"]).reset_index()
    ac_impact.columns = ["feature", "avg_score", "count"]
    ac_impact = ac_impact[ac_impact["feature"] != "UNKNOWN"]

    pr_impact = scored.groupby("privileges_required")["cvss_score"].agg(["mean", "count"]).reset_index()
    pr_impact.columns = ["feature", "avg_score", "count"]
    pr_impact = pr_impact[pr_impact["feature"] != "UNKNOWN"]

    ui_impact = scored.groupby("user_interaction")["cvss_score"].agg(["mean", "count"]).reset_index()
    ui_impact.columns = ["feature", "avg_score", "count"]
    ui_impact = ui_impact[ui_impact["feature"] != "UNKNOWN"]

    ci_impact = scored.groupby("confidentiality_impact")["cvss_score"].agg(["mean", "count"]).reset_index()
    ci_impact.columns = ["feature", "avg_score", "count"]
    ci_impact = ci_impact[ci_impact["feature"] != "UNKNOWN"]

    ii_impact = scored.groupby("integrity_impact")["cvss_score"].agg(["mean", "count"]).reset_index()
    ii_impact.columns = ["feature", "avg_score", "count"]
    ii_impact = ii_impact[ii_impact["feature"] != "UNKNOWN"]

    ai_impact = scored.groupby("availability_impact")["cvss_score"].agg(["mean", "count"]).reset_index()
    ai_impact.columns = ["feature", "avg_score", "count"]
    ai_impact = ai_impact[ai_impact["feature"] != "UNKNOWN"]

    scope_impact = scored.groupby("scope")["cvss_score"].agg(["mean", "count"]).reset_index()
    scope_impact.columns = ["feature", "avg_score", "count"]
    scope_impact = scope_impact[scope_impact["feature"] != "UNKNOWN"]

    pub_dates = df[df["published"] != ""]["published"]
    timeline = pub_dates.value_counts().sort_index().to_dict()

    vendor_rows = df.explode("vendors")
    top_vendors = vendor_rows["vendors"].value_counts().head(15).to_dict()

    top_critical = df[df["severity"] == "CRITICAL"].nlargest(10, "cvss_score")[
        ["cve_id", "cvss_score", "severity", "description", "attack_vector", "published"]
    ].to_dict("records")

    kev_count = df["is_kev"].sum()

    total = len(df)
    scored_count = len(scored)
    avg_score = round(scored["cvss_score"].mean(), 2) if scored_count > 0 else 0
    critical_count = int((df["severity"] == "CRITICAL").sum())
    high_count = int((df["severity"] == "HIGH").sum())

    return {
        "summary": {
            "total_cves": total,
            "scored_cves": scored_count,
            "avg_cvss": avg_score,
            "critical_count": critical_count,
            "high_count": high_count,
            "kev_count": int(kev_count),
        },
        "severity_distribution": severity_dist,
        "industry_counts": industry_counts,
        "industry_avg_severity": industry_severity,
        "country_counts": country_counts,
        "attack_vector_impact": av_impact.round(2).to_dict("records"),
        "attack_complexity_impact": ac_impact.round(2).to_dict("records"),
        "privileges_required_impact": pr_impact.round(2).to_dict("records"),
        "user_interaction_impact": ui_impact.round(2).to_dict("records"),
        "confidentiality_impact": ci_impact.round(2).to_dict("records"),
        "integrity_impact": ii_impact.round(2).to_dict("records"),
        "availability_impact": ai_impact.round(2).to_dict("records"),
        "scope_impact": scope_impact.round(2).to_dict("records"),
        "timeline": timeline,
        "top_vendors": top_vendors,
        "top_critical_cves": top_critical,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    return jsonify({
        "is_fetching": cached_data["is_fetching"],
        "progress": cached_data["fetch_progress"],
        "has_data": len(cached_data["vulnerabilities"]) > 0,
        "total_loaded": len(cached_data["vulnerabilities"]),
        "last_fetched": cached_data["last_fetched"],
        "error": cached_data["error"],
    })


@app.route("/api/fetch")
def api_fetch():
    if cached_data["is_fetching"]:
        return jsonify({"status": "already_fetching"})
    thread = threading.Thread(target=fetch_nvd_data, daemon=True)
    thread.start()
    return jsonify({"status": "started"})


@app.route("/api/analysis")
def api_analysis():
    if not cached_data["vulnerabilities"]:
        return jsonify({"error": "No data loaded. Fetch data first."}), 400
    records = process_vulnerabilities(cached_data["vulnerabilities"])
    analysis = build_analysis(records)
    return jsonify(analysis)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
