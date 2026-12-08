
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
from detector import scan_text
from file_reader import read_file
from supabase_client import supabase
from auth import require_login, logout


# PAGE CONFIG
st.set_page_config(
    page_title="CloudVault",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# LIGHT THEME DESIGN
st.markdown("""
<style>

/* Overall page */
.stApp {
    background: #F5F8FC;
    color: #26364A;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #EDF4FF, #F2F0FC);
    border-right: 1px solid #E3EAF5;
}

[data-testid="stSidebar"] * {
    color: #344765;
}

[data-testid="stSidebar"] h1 {
    color: #426B9B !important;
}

/* Headings */
h1, h2, h3 {
    color: #304B70 !important;
    font-weight: 700 !important;
}

/* Paragraphs */
p {
    color: #718096;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E8EDF5;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 4px 15px rgba(70, 100, 140, 0.05);
}

[data-testid="stMetricLabel"] {
    color: #77869B !important;
}

[data-testid="stMetricValue"] {
    color: #426B9B !important;
    font-weight: 700;
}

/* Buttons */
.stButton > button {
    background: #789BC8;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #5E83B5;
    color: white;
    border: none;
}

/* Download button */
.stDownloadButton > button {
    background: #E5F3EF;
    color: #397D6B;
    border: 1px solid #CDE7DE;
    border-radius: 10px;
}

/* Upload area */
[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 1.5px dashed #B9CDE8;
    border-radius: 16px;
    padding: 18px;
}

/* Data tables */
[data-testid="stDataFrame"] {
    border: 1px solid #E8EDF5;
    border-radius: 12px;
}

/* Text area */
.stTextArea textarea {
    background: #FFFFFF;
    border: 1px solid #E3EAF5;
    border-radius: 10px;
}

/* Radio navigation */
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 7px 4px;
    font-size: 15px;
}

/* Hero */
.hero {
    background: linear-gradient(120deg, #E6F1FF, #F0EDFF, #E7F6F2);
    border: 1px solid #E3EAF5;
    border-radius: 20px;
    padding: 28px 30px;
    margin-bottom: 28px;
}

.hero-title {
    font-size: 29px;
    font-weight: 750;
    color: #36577F;
    margin-bottom: 5px;
}

.hero-subtitle {
    font-size: 14px;
    color: #78899F;
    margin-bottom: 0;
}

/* Small labels */
.eyebrow {
    color: #789BC8;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

/* Footer */
.footer {
    text-align: center;
    color: #A0AEC0;
    font-size: 12px;
    padding: 25px 0 5px;
}

</style>
""", unsafe_allow_html=True)


# AUTHENTICATION
current_user = require_login()


# DATABASE
def get_reports(user_id):
    response = (
        supabase.table("scan_reports")
        .select("file_type,total_findings,risk_level,detected_types,scan_date")
        .eq("user_id", user_id)
        .order("scan_date", desc=True)
        .execute()
    )
    return response.data


def add_scan_labels(df):
    df = df.copy()
    total = len(df)
    df.insert(0, "scan", [f"Scan {total - i}" for i in range(total)])
    df["file_type"] = df["file_type"].fillna("unknown").str.upper()
    return df


def get_file_type(file_name):
    extension = Path(file_name).suffix.lower().lstrip(".")
    return extension if extension in {"txt", "pdf", "docx"} else "unknown"


# SIDEBAR
with st.sidebar:

    st.markdown("# ☁️ CloudVault")
    st.caption("PERSONAL DATA DETECTOR")

    st.divider()

    page = st.radio(
        "MENU",
        ["Dashboard", "Scan Document", "Cloud History"],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("☁️ **Cloud Storage**")
    st.caption("Supabase connected")

    st.divider()

    st.caption(f"Signed in as **{current_user['username']}**")
    st.button("Logout", on_click=logout, width="stretch")


# DASHBOARD
if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">YOUR WORKSPACE</div>
        <div class="hero-title">Welcome to CloudVault ☁️</div>
        <p class="hero-subtitle">
            Your cloud document activity at a glance.
        </p>
    </div>
    """, unsafe_allow_html=True)

    try:
        reports = get_reports(current_user["id"])

        # Main statistics
        total_scans = len(reports)

        total_findings = sum(
            report["total_findings"] or 0
            for report in reports
        )

        high_risk = sum(
            1 for report in reports
            if report["risk_level"] == "High"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("☁️ Total Scans", total_scans)
        col2.metric("🔎 Data Findings", total_findings)
        col3.metric("📄 High Risk Files", high_risk)

        st.write("")
        st.divider()

        # Prepare chart data
        if reports:

            df = add_scan_labels(pd.DataFrame(reports))

            df["scan_date"] = pd.to_datetime(
                df["scan_date"], errors="coerce", utc=True
            )

            df = df.dropna(subset=["scan_date"])

            # Convert dates for daily grouping
            df["scan_day"] = (
                df["scan_date"]
                .dt.tz_convert("Asia/Kolkata")
                .dt.date
            )

            st.subheader("📊 Cloud Analytics")

            # Daily scan activity
            daily_scans = (
                df.groupby("scan_day")
                .size()
                .reset_index(name="Scans")
            )

            # Risk distribution
            risk_order = ["Low", "Medium", "High"]

            risk_counts = (
                df["risk_level"]
                .value_counts()
                .reindex(risk_order, fill_value=0)
                .reset_index()
            )

            risk_counts.columns = ["Risk Level", "Documents"]

            # First chart row
            chart1, chart2 = st.columns([1.5, 1])

            with chart1:

                st.markdown("#### Scan Activity")

                fig_activity = px.area(
                    daily_scans,
                    x="scan_day",
                    y="Scans",
                    markers=True,
                    color_discrete_sequence=["#829FCB"]
                )

                fig_activity.update_traces(
                    fillcolor="rgba(130, 159, 203, 0.18)",
                    line=dict(width=3),
                    marker=dict(size=8)
                )

                fig_activity.update_layout(
                    height=320,
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                    margin=dict(l=10, r=10, t=20, b=10),
                    showlegend=False,
                    xaxis_title="Scan Date",
                    yaxis_title="Number of Scans",
                    font=dict(color="#718096"),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(
                        gridcolor="#EDF1F7",
                        rangemode="tozero"
                    )
                )

                st.plotly_chart(
                    fig_activity,
                    use_container_width=True
                )

            with chart2:

                st.markdown("#### Risk Distribution")

                fig_risk = px.pie(
                    risk_counts,
                    names="Risk Level",
                    values="Documents",
                    hole=0.65,
                    color="Risk Level",
                    color_discrete_map={
                        "Low": "#A8DCCB",
                        "Medium": "#F5D59A",
                        "High": "#EBA9B5"
                    }
                )

                fig_risk.update_traces(
                    textposition="inside",
                    textinfo="percent",
                    marker=dict(
                        line=dict(color="white", width=4)
                    )
                )

                fig_risk.update_layout(
                    height=320,
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                    margin=dict(l=10, r=10, t=20, b=10),
                    legend=dict(
                        orientation="h",
                        y=-0.12,
                        x=0.5,
                        xanchor="center"
                    ),
                    font=dict(color="#718096")
                )

                st.plotly_chart(
                    fig_risk,
                    use_container_width=True
                )

            # Detected data types
            st.divider()
            st.subheader("🔍 Detected Data Categories")

            type_counts = {}

            for report in reports:

                for data_type in report.get("detected_types") or []:

                    type_counts[data_type] = (
                        type_counts.get(data_type, 0) + 1
                    )

            if type_counts:

                type_df = pd.DataFrame(
                    list(type_counts.items()),
                    columns=["Data Type", "Occurrences"]
                )

                type_df = type_df.sort_values(
                    "Occurrences", ascending=True
                )

                fig_types = px.bar(
                    type_df,
                    x="Occurrences",
                    y="Data Type",
                    orientation="h",
                    text="Occurrences",
                    color="Occurrences",
                    color_continuous_scale=[
                        "#DCE8FA",
                        "#AFC5E8",
                        "#829FCB",
                        "#789BC8"
                    ]
                )

                fig_types.update_traces(
                    textposition="outside",
                    marker_line_width=0
                )

                fig_types.update_layout(
                    height=300,
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                    margin=dict(l=10, r=35, t=20, b=10),
                    showlegend=False,
                    coloraxis_showscale=False,
                    xaxis_title="Number of Occurrences",
                    yaxis_title="",
                    font=dict(color="#718096"),
                    xaxis=dict(
                        gridcolor="#EDF1F7",
                        rangemode="tozero"
                    ),
                    yaxis=dict(showgrid=False)
                )

                st.plotly_chart(
                    fig_types,
                    use_container_width=True
                )

            else:
                st.info("No detected data categories available yet.")

            # Recent activity
            st.divider()
            st.subheader("Recent Cloud Activity")

            st.dataframe(
                df[
                    [
                        "scan",
                        "file_type",
                        "scan_date",
                        "total_findings",
                        "risk_level"
                    ]
                ].head(5).rename(columns={
                    "scan": "Scan",
                    "file_type": "Type",
                    "scan_date": "Scan Date",
                    "total_findings": "Findings",
                    "risk_level": "Risk Level"
                }),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "Your cloud dashboard is ready. "
                "Scan your first document to see analytics."
            )

    except Exception as e:

        st.error("Unable to load cloud dashboard.")
        st.caption(str(e))


# SCAN DOCUMENT
elif page == "Scan Document":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">DOCUMENT PROCESSING</div>
        <div class="hero-title">Scan Your Document</div>
        <p class="hero-subtitle">
            Upload a file to detect and mask personal information.
        </p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["txt", "pdf", "docx"]
    )

    if uploaded_file:

        st.success(
            f"Selected: {uploaded_file.name} "
            f"({uploaded_file.size:,} bytes)"
        )

        if st.button(
            "☁️ Scan & Save to Cloud",
            use_container_width=True
        ):

            try:
                with st.spinner("Processing document..."):

                    document_text = read_file(uploaded_file)

                    result = scan_text(document_text)

                    findings = result["findings"]

                    detected_types = list({
                        item["type"] for item in findings
                    })

                    report = {
                        "user_id": current_user["id"],
                        "file_type": get_file_type(uploaded_file.name),
                        "total_findings": result["total_findings"],
                        "risk_level": result["risk_level"],
                        "detected_types": detected_types
                    }

                    supabase.table("scan_reports").insert(
                        report
                    ).execute()

                st.success("Scan completed and saved to cloud!")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Total Findings",
                    result["total_findings"]
                )

                col2.metric(
                    "Risk Level",
                    result["risk_level"]
                )

                st.subheader("Detected Information")

                if findings:
                    st.dataframe(
                        pd.DataFrame(findings),
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("No sensitive information detected.")

                st.subheader("Masked Preview")

                st.text_area(
                    "Protected content",
                    result["masked_text"],
                    height=200
                )

                st.download_button(
                    "Download Masked Report",
                    data=result["masked_text"],
                    file_name="masked_report.txt",
                    mime="text/plain"
                )

            except Exception as e:
                st.error("Document processing failed.")
                st.caption(str(e))


# CLOUD HISTORY
elif page == "Cloud History":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">CLOUD DATABASE</div>
        <div class="hero-title">Your Scan History</div>
        <p class="hero-subtitle">
            All your saved reports in one place.
        </p>
    </div>
    """, unsafe_allow_html=True)

    try:
        reports = get_reports(current_user["id"])

        if reports:

            history = add_scan_labels(pd.DataFrame(reports))

            filter_left, filter_right = st.columns(2)

            risk_filter = filter_left.multiselect(
                "🔎 Filter by risk level",
                ["Low", "Medium", "High"]
            )

            type_options = sorted({
                data_type
                for types in history["detected_types"]
                for data_type in (types or [])
            })

            type_filter = filter_right.multiselect(
                "🔎 Filter by detected data type",
                type_options
            )

            if risk_filter:
                history = history[
                    history["risk_level"].isin(risk_filter)
                ]

            if type_filter:
                history = history[
                    history["detected_types"].apply(
                        lambda types: any(
                            item in (types or [])
                            for item in type_filter
                        )
                    )
                ]

            history = history.assign(
                data_types=history["detected_types"].apply(
                    lambda types: ", ".join(types or [])
                )
            )

            history_view = history[
                [
                    "scan",
                    "file_type",
                    "scan_date",
                    "total_findings",
                    "risk_level",
                    "data_types"
                ]
            ].rename(columns={
                "scan": "Scan",
                "file_type": "Type",
                "scan_date": "Scan Date",
                "total_findings": "Findings",
                "risk_level": "Risk Level",
                "data_types": "Detected Data Types"
            })

            st.caption(f"{len(history_view)} reports found")

            st.dataframe(
                history_view,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download History",
                data=history_view.to_csv(index=False),
                file_name="cloud_scan_history.csv",
                mime="text/csv"
            )

        else:
            st.info("No reports stored yet.")

    except Exception as e:
        st.error("Unable to retrieve cloud history.")
        st.caption(str(e))


# FOOTER
st.markdown("""
<div class="footer">
    CloudVault · Cloud-Based Personal Data Leak Detector
</div>
""", unsafe_allow_html=True)
