
import html
import socket
import streamlit as st
from auth import init_auth_state, login_user, logout_user, verify_credentials


# PAGE CONFIG
st.set_page_config(
    page_title="CloudVault",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_auth_state(st.session_state)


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

/* Modern Login Experience */
.login-brand-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.82);
    border: 1px solid #DCE7F5;
    border-radius: 999px;
    padding: 6px 14px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.6px;
    color: #426B9B;
    margin-bottom: 18px;
    box-shadow: 0 4px 14px rgba(66, 107, 155, 0.06);
}

.login-headline {
    font-size: 40px;
    line-height: 1.15;
    font-weight: 800;
    color: #243B58;
    margin-bottom: 14px;
    letter-spacing: -0.02em;
}

.login-headline span {
    background: linear-gradient(120deg, #3E6CA3, #6B8ED6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.login-lead {
    font-size: 15.5px;
    line-height: 1.6;
    color: #5E718A;
    margin-bottom: 24px;
    max-width: 480px;
}

.login-feature {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    background: rgba(255, 255, 255, 0.72);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(227, 234, 245, 0.95);
    border-radius: 16px;
    padding: 14px 16px;
    margin-bottom: 12px;
    box-shadow: 0 6px 18px rgba(70, 100, 140, 0.04);
}

.login-feature-icon {
    width: 38px;
    height: 38px;
    min-width: 38px;
    border-radius: 11px;
    background: linear-gradient(135deg, #E8F1FF, #EDF7F4);
    border: 1px solid #DCE7F5;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
}

.login-feature-title {
    font-size: 14px;
    font-weight: 700;
    color: #2E486B;
    margin-bottom: 2px;
}

.login-feature-desc {
    font-size: 13px;
    color: #6B7E96;
    line-height: 1.45;
}

.login-card-header {
    margin-bottom: 18px;
}

.login-card-badge {
    width: 46px;
    height: 46px;
    border-radius: 14px;
    background: linear-gradient(135deg, #4E78AD, #789BC8);
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    margin-bottom: 14px;
    box-shadow: 0 10px 22px rgba(78, 120, 173, 0.25);
}

.login-card-title {
    font-size: 24px;
    font-weight: 750;
    color: #243B58;
    margin-bottom: 4px;
}

.login-card-subtitle {
    font-size: 13.5px;
    color: #71849C;
    margin-bottom: 0;
}

.login-privacy-note {
    text-align: center;
    font-size: 12px;
    color: #7A8CA3;
    margin-top: 14px;
    padding-top: 12px;
    border-top: 1px solid #EEF3FA;
}

.user-pill {
    background: rgba(255, 255, 255, 0.78);
    border: 1px solid #DCE6F3;
    border-radius: 12px;
    padding: 10px 12px;
    margin-bottom: 10px;
}

.user-pill-label {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #789BC8;
    font-weight: 700;
}

.user-pill-name {
    font-size: 15px;
    font-weight: 700;
    color: #2E486B;
}

</style>
""", unsafe_allow_html=True)


def render_login_page():
    st.markdown("""
    <style>
    [data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 18%, rgba(168, 220, 203, 0.34) 0%, transparent 38%),
            radial-gradient(circle at 88% 14%, rgba(154, 184, 238, 0.36) 0%, transparent 40%),
            radial-gradient(circle at 75% 86%, rgba(206, 198, 250, 0.30) 0%, transparent 42%),
            #F4F8FD;
    }

    .block-container {
        max-width: 1060px;
        padding-top: 3.2rem;
        padding-bottom: 2.5rem;
    }

    [data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.94);
        border: 1px solid #E2EBF6;
        border-radius: 24px;
        padding: 2rem 2rem 1.75rem 2rem;
        box-shadow: 0 24px 60px rgba(48, 75, 112, 0.10);
    }

    [data-testid="stForm"] [data-testid="stTextInput"] input {
        background: #F8FAFD;
        border: 1px solid #DCE6F3;
        border-radius: 12px;
        padding: 0.65rem 0.85rem;
        color: #243B58;
    }

    [data-testid="stForm"] [data-testid="stTextInput"] input:focus {
        border-color: #789BC8;
        box-shadow: 0 0 0 3px rgba(120, 155, 200, 0.18);
    }

    [data-testid="stFormSubmitButton"] button {
        background: linear-gradient(135deg, #4E78AD, #789BC8) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        height: 46px !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        margin-top: 6px;
        box-shadow: 0 10px 22px rgba(78, 120, 173, 0.22);
        transition: all 0.2s ease;
    }

    [data-testid="stFormSubmitButton"] button:hover {
        background: linear-gradient(135deg, #41689B, #6489BA) !important;
        transform: translateY(-1px);
        box-shadow: 0 14px 26px rgba(78, 120, 173, 0.28);
    }
    </style>
    """, unsafe_allow_html=True)

    left_col, right_col = st.columns([1.12, 1], gap="large")

    with left_col:
        st.markdown("""
        <div style="padding-top: 0.75rem;">
            <div class="login-brand-pill">☁️ CLOUDVAULT · PRIVACY SUITE</div>
            <div class="login-headline">
                Detect leaks before they <span>reach the cloud.</span>
            </div>
            <p class="login-lead">
                Scan documents for sensitive personal identifiers locally and track anonymized risk insights without storing personal details in Supabase.
            </p>
            <div class="login-feature">
                <div class="login-feature-icon">🛡️</div>
                <div>
                    <div class="login-feature-title">Zero Personal Info in Supabase</div>
                    <div class="login-feature-desc">Emails, phone numbers, Aadhaar numbers, and document contents are never saved to the cloud database.</div>
                </div>
            </div>
            <div class="login-feature">
                <div class="login-feature-icon">⚡</div>
                <div>
                    <div class="login-feature-title">Instant Redaction &amp; Risk Scoring</div>
                    <div class="login-feature-desc">Inspect TXT, PDF, and DOCX files and download masked versions straight from your session.</div>
                </div>
            </div>
            <div class="login-feature">
                <div class="login-feature-icon">📊</div>
                <div>
                    <div class="login-feature-title">Clean Cloud Analytics</div>
                    <div class="login-feature-desc">Monitor scan activity, risk distribution, and finding counts from one modern dashboard.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with right_col:
        with st.form("login_form", clear_on_submit=False):
            st.markdown("""
            <div class="login-card-header">
                <div class="login-card-badge">🔐</div>
                <div class="login-card-title">Welcome back</div>
                <p class="login-card-subtitle">Sign in to access your CloudVault workspace</p>
            </div>
            """, unsafe_allow_html=True)

            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Sign In to CloudVault →",
                use_container_width=True
            )

            if submitted:
                if not username.strip() or not password:
                    st.warning("Please enter both your username and password.")
                elif verify_credentials(username, password):
                    login_user(st.session_state, username)
                    st.rerun()
                else:
                    st.error("Invalid username or password. Please try again.")

            st.markdown("""
            <div class="login-privacy-note">
                🔒 Local authentication · No email, phone, or Aadhaar stored in Supabase
            </div>
            """, unsafe_allow_html=True)


if not st.session_state.get("authenticated", False):
    render_login_page()
    st.stop()


import pandas as pd
import plotly.express as px
from detector import scan_text
from file_reader import read_file
from supabase_client import supabase


# DATABASE
def get_reports():
    """Load scan history metadata from Supabase."""
    response = (
        supabase.table("scan_reports")
        .select("id, file_name, scan_date, total_findings, risk_level")
        .order("scan_date", desc=True)
        .execute()
    )
    return response.data or []


def format_cloud_error(error):
    cause = error
    while cause is not None:
        if isinstance(cause, socket.gaierror) or "getaddrinfo failed" in str(cause).lower():
            return (
                "The Supabase project URL could not be resolved. In Supabase, "
                "open Project Settings > API and copy the Project URL into "
                "SUPABASE_URL in your .env file, then restart Streamlit."
            )
        cause = cause.__cause__ or cause.__context__
    return str(error)


# SIDEBAR
with st.sidebar:

    st.markdown("# ☁️ CloudVault")
    st.caption("PERSONAL DATA DETECTOR")

    current_user = html.escape(st.session_state.get("username") or "User")
    st.markdown(f"""
    <div class="user-pill">
        <div class="user-pill-label">Signed in as</div>
        <div class="user-pill-name">👤 {current_user}</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Sign Out", use_container_width=True):
        logout_user(st.session_state)
        st.rerun()

    st.divider()

    page = st.radio(
        "MENU",
        ["Dashboard", "Scan Document", "Cloud History"],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("☁️ **Cloud Storage**")
    st.caption("Supabase configured · Zero-PII mode")


# DASHBOARD
if page == "Dashboard":

    st.markdown(f"""
    <div class="hero">
        <div class="eyebrow">YOUR WORKSPACE</div>
        <div class="hero-title">Welcome to CloudVault, {current_user} ☁️</div>
        <p class="hero-subtitle">
            Your cloud document activity at a glance.
        </p>
    </div>
    """, unsafe_allow_html=True)

    try:
        reports = get_reports()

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

            df = pd.DataFrame(reports)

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
                        "file_name",
                        "scan_date",
                        "total_findings",
                        "risk_level"
                    ]
                ].head(5),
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
        st.caption(format_cloud_error(e))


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

                st.success("Document scan completed!")

                try:
                    # Save only privacy-safe summary metadata. Document text and
                    # personal details remain local and are never sent to Supabase.
                    report = {
                        "file_name": uploaded_file.name,
                        "total_findings": result["total_findings"],
                        "risk_level": result["risk_level"],
                    }
                    supabase.table("scan_reports").insert(report).execute()
                    st.caption("Privacy-safe scan metadata saved to cloud.")
                except Exception as save_error:
                    st.warning("The scan completed, but cloud history could not be updated.")
                    st.caption(format_cloud_error(save_error))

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
        reports = get_reports()

        if reports:

            history = pd.DataFrame(reports)

            search = st.text_input(
                "🔎 Search documents",
                placeholder="Enter file name..."
            )

            if search:
                history = history[
                    history["file_name"].str.contains(
                        search,
                        case=False,
                        na=False
                    )
                ]

            st.caption(f"{len(history)} reports found")

            st.dataframe(
                history[
                    [
                        "file_name",
                        "scan_date",
                        "total_findings",
                        "risk_level"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download History",
                data=history[
                    [
                        "file_name",
                        "scan_date",
                        "total_findings",
                        "risk_level"
                    ]
                ].to_csv(index=False),
                file_name="cloud_scan_history.csv",
                mime="text/csv"
            )

        else:
            st.info("No reports stored yet.")

    except Exception as e:
        st.error("Unable to retrieve cloud history.")
        st.caption(format_cloud_error(e))


# FOOTER
st.markdown("""
<div class="footer">
    CloudVault · Cloud-Based Personal Data Leak Detector
</div>
""", unsafe_allow_html=True)
