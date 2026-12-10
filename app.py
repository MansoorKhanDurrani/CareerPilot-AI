
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from pathlib import Path

# ==========================================
# CAREERPILOT AI — ENTERPRISE DASHBOARD
# ==========================================

API_URL = "http://localhost:5678/webhook/careerpilot-applications"
STATUS_UPDATE_URL = "http://localhost:5678/webhook/update-application-status"

st.set_page_config(
    page_title="CareerPilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- DESIGN SYSTEM ----------------

css_path = Path("assets/style.css")

if css_path.exists():
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True
    )


# ---------------- DATA CONNECTION ----------------

@st.cache_data(ttl=30)
def load_applications():

    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()

    records = response.json()

    if not isinstance(records, list):
        raise ValueError("The API response must be a list.")

    df = pd.DataFrame(records)

    if df.empty:
        return df

    required_columns = [
        "company",
        "jobTitle",
        "jobUrl",
        "daysToDeadline",
        "skillMatchScore",
        "priority",
        "match_score",
        "matching_skills",
        "missing_skills",
        "recommendation",
        "explanation",
        "applicationStatus"
    ]

    for column in required_columns:
        if column not in df.columns:
            df[column] = None

    # Clean text fields
    for column in ["company", "jobTitle", "jobUrl"]:
        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    # Remove incomplete test records
    df = df[
        (df["company"] != "") &
        (df["jobTitle"] != "")
    ].copy()

    # Normalize priority values
    priority_values = (
        df["priority"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["priority"] = priority_values.apply(
        lambda value:
            "High" if value.startswith("high")
            else "Normal" if value.startswith("normal")
            else "Unassigned"
    )

    # Convert numerical fields
    for column in [
        "daysToDeadline",
        "skillMatchScore",
        "match_score"
    ]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Clean recommendation
    df["recommendation"] = (
        df["recommendation"]
        .fillna("Pending")
        .astype(str)
        .str.strip()
        
    )
        # Clean application status
    df["applicationStatus"] = (
        df["applicationStatus"]
        .fillna("Pending")
        .astype(str)
        .str.strip()
    )

    # Convert skill arrays into readable text
    def clean_skills(value):
        if isinstance(value, list):
            return ", ".join(str(skill) for skill in value)

        if value is None:
            return ""

        if isinstance(value, float) and pd.isna(value):
            return ""

        return str(value).strip()

    for column in ["matching_skills", "missing_skills"]:
        df[column] = df[column].apply(clean_skills)

    df["explanation"] = (
        df["explanation"]
        .fillna("No explanation available.")
        .astype(str)
        .str.strip()
    )

    return df


# ---------------- HELPER FUNCTIONS ----------------

def section_heading(title, description=None):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )

    if description:
        st.markdown(
            f'<div class="section-description">{description}</div>',
            unsafe_allow_html=True
        )


def metric_card(icon, label, value, caption):
    st.markdown(
        f"""
        <div class="metric-card">
            <div style="
                display:flex;
                justify-content:space-between;
                align-items:center;
            ">
                <div class="metric-label">{label}</div>
                <div style="
                    color:#20B486;
                    font-size:19px;
                    font-weight:700;
                ">{icon}</div>
            </div>
            <div class="metric-value">{value}</div>
            <div class="metric-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter, sans-serif",
            color="#AAB8C5",
            size=11
        ),
        margin=dict(t=25, b=25, l=15, r=15),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor="#172330",
            font_color="#E8EEF4"
        )
    )
    return fig


# ---------------- LOAD APPLICATIONS ----------------

try:
    df = load_applications()

except requests.exceptions.RequestException:
    st.error(
        "Unable to connect to the n8n API. "
        "Check that n8n is running and the Dashboard API workflow is published."
    )
    st.stop()

except (ValueError, TypeError) as error:
    st.error(f"Unable to process application data: {error}")
    st.stop()


# ---------------- SIDEBAR ----------------

with st.sidebar:

    
    st.html("""
    <div style="padding: 8px 0 22px 0;">
        <div style="display:flex; align-items:center; gap:11px;">
            <div style="
                background:#176B87;
                width:38px;
                height:38px;
                border-radius:11px;
                display:flex;
                align-items:center;
                justify-content:center;
                font-size:20px;
                color:white;
            ">✦</div>
            <div>
                <div class="brand-title">CareerPilot</div>
                <div class="brand-subtitle">AI INTELLIGENCE</div>
            </div>
        </div>
    </div>
    """)

    st.divider()

    st.markdown(
        '<div class="topbar-label">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    page = st.radio(
        "Navigation",
        ["Overview", "Applications", "AI Insights"],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        '<div class="topbar-label">SYSTEM STATUS</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="
            background:#111923;
            border:1px solid #263442;
            border-radius:10px;
            padding:12px;
            margin-top:12px;
        ">
            <div style="display:flex;align-items:center;gap:8px;">
                <span style="
                    width:8px;
                    height:8px;
                    background:#20B486;
                    border-radius:50%;
                    display:inline-block;
                "></span>
                <span style="
                    color:#E8EEF4;
                    font-size:12px;
                    font-weight:600;
                ">n8n API Connected</span>
            </div>
            <div style="
                color:#8B9AAA;
                font-size:10px;
                margin-top:7px;
            ">Live application database</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    if st.button("↻  Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown(
        """
        <div style="
            position:relative;
            padding-top:30px;
            color:#657586;
            font-size:10px;
        ">
            CAREERPILOT AI<br>
            VERSION 2.0 · LOCAL
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------- PAGE HEADER ----------------

# ---------------- PAGE HEADER ----------------

page_config = {
    "Overview": {
        "label": "OVERVIEW",
        "description": "Your internship activity at a glance."
    },
    "Applications": {
        "label": "APPLICATION MANAGEMENT",
        "description": "Track, search and manage your internship opportunities."
    },
    "AI Insights": {
        "label": "AI INTELLIGENCE",
        "description": "Understand your compatibility and application readiness."
    }
}

page_label = page_config[page]["label"]
page_description = page_config[page]["description"]
st.html(f"""
<div class="topbar">
    <div>
        <div class="topbar-label">{page_label}</div>
        <div class="topbar-title">{page_description}</div>
    </div>

    <div style="
        background:rgba(32,180,134,0.10);
        border:1px solid rgba(32,180,134,0.25);
        border-radius:20px;
        padding:8px 13px;
        color:#20B486;
        font-size:11px;
        font-weight:700;
        white-space:nowrap;
    ">
        ● LIVE DATA
    </div>
</div>
""")


# ---------------- GLOBAL FILTER ----------------

filter_col, info_col = st.columns([1, 2])

with filter_col:
    priority_filter = st.selectbox(
        "Priority filter",
        ["All Priorities", "High", "Normal", "Unassigned"]
    )

with info_col:
    st.markdown(
        f"""
        <div style="
            text-align:right;
            color:#8B9AAA;
            font-size:12px;
            padding-top:29px;
        ">
            {len(df)} valid applications in your workspace
        </div>
        """,
        unsafe_allow_html=True
    )

if priority_filter == "All Priorities":
    filtered_df = df.copy()
else:
    filtered_df = df[
        df["priority"] == priority_filter
    ].copy()


# ---------------- CALCULATE METRICS ----------------

total = len(filtered_df)

high = len(
    filtered_df[filtered_df["priority"] == "High"]
)

normal = len(
    filtered_df[filtered_df["priority"] == "Normal"]
)

avg_score = filtered_df["match_score"].mean()

if pd.isna(avg_score):
    avg_score = 0

apply_count = len(
    filtered_df[
        filtered_df["recommendation"].str.lower() == "apply"
    ]
)

urgent = len(
    filtered_df[
        filtered_df["daysToDeadline"].between(0, 3)
    ]
)

# ---------------- APPLICATION STATUS METRICS ----------------

status_series = (
    filtered_df["applicationStatus"]
    .fillna("Pending")
    .astype(str)
    .str.strip()
    .replace("", "Pending")
    .str.lower()
)

pending_count = (status_series == "pending").sum()
applied_count = (status_series == "applied").sum()
interview_count = (status_series == "interview").sum()
rejected_count = (status_series == "rejected").sum()
offer_count = (status_series == "offer received").sum()



# ---------------- OVERVIEW PAGE ----------------

if page == "Overview":

    section_heading(
        "Performance Overview",
        "Monitor your application pipeline and AI compatibility."
    )

    m1, m2, m3, m4 = st.columns(4, gap="medium")
    
    with m1:
        metric_card("▦", "TOTAL APPLICATIONS", total, "Opportunities tracked")

    with m2:
        metric_card("◈", "HIGH PRIORITY", high, "Applications needing attention")

    with m3:
        metric_card("◎", "AVERAGE AI MATCH", f"{avg_score:.1f}%", "Candidate compatibility")

    
    with m4:
        metric_card("◷", "URGENT APPLICATIONS", urgent, "Deadlines within 3 days")

    st.write("")

    # ---------------- APPLICATION STATUS ANALYTICS ----------------

    section_heading(
        "Application Status Analytics",
        "Track the progress of your internship applications."
    )

    s1, s2, s3, s4, s5 = st.columns(5, gap="medium")

    with s1:
        metric_card("◷", "PENDING", pending_count, "Awaiting submission")

    with s2:
        metric_card("✓", "APPLIED", applied_count, "Applications submitted")

    with s3:
        metric_card("◎", "INTERVIEWS", interview_count, "Interview stage")

    with s4:
        metric_card("×", "REJECTED", rejected_count, "Unsuccessful applications")

    with s5:
        metric_card("★", "OFFERS RECEIVED", offer_count, "Successful applications")

    st.write("")


    chart_left, chart_right = st.columns(2, gap="large")

    with chart_left:

        section_heading(
            "Priority Distribution",
            "How your applications are classified."
        )

        if not filtered_df.empty:

            priority_counts = (
                filtered_df["priority"]
                .value_counts()
                .reset_index()
            )

            priority_counts.columns = [
                "Priority",
                "Applications"
            ]

            fig = px.pie(
                priority_counts,
                names="Priority",
                values="Applications",
                hole=0.70,
                color="Priority",
                color_discrete_map={
                    "High": "#F07878",
                    "Normal": "#176B87",
                    "Unassigned": "#64748B"
                },
                custom_data=["Priority"]
            )

            

            fig.update_traces(
                textposition="outside",
                textinfo="percent+label",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Applications: %{value}<br>"
                    "Share: %{percent}"
                    "<extra></extra>"
                ),
                marker=dict(
                    line=dict(
                        color="#111923",
                        width=3
                    )
                )
            )

            style_chart(fig)

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:
            st.info("No application data available.")

    with chart_right:

        section_heading(
            "AI Compatibility",
            "AI-generated match scores by company."
        )

        chart_df = (
    filtered_df
    .dropna(subset=["match_score"])
    .sort_values("match_score", ascending=False)
)

        if not chart_df.empty:

            fig2 = px.bar(
                chart_df,
                x="company",
                y="match_score",
                color="priority",
                text="match_score",
                hover_data={
                    "jobTitle": True,
                    "recommendation": True,
                    "match_score": ":.1f"
                },
                color_discrete_map={
                    "High": "#F07878",
                    "Normal": "#20B486",
                    "Unassigned": "#64748B"
                },
                labels={
                    "company": "Company",
                    "match_score": "AI Match Score",
                    "priority": "Priority"
                }
            )
            fig2.update_traces(
                texttemplate="%{text:.0f}%",
                textposition="outside",
                marker_line_width=0
            )

            fig2.update_yaxes(
                range=[0, 110],
                ticksuffix="%",
                gridcolor="#263442",
                zeroline=False
            )

            fig2.update_xaxes(
                gridcolor="#263442"
            )

            style_chart(fig2)

            st.plotly_chart(
                fig2,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:
            st.info("No AI match scores available.")

        
        st.write("")

    # ---------------- STATUS DISTRIBUTION CHART ----------------

    section_heading(
        "Application Status Distribution",
        "Visual breakdown of your application progress."
    )

    if not filtered_df.empty:

        status_chart_df = (
            status_series.value_counts()
            .rename_axis("Status")
            .reset_index(name="Applications")
        )

        status_chart_df["Status"] = (
            status_chart_df["Status"].str.title()
        )

        fig3 = px.pie(
            status_chart_df,
            names="Status",
            values="Applications",
            hole=0.70,
            color="Status",
            color_discrete_map={
                "Pending": "#64748B",
                "Applied": "#176B87",
                "Interview": "#20B486",
                "Rejected": "#F07878",
                "Offer Received": "#D6A84F"
            }
        )

        fig3.update_traces(
            textposition="outside",
            textinfo="percent+label",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Applications: %{value}<br>"
                "Share: %{percent}"
                "<extra></extra>"
            ),
            marker=dict(
                line=dict(
                    color="#111923",
                    width=3
                )
            )
        )

        style_chart(fig3)

        st.plotly_chart(
            fig3,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    else:
        st.info("No application data available.")

    st.write("")


    section_heading(
        "Recent Applications",
        "A quick view of your latest tracked opportunities."
    )

    if not filtered_df.empty:

        recent_columns = [
            "company",
            "jobTitle",
            "daysToDeadline",
            "priority",
            "match_score",
            "recommendation"
        ]

        st.dataframe(
            filtered_df[recent_columns],
            use_container_width=True,
            hide_index=True,
            column_config={
                "company": st.column_config.TextColumn("Company"),
                "jobTitle": st.column_config.TextColumn("Job Title"),
                "daysToDeadline": st.column_config.NumberColumn(
                    "Days Left",
                    format="%d days"
                ),
                "priority": st.column_config.TextColumn("Priority"),
                "match_score": st.column_config.ProgressColumn(
                    "AI Match",
                    format="%.1f%%",
                    min_value=0,
                    max_value=100
                ),
                "recommendation": st.column_config.TextColumn(
                    "AI Recommendation"
                )
            }
        )

    else:
        st.info("No applications match the selected filter.")


# ---------------- APPLICATIONS PAGE ----------------

elif page == "Applications":


    section_heading(
        "Your Applications",
        "Search and review all your tracked internship opportunities."
    )

    search_col, count_col = st.columns([3, 1])

    with search_col:
        search = st.text_input(
            "Search applications",
            placeholder="Search by company or job title..."
        )

    applications_df = filtered_df.copy()

    if search:
        mask = (
            applications_df["company"].str.contains(
                search,
                case=False,
                na=False
            )
            |
            applications_df["jobTitle"].str.contains(
                search,
                case=False,
                na=False
            )
        )

        applications_df = applications_df[mask]

    with count_col:
        st.metric(
            "Matching Records",
            len(applications_df)
        )

    display_columns = [
        "company",
        "jobTitle",
        "jobUrl",
        "daysToDeadline",
        "skillMatchScore",
        "priority",
        "match_score",
        "recommendation"
    ]

   
    st.dataframe(
        applications_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    
    st.write("")

    # ---------------- APPLICATION DETAILS ----------------

    section_heading(
        "Application Details",
        "Explore the complete information and AI assessment of an application."
    )

    if not applications_df.empty:

        application_ids = applications_df["id"].astype(int).tolist()

        selected_app_id = st.selectbox(
            "Select an application",
            options=application_ids,
            format_func=lambda app_id: (
                f"{applications_df.loc[applications_df['id'] == app_id, 'company'].iloc[0]}"
                f" | "
                f"{applications_df.loc[applications_df['id'] == app_id, 'jobTitle'].iloc[0]}"
                f" (ID: {app_id})"
            ),
            key="application_details_selector"
        )

        selected_app = applications_df[
            applications_df["id"] == selected_app_id
        ].iloc[0]

        details_col1, details_col2 = st.columns(2, gap="large")

        with details_col1:

            st.markdown("### Application Information")

            st.write("**Company:**", selected_app["company"])
            st.write("**Job Title:**", selected_app["jobTitle"])
            st.write("**Job URL:**", selected_app["jobUrl"])
            st.write("**Days to Deadline:**", selected_app["daysToDeadline"])
            st.write("**Priority:**", selected_app["priority"])
            st.write("**Current Status:**", selected_app["applicationStatus"])

        with details_col2:

            st.markdown("### AI Assessment")

            st.metric(
                "AI Compatibility Score",
                f"{selected_app['match_score']}%"
                if pd.notna(selected_app["match_score"])
                else "Not Available"
            )

            st.write(
                "**Original Skill Match:**",
                selected_app["skillMatchScore"]
            )

            st.write(
                "**Recommendation:**",
                selected_app["recommendation"]
            )

        st.write("")

        skills_col1, skills_col2 = st.columns(2, gap="large")

        with skills_col1:

            st.markdown("### Matching Skills")
            st.write(selected_app["matching_skills"])

        with skills_col2:

            st.markdown("### Missing Skills")
            st.write(selected_app["missing_skills"])

        st.markdown("### AI Explanation")
        st.info(selected_app["explanation"])

    else:
        st.info("No application details available.")

    st.write("")

    # ---------------- APPLICATION STATUS TRACKING ----------------


    section_heading(
        "Application Status Tracking",
        "Update and monitor the progress of each internship application."
    )

    status_options = [
        "Pending",
        "Applied",
        "Interview",
        "Rejected",
        "Offer Received"
    ]

    if not applications_df.empty:

        for _, row in applications_df.iterrows():

            app_id = int(row["id"])

            status_col, button_col = st.columns([3, 1])

            with status_col:

                current_status = row["applicationStatus"]

                if current_status not in status_options:
                    current_status = "Pending"

                selected_status = st.selectbox(
                    f"{row['company']} | {row['jobTitle']} (ID: {app_id})",
                    options=status_options,
                    index=status_options.index(current_status),
                    key=f"status_{app_id}"
                )

            with button_col:

                st.write("")
                st.write("")

                if st.button(
                    "Save Status",
                    key=f"save_status_{app_id}",
                    use_container_width=True
                ):

                    try:

                        response = requests.post(
                            STATUS_UPDATE_URL,
                            json={
                                "id": app_id,
                                "applicationStatus": selected_status
                            },
                            timeout=10
                        )

                        response.raise_for_status()

                        result = response.json()

                        if result.get("success"):

                            st.success(
                                f"Status updated: {selected_status}"
                            )

                            load_applications.clear()
                            st.rerun()

                        else:
                            st.error("Status update was not successful.")

                    except requests.RequestException as error:

                        st.error(
                            f"Could not update application status: {error}"
                        )

    else:
        st.info("No applications available for status tracking.")

    st.write("")


    csv = applications_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "↓  Export Applications",
        data=csv,
        file_name="careerpilot_applications.csv",
        mime="text/csv"
    )


# ---------------- AI INSIGHTS PAGE ----------------

elif page == "AI Insights":

    section_heading(
        "AI Intelligence Center",
        "Explore your compatibility scores, recommendations and skill coverage."
    )

    if filtered_df.empty:

        st.info("No applications available for AI analysis.")

    else:

        insight_col1, insight_col2 = st.columns(2, gap="large")

        with insight_col1:

            section_heading(
                "Compatibility Summary",
                "Average AI match across selected applications."
            )

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">AVERAGE MATCH SCORE</div>
                    <div class="metric-value">{avg_score:.1f}%</div>
                    <div class="metric-caption">
                        Across {total} tracked applications
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with insight_col2:

            section_heading(
                "Application Readiness",
                "AI recommendations to help guide your decisions."
            )

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">RECOMMENDED TO APPLY</div>
                    <div class="metric-value">{apply_count}</div>
                    <div class="metric-caption">
                        Applications receiving an Apply recommendation
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")

        # ---------------- SKILL GAP ANALYSIS ----------------

        section_heading(
            "Skill Gap Analysis",
            "Identify the skills most frequently missing across your opportunities."
        )

        missing_skill_list = []

        for skills in filtered_df["missing_skills"].dropna():
            if isinstance(skills, list):
                missing_skill_list.extend(skills)
            elif isinstance(skills, str):
                missing_skill_list.extend(
                    skill.strip()
                    for skill in skills.split(",")
                    if skill.strip()
                )

        if missing_skill_list:

            skill_gap_df = (
                pd.Series(missing_skill_list)
                .value_counts()
                .reset_index()
            )

            skill_gap_df.columns = [
                "Skill",
                "Missing Count"
            ]

            skill_gap_df = skill_gap_df.head(10)

            fig3 = px.bar(
                skill_gap_df.sort_values(
                    "Missing Count",
                    ascending=True
                ),
                x="Missing Count",
                y="Skill",
                orientation="h",
                text="Missing Count",
                labels={
                    "Missing Count": "Number of Opportunities",
                    "Skill": "Missing Skill"
                }
            )

            fig3.update_traces(
                textposition="outside",
                marker_line_width=0
            )

            fig3.update_layout(
                xaxis=dict(
                    gridcolor="#263442",
                    zeroline=False
                ),
                yaxis=dict(
                    gridcolor="rgba(0,0,0,0)"
                )
            )

            style_chart(fig3)

            st.plotly_chart(
                fig3,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:
            st.success(
                "No missing skills identified in the selected applications."
            )

        st.write("")


        # ---------------- RECOMMENDATION ANALYTICS ----------------

        section_heading(
            "Recommendation Analytics",
            "Understand how AI evaluates your internship opportunities."
        )

        recommendation_counts = (
            filtered_df["recommendation"]
            .fillna("Not Available")
            .value_counts()
            .reset_index()
        )

        recommendation_counts.columns = [
            "Recommendation",
            "Applications"
        ]

        rec_col1, rec_col2 = st.columns(2, gap="large")

        with rec_col1:

            st.metric(
                "Recommended to Apply",
                apply_count
            )

        with rec_col2:

            st.metric(
                "Not Recommended",
                int(
                    (
                        filtered_df["recommendation"]
                        .str.strip()
                        .str.lower()
                        == "do not apply"
                    ).sum()
                )
            )

        fig4 = px.pie(
            recommendation_counts,
            names="Recommendation",
            values="Applications",
            hole=0.65,
            color="Recommendation",
            color_discrete_map={
                "Apply": "#20B486",
                "Do Not Apply": "#F07878",
                "Not Available": "#64748B"
            }
        )

        fig4.update_traces(
            textposition="outside",
            textinfo="percent+label",
            marker=dict(
                line=dict(
                    color="#111923",
                    width=3
                )
            )
        )

        style_chart(fig4)

        st.plotly_chart(
            fig4,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.write("")


        section_heading(
            "AI Match Ranking",
            "Internship opportunities ranked by AI compatibility."
        )

        ranking_df = (
            filtered_df
            .dropna(subset=["match_score"])
            .sort_values(
                "match_score",
                ascending=False
            )
        )

        if not ranking_df.empty:

            ranking_display = ranking_df[
                ["company", "jobTitle", "match_score", "recommendation"]
            ].copy()

            ranking_display.columns = [
                "Company",
                "Job Title",
                "AI Match",
                "Recommendation"
            ]

            st.dataframe(
                ranking_display,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Company": st.column_config.TextColumn(
                        "Company"
                    ),
                    "Job Title": st.column_config.TextColumn(
                        "Job Title"
                    ),
                    "AI Match": st.column_config.ProgressColumn(
                        "AI Compatibility",
                        format="%.1f%%",
                        min_value=0,
                        max_value=100
                    ),
                    "Recommendation": st.column_config.TextColumn(
                        "AI Recommendation"
                    )
                }
            )

        else:
            st.info("No AI match scores available.")

        st.write("")

        section_heading(
            "AI Recommendations",
            "Review the AI's assessment for each opportunity."
        )

        # ---------------- DETAILED AI ASSESSMENTS ----------------

        
        assessment_df = filtered_df[
            filtered_df["match_score"].notna()
            & filtered_df["recommendation"]
                .fillna("")
                .astype(str)
                .str.strip()
                .str.lower()
                .isin(["apply", "do not apply"])
            & filtered_df["matching_skills"]
                .fillna("")
                .astype(str)
                .str.strip()
                .ne("")
            & filtered_df["explanation"]
                .fillna("")
                .astype(str)
                .str.strip()
                .ne("")
                & filtered_df["explanation"]
                    .fillna("")
                    .astype(str)
                    .str.strip()
                    .ne("No explanation available.")
        ]

        if assessment_df.empty:
            st.info("No complete AI assessments available.")

        else:
            for _, row in assessment_df.iterrows():


                title = f"{row['company']} | {row['jobTitle']}"

                with st.expander(title):

                    score_col, recommendation_col = st.columns(2)

                    score = row["match_score"]

                    with score_col:
                        st.markdown("**AI COMPATIBILITY**")

                        if pd.notna(score):
                            st.metric("Match Score", f"{score:.1f}%")
                            st.progress(
                                max(0.0, min(float(score) / 100, 1.0))
                            )
                        else:
                            st.metric("Match Score", "Not available")

                    with recommendation_col:
                        st.markdown("**AI RECOMMENDATION**")

                        recommendation = str(row["recommendation"]).strip()

                        if recommendation.lower() == "apply":
                            st.success("✓ Recommended to Apply")
                        elif recommendation.lower() == "do not apply":
                            st.error("✕ Not Recommended")
                        else:
                            st.info("Recommendation unavailable")

                    st.divider()

                    st.markdown("**AI ASSESSMENT**")

                    explanation = row["explanation"]

                    if pd.notna(explanation) and str(explanation).strip():
                        st.write(explanation)
                    else:
                        st.caption("No AI explanation available.")

                    st.divider()

                    matching = row["matching_skills"]
                    missing = row["missing_skills"]

                    if isinstance(matching, str):
                        matching = [
                            skill.strip()
                            for skill in matching.split(",")
                            if skill.strip()
                        ]
                    elif not isinstance(matching, list):
                        matching = []

                    if isinstance(missing, str):
                        missing = [
                            skill.strip()
                            for skill in missing.split(",")
                            if skill.strip()
                        ]
                    elif not isinstance(missing, list):
                        missing = []

                    skill_col1, skill_col2 = st.columns(2, gap="large")

                    with skill_col1:
                        st.markdown("**✓ MATCHING SKILLS**")

                        if matching:
                            for skill in matching:
                                st.markdown(f"- {skill}")
                        else:
                            st.caption("No matching skills identified.")

                    with skill_col2:
                        st.markdown("**＋ MISSING SKILLS**")

                        if missing:
                            for skill in missing:
                                st.markdown(f"- {skill}")
                        else:
                            st.caption("No missing skills identified.")

                    job_url = row["jobUrl"]

                    if pd.notna(job_url) and str(job_url).startswith(
                        ("http://", "https://")
                    ):
                        st.write("")
                        st.link_button(
                            "Open Internship Application ↗",
                            str(job_url)
                        )

# ---------------- FOOTER ----------------

st.divider()


st.markdown(
    """
    <div style="
        display:flex;
        justify-content:space-between;
        color:#657586;
        font-size:10px;
        padding:5px 0 15px 0;
    ">
        <span>CAREERPILOT AI · INTERNSHIP INTELLIGENCE PLATFORM</span>
        <span>POWERED BY n8n & LOCAL AI</span>
    </div>
    """,
    unsafe_allow_html=True
)
