
import streamlit as st
import json
import pandas as pd
from groq import Groq

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ReqAnalyzer AI | Hospital",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #2563EB;
    }

    .subtitle {
        color: #64748b;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.08);
        padding: 15px;
        border-radius: 10px;
        border: 1px solid rgba(128,128,128,0.15);
    }

    .section-heading {
        font-size: 21px;
        font-weight: 650;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("🏥 ReqAnalyzer AI")
    st.caption("Hospital Requirement Analysis Platform")

    st.divider()

    st.subheader("⚙️ Configuration")

    api_key = st.text_input(
        "Groq API Key",
        type="password",
        help="Get your API key from console.groq.com"
    )

    model = "openai/gpt-oss-120b"

    st.text_input(
        "AI Model",
        value=model,
        disabled=True
    )

    st.caption("Powered by Groq API")

    st.divider()

    st.subheader("📌 Analysis Modules")

    st.checkbox("Business Requirements Document", value=True,
                disabled=True)

    st.checkbox("Functional Requirements", value=True,
                disabled=True)

    st.checkbox("Non-Functional Requirements", value=True,
                disabled=True)

    st.checkbox("User Stories", value=True,
                disabled=True)

    st.checkbox("Conflict Detection", value=True,
                disabled=True)

    st.checkbox("Traceability Matrix", value=True,
                disabled=True)

    st.divider()

    st.caption("Version 2.0 | Python + Streamlit + Groq")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">AI-Powered Requirement Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Transform unstructured stakeholder '
    'communication into structured business documentation.</div>',
    unsafe_allow_html=True
)

st.write("")

# --------------------------------------------------
# SAMPLE DATA
# --------------------------------------------------

SAMPLE_DATA = """
MEETING NOTES:

Dr. Mehta said 10-12 patients out of 40-50 do not show up daily.
Ramesh said 2 patients were given the same appointment slot once.
Priya said the app should be available in Hindi because elderly
patients cannot use English apps.

Mrs. Verma said the application must launch in 2 months.
The budget is limited.
Dr. Mehta said patient data must be secure.
Insurance requirements were missed.

EMAIL FROM ADMIN:

Patients should book appointments online.
Payment should support UPI and Cards.
Send reminders one day before and on the same day morning.
Admin should be able to add and remove doctors.
The application should be fast and should not hang.
Language: English or Hindi? Decision pending.
AI chatbot requested, but cost needs discussion.

WHATSAPP CHAT:

Patient paid but booking was not confirmed.
Money was deducted.
Duplicate booking happened with the same name.
Keep 2 slots reserved for emergency cases.
What happens if there is no internet?
Daily Excel report required:
- Patients attended
- Cancellations
- Total collection

CALL TRANSCRIPT:

Normal patient appointment: 10 minutes.
New patient appointment: 15-20 minutes.
If patient arrives more than 10 minutes late, action is unclear.

Cancellation:
Up to 2 hours before appointment: Full refund.
After that: 50% or no refund? Confirmation required.

Doctor wants notifications on WhatsApp instead of SMS.
"""


# --------------------------------------------------
# INPUT SECTION
# --------------------------------------------------

st.divider()

st.markdown(
    '<div class="section-heading">📥 Stakeholder Input</div>',
    unsafe_allow_html=True
)

st.caption(
    "Paste meeting minutes, emails, WhatsApp conversations "
    "or call transcripts."
)

col1, col2 = st.columns([3, 1])

with col1:
    source_type = st.selectbox(
        "Source Type",
        [
            "Multiple Sources",
            "Meeting Notes",
            "Email",
            "WhatsApp",
            "Call Transcript"
        ]
    )

with col2:
    st.write("")
    if st.button("📋 Load Sample Data", use_container_width=True):
        st.session_state["messy_input"] = SAMPLE_DATA
        st.rerun()


messy_input = st.text_area(
    "Raw Requirement Notes",
    value=st.session_state.get("messy_input", ""),
    height=280,
    placeholder="Paste unstructured stakeholder requirements here..."
)

st.caption(
    f"Characters: {len(messy_input)}"
)


# --------------------------------------------------
# MASTER PROMPT
# --------------------------------------------------

MASTER_PROMPT = """
You are a Senior Business Analyst with 10+ years of experience.

Analyze the supplied hospital management system requirements.

Return ONLY valid JSON. Do not include Markdown code fences.

Use this exact JSON structure:

{
  "problem_statement": "Four-line problem statement",

  "functional_requirements": [
    {
      "id": "FR-01",
      "requirement": "Requirement description",
      "priority": "High",
      "stakeholder": "Stakeholder name or source",
      "status": "Confirmed or Needs Clarification"
    }
  ],

  "non_functional_requirements": [
    {
      "id": "NFR-01",
      "requirement": "Requirement description",
      "category": "Security",
      "priority": "High"
    }
  ],

  "user_stories": [
    {
      "id": "US-01",
      "user_story": "As a user, I want a feature so that I get a benefit.",
      "acceptance_criteria": "Testable acceptance criteria"
    }
  ],

  "conflicts": [
    {
      "id": "CON-01",
      "issue": "Conflict description",
      "stakeholders": "Involved stakeholders",
      "impact": "Business impact",
      "recommendation": "Suggested resolution"
    }
  ],

  "missing_information": [
    {
      "id": "MI-01",
      "question": "Information requiring clarification",
      "reason": "Why clarification is needed",
      "status": "Needs Clarification"
    }
  ],

  "traceability_matrix": [
    {
      "requirement_id": "FR-01",
      "requirement": "Requirement description",
      "source": "Stakeholder/source",
      "user_story_id": "US-01",
      "status": "Pending"
    }
  ]
}

STRICT BUSINESS ANALYSIS RULES:

1. Extract 8 functional requirements and 4 non-functional
requirements wherever supported by the notes. Do not invent
requirements merely to meet these counts.

2. Create 5 user stories where sufficient information exists.

3. Identify up to 3 conflicts and up to 3 missing information
items. Include additional critical items if necessary.

4. Do not merge different requirements into one.

5. Capture numerical business rules accurately:
   - Normal appointment: 10 minutes.
   - New patient appointment: 15-20 minutes.
   - Emergency slots: 2.
   - Late arrival threshold: More than 10 minutes.
   - Cancellation deadline: 2 hours.
   - Launch target: 2 months.

6. Mark unresolved numerical rules as NEEDS VERIFICATION.

7. Identify scope, budget and timeline conflicts,
especially the AI chatbot request.

8. Do not assume whether the cancellation refund is 50%
or zero after the 2-hour window.

9. Identify the unresolved language decision.

10. Distinguish confirmed requirements from proposed or
unconfirmed requirements.

11. Do not invent stakeholder decisions or technical details.

12. Include stakeholder/source references in the
traceability matrix.

13. Use clear, professional Business Analyst terminology.
"""


# --------------------------------------------------
# ANALYSIS FUNCTION
# --------------------------------------------------

def analyze_requirements(notes, key):

    client = Groq(api_key=key)

    full_prompt = f"""
    Source Type: {source_type}

    {MASTER_PROMPT}

    STAKEHOLDER NOTES:

    {notes}
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are an expert Senior Business Analyst. "
                           "Return valid JSON only."
            },
            {
                "role": "user",
                "content": full_prompt
            }
        ],
        temperature=0.2,
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    return json.loads(result)


# --------------------------------------------------
# ANALYZE BUTTON
# --------------------------------------------------

st.write("")

analyze_col, clear_col = st.columns([3, 1])

with analyze_col:
    analyze_button = st.button(
        "✨ Analyze Requirements",
        type="primary",
        use_container_width=True
    )

with clear_col:
    if st.button("🗑️ Clear Workspace", use_container_width=True):
        st.session_state.pop("messy_input", None)
        st.session_state.pop("ai_result", None)
        st.rerun()


if analyze_button:

    if not api_key:
        st.error("Please enter your Groq API key in the sidebar.")

    elif not messy_input.strip():
        st.warning("Please enter stakeholder notes first.")

    else:

        try:
            with st.spinner(
                "AI is extracting requirements and identifying conflicts..."
            ):
                analysis = analyze_requirements(
                    messy_input,
                    api_key
                )

            st.session_state["ai_result"] = analysis

            st.success("Requirement Analysis Completed Successfully!")

        except json.JSONDecodeError:
            st.error(
                "AI returned an invalid JSON response. "
                "Please try again."
            )

        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")
            st.info(
                "Check your API key, model availability and Groq "
                "rate limits."
            )


# --------------------------------------------------
# RESULTS DASHBOARD
# --------------------------------------------------

if "ai_result" in st.session_state:

    data = st.session_state["ai_result"]

    fr = data.get("functional_requirements", [])
    nfr = data.get("non_functional_requirements", [])
    stories = data.get("user_stories", [])
    conflicts = data.get("conflicts", [])
    missing = data.get("missing_information", [])
    traceability = data.get("traceability_matrix", [])

    st.divider()

    st.markdown(
        '<div class="section-heading">📊 Analysis Dashboard</div>',
        unsafe_allow_html=True
    )

    # KPI CARDS

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Functional Reqs.", len(fr))
    c2.metric("Non-Functional", len(nfr))
    c3.metric("User Stories", len(stories))
    c4.metric("Conflicts", len(conflicts))
    c5.metric("Missing Info", len(missing))

    st.write("")

    # RESULTS TABS

    tabs = st.tabs([
        "📄 BRD",
        "⚙️ Functional Reqs.",
        "🛡️ Non-Functional",
        "👥 User Stories",
        "⚠️ Conflicts",
        "🔍 Missing Info",
        "🔗 Traceability"
    ])

    # BRD

    with tabs[0]:

        st.subheader("Business Requirements Document")

        st.markdown("### Problem Statement")

        st.write(data.get("problem_statement", "Not available."))

        st.markdown("### Project Overview")

        st.info(
            "Hospital Management System: Online appointment "
            "booking, payment management, notifications "
            "and operational reporting."
        )

    # FUNCTIONAL REQUIREMENTS

    with tabs[1]:

        st.subheader("Functional Requirements")

        if fr:
            st.dataframe(
                pd.DataFrame(fr),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No functional requirements returned.")

    # NON-FUNCTIONAL REQUIREMENTS

    with tabs[2]:

        st.subheader("Non-Functional Requirements")

        if nfr:
            st.dataframe(
                pd.DataFrame(nfr),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No non-functional requirements returned.")

    # USER STORIES

    with tabs[3]:

        st.subheader("User Stories")

        for story in stories:

            with st.expander(
                story.get("id", "User Story"),
                expanded=True
            ):

                st.write(story.get("user_story", ""))

                st.markdown("**Acceptance Criteria**")

                st.write(
                    story.get("acceptance_criteria", "")
                )

    # CONFLICTS

    with tabs[4]:

        st.subheader("Conflict Detection")

        for conflict in conflicts:

            with st.expander(
                f"⚠️ {conflict.get('id', 'Conflict')}: "
                f"{conflict.get('issue', '')}"
            ):

                st.write("**Stakeholders:**")
                st.write(conflict.get("stakeholders", ""))

                st.write("**Business Impact:**")
                st.write(conflict.get("impact", ""))

                st.write("**Recommendation:**")
                st.success(conflict.get("recommendation", ""))

    # MISSING INFORMATION

    with tabs[5]:

        st.subheader("Information Requiring Clarification")

        if missing:
            for item in missing:

                st.warning(
                    f"{item.get('id', 'MI')} - "
                    f"{item.get('question', '')}"
                )

                st.caption(item.get("reason", ""))

        else:
            st.success("No missing information identified.")

    # TRACEABILITY MATRIX

    with tabs[6]:

        st.subheader("Requirement Traceability Matrix")

        if traceability:

            st.dataframe(
                pd.DataFrame(traceability),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No traceability records returned.")

    # DOWNLOAD REPORT

    st.divider()

    st.subheader("📥 Export Analysis")

    report_json = json.dumps(
        data,
        indent=4,
        ensure_ascii=False
    )

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "⬇️ Download JSON Report",
            data=report_json.encode("utf-8"),
            file_name="Hospital_Requirement_Analysis.json",
            mime="application/json",
            use_container_width=True
        )

    with col2:

        st.download_button(
            "⬇️ Download TXT Report",
            data=report_json,
            file_name="Hospital_Requirement_Analysis.txt",
            mime="text/plain",
            use_container_width=True
        )
