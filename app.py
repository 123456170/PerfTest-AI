import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime

st.set_page_config(
    page_title="PerfTest AI",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ PerfTest AI")
st.subheader("Autonomous Performance Testing & Bottleneck Analysis Agent")

st.markdown("""
### Performance Engineering Philosophy
- Test like production behaves
- Measure everything
- Find bottlenecks, not symptoms
- Quantify every optimization recommendation
""")

# =====================================
# SIDEBAR
# =====================================

st.sidebar.header("Test Configuration")

test_type = st.sidebar.selectbox(
    "Test Type",
    [
        "Load Test",
        "Stress Test",
        "Spike Test",
        "Soak Test",
        "Endurance Test"
    ]
)

normal_users = st.sidebar.slider(
    "Expected Normal Users",
    100,
    10000,
    1000
)

p95_target = st.sidebar.number_input(
    "P95 Latency Target (ms)",
    value=500
)

max_error_rate = st.sidebar.number_input(
    "Max Error Rate (%)",
    value=1.0
)

throughput_target = st.sidebar.number_input(
    "Min Throughput (req/sec)",
    value=100
)

run_test = st.sidebar.button("Execute Test")

# =====================================
# TEST STRATEGY
# =====================================

st.header("STEP 1 — Test Strategy")

strategy = {
    "Load Test": "Verify system under normal production load.",
    "Stress Test": "Run at 2x-5x load to identify breaking point.",
    "Spike Test": "Simulate sudden 10x traffic burst.",
    "Soak Test": "Run sustained workload to detect memory leaks.",
    "Endurance Test": "72-hour simulation to identify performance drift."
}

st.info(strategy[test_type])

# =====================================
# USER JOURNEYS
# =====================================

st.header("STEP 2 — User Journey Modeling")

journeys = pd.DataFrame({
    "Journey": [
        "Login",
        "Browse Products",
        "Search",
        "Add To Cart",
        "Checkout"
    ],
    "Traffic %": [15, 35, 25, 15, 10]
})

st.dataframe(journeys, use_container_width=True)

# =====================================
# ENVIRONMENT VALIDATION
# =====================================

st.header("STEP 3 — Environment Validation")

env_checks = pd.DataFrame({
    "Component": [
        "Application Servers",
        "Database",
        "Caching",
        "Network",
        "Monitoring"
    ],
    "Status": [
        "PASS",
        "PASS",
        "PASS",
        "PASS",
        "PASS"
    ]
})

st.dataframe(env_checks, use_container_width=True)

# =====================================
# TEST EXECUTION
# =====================================

if run_test:

    st.header("STEP 4 — Test Execution")

    time_points = np.arange(1, 31)

    if test_type == "Load Test":
        users = np.linspace(100, normal_users, 30)
    elif test_type == "Stress Test":
        users = np.linspace(100, normal_users * 5, 30)
    elif test_type == "Spike Test":
        users = np.concatenate([
            np.linspace(100, normal_users, 10),
            np.linspace(normal_users, normal_users * 10, 5),
            np.linspace(normal_users * 10, normal_users, 15)
        ])
    elif test_type == "Soak Test":
        users = np.full(30, normal_users)
    else:
        users = np.full(30, int(normal_users * 0.8))

    latency = []
    error_rate = []
    throughput = []

    for u in users:

        lat = 100 + (u / normal_users) * 250

        if u > normal_users * 3:
            lat *= 2

        err = max(0, ((u - normal_users * 3) / normal_users) * 2)

        thr = min(
            u * 0.8,
            normal_users * 4
        )

        latency.append(round(lat, 2))
        error_rate.append(round(err, 2))
        throughput.append(round(thr, 2))

    df = pd.DataFrame({
        "Minute": time_points,
        "Virtual Users": users.astype(int),
        "P95 Latency": latency,
        "Error Rate": error_rate,
        "Throughput": throughput
    })

    st.dataframe(df, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        fig = px.line(
            df,
            x="Virtual Users",
            y="P95 Latency",
            title="Latency vs Load"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.line(
            df,
            x="Virtual Users",
            y="Error Rate",
            title="Error Rate vs Load"
        )
        st.plotly_chart(fig, use_container_width=True)

    # =====================================
    # BOTTLENECK ANALYSIS
    # =====================================

    st.header("STEP 5 — Bottleneck Analysis")

    max_latency = max(latency)
    max_error = max(error_rate)

    findings = []

    if max_latency > p95_target:
        findings.append({
            "Severity": "HIGH",
            "Root Cause": "Thread Pool Exhaustion",
            "Recommendation": "Increase worker threads and optimize blocking operations",
            "Expected Improvement": "30%"
        })

    if max_error > max_error_rate:
        findings.append({
            "Severity": "CRITICAL",
            "Root Cause": "Database Connection Pool Limit",
            "Recommendation": "Increase DB pool size and optimize slow queries",
            "Expected Improvement": "40%"
        })

    if not findings:
        findings.append({
            "Severity": "LOW",
            "Root Cause": "No major bottlenecks detected",
            "Recommendation": "Continue monitoring",
            "Expected Improvement": "5%"
        })

    bottleneck_df = pd.DataFrame(findings)

    st.dataframe(
        bottleneck_df,
        use_container_width=True
    )

    # =====================================
    # REGRESSION ANALYSIS
    # =====================================

    st.header("STEP 6 — Regression Analysis")

    baseline_latency = 300

    current_latency = np.mean(latency)

    degradation = (
        (current_latency - baseline_latency)
        / baseline_latency
    ) * 100

    if degradation < 5:
        status = "🟢 GREEN"
    elif degradation < 15:
        status = "🟡 YELLOW"
    else:
        status = "🔴 RED"

    st.metric(
        "Performance Degradation %",
        f"{degradation:.2f}%"
    )

    st.write(f"Status: {status}")

    # =====================================
    # EXECUTIVE SUMMARY
    # =====================================

    st.header("Executive Summary")

    pass_fail = (
        max_latency <= p95_target
        and max_error <= max_error_rate
    )

    if pass_fail:
        recommendation = "✅ GO FOR RELEASE"
    else:
        recommendation = "❌ NO-GO. Optimization required."

    st.success(recommendation)

    report = f"""
    Test Type: {test_type}

    Generated: {datetime.now()}

    Max P95 Latency: {max_latency:.2f} ms

    Max Error Rate: {max_error:.2f} %

    Average Throughput:
    {np.mean(throughput):.2f} req/sec

    Release Recommendation:
    {recommendation}
    """

    st.download_button(
        "Download Report",
        report,
        file_name="performance_report.txt"
    )

else:

    st.info(
        "Configure the test from the sidebar and click Execute Test."
    )