import streamlit as st
from groq import Groq

st.set_page_config(page_title = "AI Powered Requirement Analysis Tool", layout="wide")

st.title("AI Powered Requirement Analyzer") 
st.write("Convert Messy Stakeholder Notes into clean BRD, Requirements, User Stories, and Conflicts.")

#Sidebar
st.title.header("Settings")
api_key = st.sidebar.text_input("Enter Groq API"), type = "password", help = "Get free key from console.groq.com")

st.sidebar.write ("Model: openai/gpt-oss-120b (Locked)")

st.sidebar.write("Cost: 100% Free")

# Sample Data
st.subheader("1. Input Messy Requirement")

Sample_Data= """
Dr. Mehta said 10-12 patients out of 40-50 do not show up daily. Ramesh said 2 patients were given same slot once. Priya said app should be in Hindi, elderly cannot use English app. Mrs. Verma said launch in 2 months, budget limited. Dr. Mehta said patient data must be secure. Insurance point was missed.

EMAIL FROM ADMIN:
Patient should book online. Payment UPI and Card both. Reminder 1 day before and same day morning. Admin should add/remove doctor. Appshould be fast, should not hang. Language English or Hindi? Let's decide later. Also add AI chatbot? Cost?

[entity-WHATSAPP|canonical_name=WhatsApp] CHAT:
Patient paid but booking not confirmed, money deducted. Duplicate booking with same name. keep 2 slots reserved for emergency. What if no internet? Daily report needed in Excel - how many came,cancelled,collection.

CALL TRANSCRIPT:
Normal patient 10 min, new patient 15-20 min. If patient > 10 min late then unclear. Cancellation upto 2 hours before full refund, after that 50% or no refund? Ask Verma Ji.Doctor wants notifications on [entity-Whatsapp|canonical_name=Whatsapp], not SMS.
"""

if st.button("Load Sample Data"):
  st.session_state["messy_input"] = Sample_Data

messy_input = st.text_area(
  "Paste messy notes here ( Meeting / Email / [entity- WHATSAPP|canonical_name=Whatsapp] / call)".
  value = st.session_state.get("messy_input",""),
height = 250  
)

# Master Prompt - BA Brain.

MASTER_PROMPT = """
You are a Senior Business Analyst with 10 years experience.

From the messy notes below, do:
1. Write Problem Statement in 4 lines.
2. Extract8 Functional Requirements (FR) with ID, Priority High/Medium?Low
3. Extract 4 Non-Functional Requirements (NFR)
4. Create 5 User Stories in format: As a [user], I want [feature] so that [benefit]
5. Find 3 Conflicts
6. Find 3 Missing Info - mark as [NEEDS CLARIFICATION] - Do NOT assume.

Strict Rules:
1. Do NOT merge 2 different requirements into 1. Example: Admin managing doctors is DIFFERENT from Doctor managing own availability. List them separately.
2. Capture ALL business rules with numbers: Appointment duration, Late arrival rule, Cancellation window, Emergency slot count. If a number is missing mark as [NEEDS VERIFICATION]
3. Check for Scope vs Time vs Budget conflict: If any new feature like AI Chatbot is requested, compare it with 2-month deadline and limited budget and flag as Conflict.

"""

# analyse Button

if st.button ("Analyse Requirements"):
  if not api_key:
    st.error("Please paste the required Groq api key in the sidebar.")
elif not messy_input:
  st.error("Please load sample data or input messy data")

else:
  try:
    with st.spinner("Analyzing with AI... Finding Requirements.., Conflict and missing info.. this can take 10-20 seconds,"):
      client = Groq(api_key = api_key)

    full_prompt = MASTER_PROMPT + "\n\nMessy Notes:\n" + messy_input

response = client.chat.completions.create(
  model = "openai/gpt-oss-120b",
  messages = [
                  {"role": "system", "content":"You are a Senior Business Analyst."},
                  {"role": "user", "content": full_prompt}
              ]
)

result = response.choices[0].messages.content

st.session_state["ai_result"] = result
st.success("Analysis Complete")
st.subheader("AI Analysis Result")
st.markdown(result)

# Download the whole report in text.
  st.download_button(lable = "Download Full Report as .txt", data = result,
                    file_name = "BRD Analysis.txt"
                    mime = "text/plain"
)

except Exception as e:
            st.error(f"Error: {e}")
            st.info("Tip: Check is your Groq API Key is correct. If you see any Quota error, wait 60 seconds and try again. Free tier has limit.")  
