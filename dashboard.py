"""Local Streamlit retail analytics dashboard, single SYNTHETIC dataset.

No old book-specific pipeline or real sales data. All displayed monetary values
come from the same 3,200-product / 18,000-order deterministic demo files.
"""
from __future__ import annotations
import contextlib
import importlib.util
import io
import html
import os
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from retail_analytics import compute_retail_kpis, load_retail_data
from diagnostics import LATEST_FILE, capture_exception, redact, write_error_report

os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONUTF8"] = "1"
ROOT = Path(__file__).resolve().parent
NAVY, TEAL, BLUE = "#14263D", "#0D9488", "#2563EB"

st.set_page_config(page_title="Smart Business — Retail AI Automation", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp{background:#F5F7FB;color:#14263D;}
.block-container{padding-top:1.5rem;max-width:1360px;}
[data-testid="stSidebar"]{background:#EBF1F8;}
[data-testid="stMetric"]{background:white;padding:15px 17px;border:1px solid #DFE7F1;
 border-radius:14px;box-shadow:0 3px 12px #15263F0C;}
[data-testid="stMetricLabel"]{color:#50657B;font-weight:600;}
[data-testid="stMetricValue"]{color:#14263D; font-size:clamp(1.15rem, 1.8vw, 1.9rem) !important;}
[data-testid="stMetricValue"] > div{font-size:inherit !important;}
/* Keep amounts fully readable in narrow four-column filtered sales KPI cards. */
.compact-kpi{min-height:103px;display:flex;flex-direction:column;justify-content:center;
 background:#fff;border:1px solid #DFE7F1;border-radius:14px;padding:13px 15px;
 box-shadow:0 3px 12px #15263F0C;}
.compact-kpi-label{font-size:.82rem;color:#50657B;font-weight:600;line-height:1.25;margin-bottom:.55rem;}
.compact-kpi-value{font-size:clamp(1.1rem,1.7vw,1.65rem);font-weight:680;color:#14263D;
 line-height:1.15;overflow-wrap:anywhere;white-space:normal;}
/* Laptop-friendly title and subsection sizes. */
.block-container h2{font-size:1.55rem;line-height:1.3;}
.block-container h3{font-size:1.18rem;line-height:1.35;}
.hero{background:linear-gradient(108deg,#14263D,#235477);border-radius:17px;
 padding:23px 30px;margin:0 0 15px;color:white;}
.hero-kicker{font-size:12px;letter-spacing:.09em;color:#ACD6DC;}
.hero-title{font-size:25px;font-weight:760;}
.hero-sub{font-size:14px;color:#D7E6F4;margin-top:5px;}
.disclaimer{background:#EFF8F7;color:#0F5A56;padding:12px 16px;border-radius:12px;
 border:1px solid #B6DFDC;margin:10px 0 20px;}
</style>""", unsafe_allow_html=True)


def compact_metric(label: str, value: str):
    """Render currency without Streamlit st.metric's ellipsis in narrow columns."""
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    st.markdown(
        f'<div class="compact-kpi"><div class="compact-kpi-label">{safe_label}</div>'
        f'<div class="compact-kpi-value">{safe_value}</div></div>',
        unsafe_allow_html=True,
    )


def plot_style(fig, height=360):
    fig.update_layout(height=height, margin=dict(l=10, r=12, t=15, b=10),
        paper_bgcolor="white", plot_bgcolor="white", font=dict(color=NAVY, size=12),
        legend_title_text="", hoverlabel=dict(bgcolor="white"))
    return fig


def load_agent():
    file = ROOT / "AIagent.py"
    if not file.is_file():
        raise FileNotFoundError("AIagent.py is missing")
    spec = importlib.util.spec_from_file_location("retail_local_agent", file)
    if spec is None or spec.loader is None:
        raise ImportError("Cannot load AIagent.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def execute_agent_tool(tool):
    agent = load_agent()
    allowed = {"show_metrics", "sales_summary", "stock_alerts", "generate_report", "validate_report"}
    if tool not in allowed or tool not in agent.TOOL_FUNCTIONS:
        return False, "Tool is not permitted", ""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        success, summary = agent.TOOL_FUNCTIONS[tool]()
    logs = out.getvalue()
    if not success:
        write_error_report("Dashboard / Agent / " + tool, str(summary), details=logs)
    return bool(success), redact(summary), redact(logs)


def run_workflow():
    script = ROOT / "run_full_workflow.py"
    if not script.is_file():
        err = FileNotFoundError("Missing run_full_workflow.py")
        return False, f"Workflow script missing; report: {capture_exception('Dashboard / Workflow', err)}"
    before = LATEST_FILE.stat().st_mtime_ns if LATEST_FILE.is_file() else None
    try:
        proc = subprocess.run(
            [sys.executable, str(script), "--mode", "demo"],
            cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=900, env=os.environ.copy(),
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        return False, f"Workflow error; report: {capture_exception('Dashboard / Workflow', err)}"
    output = "\n".join(x for x in (proc.stdout, proc.stderr) if x).strip()
    if proc.returncode:
        after = LATEST_FILE.stat().st_mtime_ns if LATEST_FILE.is_file() else None
        if after is None or after == before:
            write_error_report("Dashboard / Workflow", f"Exit code {proc.returncode}",
                               details=output, exit_code=proc.returncode)
    return proc.returncode == 0, redact(output)


def show_warning():
    st.markdown('<div class="disclaimer">🧪 <b>FICTIONAL / SYNTHETIC DEMO DATA.</b> '
        'The products, orders, sales and refunds are generated locally for portfolio learning. '
        'These are not real customer transactions or financial results.</div>', unsafe_allow_html=True)


def overview(products, orders, metrics):
    st.subheader("Executive Overview")
    st.caption("Synthetic retail performance • Inventory is a current snapshot • One product per simulated order")
    k = st.columns(4)
    k[0].metric("Products", f"{metrics['Total Products']:,}")
    k[1].metric("Orders", f"{metrics['Total Orders']:,}")
    k[2].metric("Net sales after refunds", f"${metrics['Net Sales (USD)']:,.0f}")
    k[3].metric("Refund amount", f"${metrics['Refund Amount (USD)']:,.0f}")
    extra = st.columns(4)
    extra[0].metric("Products in stock", f"{metrics['Products In Stock']:,}")
    extra[1].metric("Out of stock", f"{metrics['Products Out of Stock']:,}")
    extra[2].metric("Completed orders", f"{metrics['Completed Orders']:,}")
    extra[3].metric("Refund rate (paid orders)", f"{metrics['Refund Rate (% of Paid Orders)']:.2f}%")

    left, right = st.columns([1.7, 1], gap="large")
    with left:
        st.markdown("#### Monthly net sales — simulated")
        monthly = (orders.assign(Month=orders["Order Date"].dt.to_period("M").dt.to_timestamp())
            .groupby("Month", as_index=False)["Net Sales (USD)"].sum())
        fig = px.line(monthly, x="Month", y="Net Sales (USD)", markers=True,
                      color_discrete_sequence=[TEAL])
        fig.update_yaxes(tickprefix="$", gridcolor="#ECF0F5")
        st.plotly_chart(plot_style(fig, 365), width="stretch")
    with right:
        st.markdown("#### Order status mix")
        status = orders["Order Status"].value_counts().reset_index()
        status.columns = ["Status", "Orders"]
        fig = px.pie(status, names="Status", values="Orders", hole=0.68,
            color="Status", color_discrete_map={
                "Completed": TEAL, "Refunded": "#E11D48",
                "Cancelled": "#F59E0B", "Pending": "#93A3BA"})
        fig.update_traces(textinfo="percent", hovertemplate="%{label}: %{value:,} orders<extra></extra>")
        st.plotly_chart(plot_style(fig, 365), width="stretch")

    col1, col2 = st.columns([1.4, 1], gap="large")
    with col1:
        st.markdown("#### Net sales by category")
        cs = orders.groupby("Category", as_index=False)["Net Sales (USD)"].sum().sort_values("Net Sales (USD)")
        fig = px.bar(cs, x="Net Sales (USD)", y="Category", orientation="h",
                     color_discrete_sequence=[BLUE])
        fig.update_xaxes(tickprefix="$", gridcolor="#ECF0F5")
        st.plotly_chart(plot_style(fig, 380), width="stretch")
    with col2:
        st.markdown("#### Net sales by region")
        rs = orders.groupby("Region", as_index=False)["Net Sales (USD)"].sum().sort_values("Net Sales (USD)")
        fig = px.bar(rs, x="Net Sales (USD)", y="Region", orientation="h", color_discrete_sequence=[TEAL])
        fig.update_xaxes(tickprefix="$", gridcolor="#ECF0F5")
        st.plotly_chart(plot_style(fig, 380), width="stretch")

    st.markdown("#### Data-driven business observations")
    top = cs.sort_values("Net Sales (USD)", ascending=False).iloc[0]
    st.info(
        f"In the simulated dataset, **{top['Category']}** has the highest category net sales "
        f"(${top['Net Sales (USD)']:,.0f}); **{metrics['Products Out of Stock']:,}** "
        f"products are out of stock and **{metrics['Products Low Stock']:,}** have low stock. "
        "Potential next steps: review synthetic replenishment alerts and refund patterns. "
        "These calculations do not prove real-world demand or causation."
    )


def sales_page(products, orders, metrics):
    st.subheader("Orders, Sales & Refunds")
    st.caption("All order values are fictional. Filtered sales exclude cancelled/pending payments.")
    c1, c2, c3 = st.columns(3)
    with c1:
        categories = st.multiselect("Category", sorted(orders["Category"].unique()), key="sales_categories")
    with c2:
        region = st.selectbox("Region", ["All"] + sorted(orders["Region"].unique()), key="sales_region")
    with c3:
        statuses = st.multiselect("Order status", sorted(orders["Order Status"].unique()),
                                  default=sorted(orders["Order Status"].unique()), key="sales_status")
    start, end = orders["Order Date"].min().date(), orders["Order Date"].max().date()
    range_value = st.date_input("Order date range", value=(start, end), min_value=start, max_value=end)
    filtered = orders.copy()
    if categories:
        filtered = filtered[filtered["Category"].isin(categories)]
    if region != "All":
        filtered = filtered[filtered["Region"] == region]
    filtered = filtered[filtered["Order Status"].isin(statuses)]
    if isinstance(range_value, (tuple, list)) and len(range_value) == 2:
        filtered = filtered[filtered["Order Date"].dt.date.between(*range_value)]
    if filtered.empty:
        st.warning("No orders match these filters.")
        return
    subset_metrics = compute_retail_kpis(products, filtered)
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        compact_metric("Filtered orders", f"{subset_metrics['Total Orders']:,}")
    with k2:
        compact_metric("Paid gross sales", f"${subset_metrics['Gross Paid Sales (USD)']:,.2f}")
    with k3:
        compact_metric("Refunds", f"${subset_metrics['Refund Amount (USD)']:,.2f}")
    with k4:
        compact_metric("Net sales", f"${subset_metrics['Net Sales (USD)']:,.2f}")
    st.markdown("#### Top products by simulated net sales")
    top_products = (filtered.groupby(["Product ID", "Product Name"], as_index=False)["Net Sales (USD)"]
                    .sum())
    # A zero-net-sale filtered subset is not a chart rendering error. Clearly explain it.
    positive_sales = top_products.loc[top_products["Net Sales (USD)"] > 0]
    top_products = positive_sales.nlargest(12, "Net Sales (USD)").sort_values("Net Sales (USD)")
    if top_products.empty:
        st.info("No positive net sales in the selected orders. Try including Completed orders "
                "or changing the Category, Region, and Date filters.")
    else:
        chart = px.bar(top_products,
                       x="Net Sales (USD)", y="Product Name", orientation="h",
                       color_discrete_sequence=[TEAL], hover_data=["Product ID"])
        max_sales = float(top_products["Net Sales (USD)"].max())
        chart.update_xaxes(tickprefix="$", gridcolor="#ECF0F5", range=[0, max_sales * 1.12])
        chart.update_yaxes(title=None, automargin=True)
        st.plotly_chart(plot_style(chart, height=420), width="stretch", key="sales_top_products_chart")
    st.markdown("#### Order transactions")
    fields = ["Order ID", "Order Date", "Product ID", "Product Name", "Category", "Units",
              "Order Status", "Region", "Gross Paid (USD)", "Refund Amount (USD)", "Net Sales (USD)"]
    st.dataframe(filtered[fields], width="stretch", hide_index=True, height=410)
    st.download_button("⬇ Export filtered synthetic orders CSV", filtered[fields].to_csv(index=False).encode("utf-8-sig"),
                       file_name="synthetic_orders_filtered.csv", mime="text/csv")
    st.caption("Refund rate = refunded orders ÷ paid (completed + refunded) orders. "
               "Net sales = gross paid - refunds; one product per order.")


def inventory_page(products, orders, metrics):
    st.subheader("Product Catalog & Stock Management")
    st.caption("SKU catalog and stock levels are synthetic inventory snapshots.")
    a, b, c = st.columns(3)
    a.metric("Catalog products", f"{metrics['Total Products']:,}")
    b.metric("Out of stock", f"{metrics['Products Out of Stock']:,}")
    c.metric("Low stock", f"{metrics['Products Low Stock']:,}")
    col1, col2 = st.columns([1, 1])
    with col1:
        mix = products["Stock Status"].value_counts().reset_index()
        mix.columns = ["Status", "Products"]
        fig = px.pie(mix, names="Status", values="Products", hole=.65,
                     color="Status", color_discrete_map={
                        "In stock": TEAL, "Low stock": "#EAB308", "Out of stock": "#E11D48"})
        st.plotly_chart(plot_style(fig, 300), width="stretch")
    with col2:
        fig = px.histogram(products, x="Unit Price (USD)", nbins=32, color_discrete_sequence=[BLUE])
        fig.update_yaxes(title="Products", gridcolor="#ECF0F5")
        st.plotly_chart(plot_style(fig, 300), width="stretch")
    search = st.text_input("Search product by name, ID or SKU", key="stock_search")
    x, y = st.columns(2)
    status_select = x.multiselect("Stock status", sorted(products["Stock Status"].unique()),
                                   default=sorted(products["Stock Status"].unique()))
    category_select = y.multiselect("Product category", sorted(products["Category"].unique()))
    filtered = products[products["Stock Status"].isin(status_select)].copy()
    if category_select:
        filtered = filtered[filtered["Category"].isin(category_select)]
    if search.strip():
        needle = re.escape(search.strip())
        filtered = filtered[filtered["Product Name"].str.contains(needle, case=False, regex=True) |
                            filtered["Product ID"].str.contains(needle, case=False, regex=True) |
                            filtered["SKU"].str.contains(needle, case=False, regex=True)]
    st.caption(f"Showing {len(filtered):,} of {len(products):,} fictional products")
    st.dataframe(filtered, hide_index=True, width="stretch", height=390)
    st.download_button("⬇ Export filtered synthetic inventory CSV", filtered.to_csv(index=False).encode("utf-8-sig"),
                       "synthetic_products_filtered.csv", "text/csv")
    st.markdown("#### Product sales coverage (not inventory units sold)")
    st.write(f"**{metrics['Products With Completed Orders (%)']:.2f}%** of catalog products "
             "have at least one completed synthetic order in this date range; "
             "other products had no completed order in this scenario. "
             "This is **not** the percentage of stock units sold.")


def ai_page():
    st.subheader("Local AI Insights & Hybrid Agent")
    st.caption("All AI analysis refers to the simulated RETAIL product/order data, not the old book sample.")
    left, right = st.columns([1.6, 1], gap="large")
    with left:
        st.markdown("#### AI Business Report — synthetic retail")
        path = ROOT / "local_ai_business_summary.md"
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            if "SYNTHETIC / FICTIONAL" in text and "Total Products" in text:
                st.markdown(text)
            else:
                st.warning("Legacy report detected. Run Full Automation to generate the RETAIL AI report.")
        else:
            st.info("No retail AI report yet. Start Ollama and use Run Full Automation in the sidebar.")
    with right:
        st.markdown("#### Validation & Data Quality")
        for fname in ["ai_validation_result.txt", "data_quality_result.txt", "retail_cleaning_result.txt"]:
            path = ROOT / fname
            if path.is_file():
                with st.expander(fname, expanded=fname.startswith("ai_")):
                    text = path.read_text(encoding="utf-8")
                    if fname.startswith("ai_"):
                        m = re.search(r"(?m)^Status:\s*(.*)$", text)
                        st.warning((m.group(1) if m else "Unknown") + " — human review required")
                    st.code(text, language="text")
            else:
                st.info(f"{fname} not created yet.")
    st.divider()
    st.markdown("#### Approved Hybrid AI Agent Tools")
    st.caption("Try: Show my retail metrics • Show sales and refunds • Check out of stock • Generate an AI business report • Validate my AI report")
    request = st.text_input("Your instruction", key="agent_request")
    if st.button("Ask Agent", type="primary"):
        if not request.strip():
            st.session_state["agent_feedback"] = (False, "Enter an instruction first.", "")
        else:
            try:
                agent = load_agent()
                selected, method = agent.detect_intent(request.strip())
                if selected:
                    success, message, logs = execute_agent_tool(selected)
                    st.session_state["agent_feedback"] = (success, f"{selected} via {method}: {message}", logs)
                    st.session_state.pop("agent_pending", None)
                else:
                    with st.spinner("Interpreting with Ollama..."):
                        suggestion, confidence = agent.ask_local_ai(request.strip())
                    st.session_state["agent_pending"] = (suggestion, confidence)
                    st.session_state["agent_feedback"] = (None, "Uncertain intent — please select a tool.", "")
            except Exception as err:
                report_path = capture_exception("Dashboard / Retail AI Agent", err)
                st.session_state["agent_feedback"] = (False, f"Agent error; report: {report_path}", "")
    if "agent_feedback" in st.session_state:
        ok, msg, logs = st.session_state["agent_feedback"]
        if ok is True:
            st.success(msg)
        elif ok is False:
            st.error(msg)
        else:
            st.warning(msg)
        if logs:
            with st.expander("Tool output", expanded=True):
                st.code(logs, language="text")
    if "agent_pending" in st.session_state:
        suggestion, confidence = st.session_state["agent_pending"]
        if suggestion:
            st.caption(f"Ollama suggested {suggestion}; heuristic confidence {confidence:.2f} (not calibrated).")
        options = {"Cancel": None, "Show retail metrics": "show_metrics",
                   "Sales and refund summary": "sales_summary", "Stock alerts": "stock_alerts",
                   "Generate local AI report": "generate_report", "Validate AI report": "validate_report"}
        selected = st.selectbox("Clarify your intended action", list(options))
        if st.button("Confirm action"):
            st.session_state.pop("agent_pending", None)
            if options[selected]:
                try:
                    success, message, logs = execute_agent_tool(options[selected])
                    st.session_state["agent_feedback"] = (success, message, logs)
                except Exception as err:
                    st.session_state["agent_feedback"] = (False, f"Error report: {capture_exception('Dashboard / Confirmed Agent', err)}", "")
            else:
                st.session_state["agent_feedback"] = (None, "Cancelled.", "")
            st.rerun()


def render():
    with st.sidebar:
        st.markdown("## ⚙️ Control Center")
        st.caption("Single dataset • Python automation • Local Ollama")
        st.success("Demo Mode — no tokens, cloud access or paid API")
        if st.button("▶ Run Full Retail + AI Automation", type="primary", width="stretch"):
            with st.spinner("Generating retail data, checking quality, running Ollama and validation..."):
                success, output = run_workflow()
            st.session_state["workflow_status"] = success
            st.session_state["workflow_log"] = output
            st.rerun()
        if st.button("🔄 Refresh Dashboard", width="stretch"):
            st.rerun()
        if "workflow_status" in st.session_state:
            if st.session_state["workflow_status"]:
                st.success("Retail workflow completed. AI recommendations require human review.")
            else:
                st.error("Retail workflow failed. Check the execution log and local error report.")
            with st.expander("Execution log"):
                st.code(st.session_state.get("workflow_log", ""), language="text")
            st.download_button("Download execution log", st.session_state.get("workflow_log", ""),
                               "workflow_log.txt", "text/plain", width="stretch")
            if not st.session_state["workflow_status"] and LATEST_FILE.is_file():
                with st.expander("Latest error report"):
                    st.code(LATEST_FILE.read_text(encoding="utf-8"), language="text")
                st.download_button("Download troubleshooting TXT", LATEST_FILE.read_text(encoding="utf-8"),
                                   "latest_error_report.txt", "text/plain", width="stretch")
        st.divider()
        st.caption("Standalone retail data preview works without Ollama. "
                   "AI generation and agent fallback require local Ollama qwen3:0.6b.")
        st.caption("File source: retail_products_demo.csv and retail_orders_demo.csv")
    st.markdown('<div class="hero"><div class="hero-kicker">PYTHON • SYNTHETIC RETAIL DATA • LOCAL AI</div>'
                '<div class="hero-title">SMART BUSINESS ANALYTICS</div>'
                '<div class="hero-sub">Products · Orders · Sales · Refunds · Stock · AI Agent · Diagnostics</div></div>',
                unsafe_allow_html=True)
    show_warning()
    try:
        products, orders = load_retail_data(ROOT)
        metrics = compute_retail_kpis(products, orders)
    except Exception as err:
        report_path = capture_exception("Dashboard / Retail Dataset", err)
        st.error(f"Cannot read synthetic retail data. Run: python generate_retail_demo.py")
        st.info(f"Troubleshooting report: {report_path}")
        st.stop()
    # Render only the selected page; hidden Streamlit tabs can cause Plotly to
    # calculate axes in a zero-width container and draw blank/incorrect charts.
    page_names = ["📊 Executive Overview", "🧾 Orders & Sales", "📦 Products & Stock", "🤖 AI Insights & Agent"]
    selected_page = st.segmented_control("Dashboard section", page_names,
                                          default=page_names[0], key="retail_selected_page",
                                          label_visibility="collapsed")
    if selected_page == page_names[0]:
        overview(products, orders, metrics)
    elif selected_page == page_names[1]:
        sales_page(products, orders, metrics)
    elif selected_page == page_names[2]:
        inventory_page(products, orders, metrics)
    elif selected_page == page_names[3]:
        ai_page()
    st.divider()
    st.caption("Portfolio demonstration • 100% FICTIONAL retail records • No real customer data • "
               "AI output is provisional; human review required • Local-only by default")


try:
    render()
except Exception as err:
    record = capture_exception("Dashboard / Unhandled Error", err)
    st.error("Unexpected dashboard failure. See diagnostics report.")
    st.code(redact(str(err)), language="text")
    if record and record.is_file():
        st.download_button("Download error report", record.read_text(encoding="utf-8"),
                           "latest_error_report.txt", "text/plain")
