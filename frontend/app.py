
import streamlit as st
import uuid
from components.api import (
    review_claim,
    submit_feedback,
    retry_feedback_sync,
    APIError
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ClaimSense | Claims Intelligence",
    page_icon="C",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# DESIGN SYSTEM
# --------------------------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background-color: #F5F7F9;
    }

    [data-testid="stSidebar"] {
        background-color: #14263D;
        border-right: 1px solid #263B52;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    .brand {
        font-size: 25px;
        font-weight: 700;
        letter-spacing: -0.8px;
        color: #FFFFFF;
        margin-bottom: 2px;
    }

    .brand-subtitle {
        font-size: 11px;
        color: #AAB9C9;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 30px;
    }

    .sidebar-label {
        color: #91A5BA;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 1.3px;
        margin-bottom: 10px;
        text-transform: uppercase;
    }

    .page-title {
        color: #14263D;
        font-size: 30px;
        font-weight: 700;
        letter-spacing: -1px;
        margin-bottom: 4px;
    }

    .page-description {
        color: #64748B;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .section-title {
        color: #14263D;
        font-size: 17px;
        font-weight: 700;
        margin-top: 15px;
        margin-bottom: 12px;
    }

    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E4E9EF;
        border-radius: 9px;
        padding: 20px;
        min-height: 115px;
    }

    .metric-label {
        color: #64748B;
        font-size: 13px;
        font-weight: 500;
    }

    .metric-value {
        color: #14263D;
        font-size: 27px;
        font-weight: 700;
        margin-top: 8px;
    }

    .content-card {
        background: #FFFFFF;
        border: 1px solid #E4E9EF;
        border-radius: 9px;
        padding: 22px;
        margin-bottom: 15px;
    }

    .muted-text {
        color: #64748B;
        font-size: 13px;
    }

    div.stButton > button {
        background-color: #167C80;
        color: white;
        border: 1px solid #167C80;
        border-radius: 6px;
        padding: 9px 18px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background-color: #12686B;
        border-color: #12686B;
        color: white;
    }

    div[data-testid="stRadio"] label {
        padding-top: 7px;
        padding-bottom: 7px;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="brand">ClaimSense</div>'
        '<div class="brand-subtitle">Claims Intelligence</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-label">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    selected_page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "New Claim",
            "Review Results",
            "Reviewer Feedback"
        ],
        label_visibility="collapsed",
        key="navigation"
    )

    st.markdown("---")

    st.markdown(
        '<div style="color:#AAB9C9;font-size:12px;">'
        'AI-assisted claim review<br>'
        'Human verification required'
        '</div>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# REUSABLE PAGE HEADER
# --------------------------------------------------

def page_header(title, description):
    st.markdown(
        f'<div class="page-title">{title}</div>'
        f'<div class="page-description">{description}</div>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

def dashboard_page():

    page_header(
        "Claims Overview",
        "Monitor claim reviews, potential documentation gaps and historical patterns."
    )

    # Metrics
    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        (col1, "Claims Reviewed", "-"),
        (col2, "Potential Gaps", "-"),
        (col3, "Pending Reviews", "-"),
        (col4, "Feedback Recorded", "-")
    ]

    for column, label, value in metrics:
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown(
        '<div class="section-title">Workspace</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1.4, 1])

    with left:
        st.markdown(
            """
            <div class="content-card">
                <div style="font-size:16px;font-weight:700;color:#14263D;">
                    Recent Activity
                </div>
                <p class="muted-text">
                    Your reviewed claims and recent activity will appear here.
                </p>
                <p style="color:#94A3B8;font-size:13px;">
                    No claim activity available yet.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with right:
        st.markdown(
            """
            <div class="content-card">
                <div style="font-size:16px;font-weight:700;color:#14263D;">
                    Start a Review
                </div>
                <p class="muted-text">
                    Check a claim for potential documentation gaps
                    before submission.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button(
            "Create New Claim",
            use_container_width=True,
            on_click=lambda: st.session_state.update({"navigation": "New Claim"})
        ):
            pass

    st.caption(
        "ClaimSense provides decision support. All findings require human verification."
    )


# --------------------------------------------------
# NEW CLAIM PAGE
# --------------------------------------------------



def new_claim_page():

    page_header(
        "New Claim",
        "Enter claim information to begin a pre-submission review."
    )

    st.markdown("### Claim Information")
    st.caption("Provide the payer, plan and procedure details.")

    with st.form("claim_intake_form"):

        col1, col2 = st.columns(2)

        with col1:
            payer_id = st.text_input(
                "Payer ID *",
                placeholder="e.g. payer_north"
            )

            plan_id = st.text_input(
                "Plan ID *",
                placeholder="e.g. plan_silver"
            )

        with col2:
            procedure_category = st.text_input(
                "Procedure *",
                placeholder="e.g. category_k"
            )

        st.markdown("---")
        st.markdown("### Document Checklist")
        st.caption(
            "Select the documents included in this claim."
        )

        document_types = [
            ("claim_form", "Claim Form"),
            ("invoice", "Invoice"),
            ("discharge_summary", "Discharge Summary"),
            ("supporting_document", "Supporting Document")
        ]

        documents_submitted = []

        for doc_type, label in document_types:

            present = st.checkbox(
                label,
                key=f"{doc_type}_present"
            )

            if present:
                documents_submitted.append(doc_type)

        submitted = st.form_submit_button(
            "Submit Claim for Review",
            use_container_width=True
        )

    if submitted:

        required_fields = {
            "Payer ID": payer_id,
            "Plan ID": plan_id,
            "Procedure": procedure_category
        }

        missing_fields = [
            name
            for name, value in required_fields.items()
            if not value.strip()
        ]

        if missing_fields:

            st.error(
                "Please complete: "
                + ", ".join(missing_fields)
            )

        else:

            claim_id = f"CLM-{uuid.uuid4().hex[:8].upper()}"

            claim_request = {
                "claim_id": claim_id,
                "payer": payer_id.strip(),
                "plan": plan_id.strip(),
                "procedure": procedure_category.strip(),
                "documents_submitted": documents_submitted
            }

            st.session_state["claim_request_preview"] = claim_request

            with st.spinner("Submitting claim for review..."):

                try:
                    response = review_claim(claim_request)

                    st.session_state["claim_review_response"] = response
                    st.session_state["current_claim_id"] = claim_id

                    st.success("Claim review completed successfully!")

                    st.json(response)

                    st.info(
                        "Your actual backend response has been saved. "
                        "You can now open the Review Results page."
                    )

                except APIError as error:

                    st.error(
                        f"Backend error: {str(error)}"
                    )

                except Exception as error:

                    st.error(
                        f"Unexpected error: {str(error)}"
                    )
# --------------------------------------------------
# REVIEW RESULTS PAGE
# --------------------------------------------------




def review_results_page():

    page_header(
        "Review Results",
        "Understand potential gaps, policy requirements and historical evidence."
    )

    # Retrieve the actual backend response
    response = st.session_state.get("claim_review_response")

    if not response:
        st.info(
            "No live review is available yet. "
            "Go to New Claim and submit a claim for review first."
        )
        return

    # Extract response fields
    claim_id = response.get("claim_id", "N/A")
    review_id = response.get("review_id", "N/A")
    review_status = response.get("review_status", "unknown")
    risk_level = response.get("risk_level", "unknown")

    missing_documents = response.get("missing_documents") or []
    potential_gaps = response.get("potential_gaps") or []
    evidence_types = response.get("evidence_types") or []
    historical_cases = response.get("historical_cases") or []
    exceptions = response.get("exceptions") or []
    uncertainties = response.get("uncertainties") or []
    recommended_actions = response.get("recommended_actions") or []

    confidence_value = response.get("confidence")

    # Format display labels
    status_label = str(review_status).replace("_", " ").title()
    risk_label = str(risk_level).title()

    st.success("Displaying the actual backend review response.")

    # Review reference
    st.markdown("### Review Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Claim ID</div>
                <div style="font-size:18px;font-weight:700;
                            color:#14263D;margin-top:12px;
                            overflow-wrap:anywhere;">
                    {claim_id}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Review Status</div>
                <div style="font-size:18px;font-weight:700;
                            color:#C58A35;margin-top:12px;">
                    {status_label}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Risk Level</div>
                <div style="font-size:22px;font-weight:700;
                            color:#C58A35;margin-top:12px;">
                    {risk_label}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.caption(f"Review ID: {review_id}")

    st.markdown("---")

    # Missing documents
    st.markdown("### Missing Documents")

    if missing_documents:
        for document in missing_documents:
            st.warning(
                str(document).replace("_", " ").title()
            )
    else:
        st.success("No missing documents were reported by the backend.")

    st.markdown("---")

    # Potential gaps
    st.markdown("### Potential Documentation Gaps")

    if potential_gaps:
        for gap in potential_gaps:
            with st.container(border=True):
                st.write(gap)
    else:
        st.success("No potential documentation gaps were reported.")

    st.markdown("---")

    # Evidence types
    st.markdown("### Evidence Types")

    st.caption(
        "Evidence labels returned by the backend. "
        "These are displayed as received."
    )

    if evidence_types:
        for evidence in evidence_types:
            st.write(f"â€¢ {str(evidence).replace('_', ' ').title()}")
    else:
        st.info("No evidence types were returned.")

    st.markdown("---")

    # Historical evidence
    st.markdown("### Historical Evidence")

    st.caption(
        "Historical cases returned by the backend for this review."
    )

    if historical_cases:

        st.write(f"Comparable historical cases found: {len(historical_cases)}")

        for case in historical_cases:
            with st.container(border=True):

                st.markdown(
                    f"**Historical Claim: {case.get('claim_id', 'N/A')}**"
                )

                st.write(f"Payer: {case.get('payer') or 'Not available'}")
                st.write(f"Procedure: {case.get('procedure') or 'Not available'}")
                st.write(
                    f"Outcome: {case.get('outcome_type') or 'Not available'}"
                )
                st.write(
                    f"Denial Reason: {case.get('denial_reason') or 'Not available'}"
                )
                st.write(
                    f"Correction Action: {case.get('correction_action') or 'Not available'}"
                )

    else:
        st.info(
            "No comparable historical cases were returned for this review."
        )

    # Exceptions
    st.markdown("### Exceptions")

    if exceptions:
        for exception in exceptions:
            st.info(exception)
    else:
        st.write("No exceptions were reported.")

    st.markdown("---")

    # Confidence and uncertainty
    st.markdown("### Confidence & Uncertainty")

    if isinstance(confidence_value, (int, float)):
        confidence_percent = (
            confidence_value * 100
            if 0 <= confidence_value <= 1
            else confidence_value
        )

        st.markdown(
            f"**Confidence score: {confidence_percent:.0f}%**"
        )

        st.progress(
            max(0.0, min(float(confidence_percent) / 100, 1.0))
        )
    else:
        st.info("No numeric confidence score was returned.")

    st.markdown("**What still needs verification?**")

    if uncertainties:
        for uncertainty in uncertainties:
            st.write(f"â€¢ {uncertainty}")
    else:
        st.write("No uncertainties were reported.")

    st.markdown("---")

    # Recommended actions
    st.markdown("### Recommended Actions")

    if recommended_actions:
        for index, action in enumerate(recommended_actions):
            st.checkbox(
                action,
                key=f"live_action_{claim_id}_{index}"
            )
    else:
        st.info("No recommended actions were returned.")

    st.error(
        "Human review required. ClaimSense provides decision support "
        "and does not guarantee claim acceptance or rejection."
    )

# --------------------------------------------------
# REVIEWER FEEDBACK PAGE
# --------------------------------------------------




def reviewer_feedback_page():

    page_header(
        "Reviewer Feedback",
        "Record reviewer decisions and claim outcomes to improve future reviews."
    )

    response = st.session_state.get("claim_review_response")

    if not response:
        st.warning(
            "No reviewed claim found. Submit a claim from New Claim first."
        )
        return

    claim_id = response.get("claim_id")
    review_id = response.get("review_id")

    if not claim_id:
        st.error("Claim ID is missing from the backend response.")
        return

    st.markdown("### Review Reference")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Claim ID</div>
                <div style="font-size:19px;font-weight:700;
                            color:#14263D;margin-top:12px;">
                    {claim_id}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Review ID</div>
                <div style="font-size:19px;font-weight:700;
                            color:#14263D;margin-top:12px;">
                    {review_id or "Not available"}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown("### Reviewer Decision")

    with st.form("reviewer_feedback_form"):

        reviewer_decision = st.selectbox(
            "Reviewer Decision *",
            [
                "warning_confirmed",
                "warning_rejected",
                "not_applicable",
                "needs_more_information"
            ],
            format_func=lambda value: value.replace("_", " ").title()
        )

        outcome_type = st.selectbox(
            "Claim Outcome",
            [
                "pending",
                "submitted",
                "rejected",
                "corrected",
                "appealed",
                "paid",
                "settled"
            ],
            format_func=lambda value: value.title()
        )

        st.markdown("---")
        st.markdown("### Outcome Details")

        denial_reason = st.text_area(
            "Denial Reason",
            placeholder="Enter the reason if the claim was rejected."
        )

        correction_action = st.text_area(
            "Correction Action",
            placeholder="Describe what was corrected, if applicable."
        )

        appeal_result = st.text_area(
            "Appeal Result",
            placeholder="Enter the appeal result, if applicable."
        )

        reviewer_notes = st.text_area(
            "Reviewer Notes",
            placeholder="Add any additional observations or explanations."
        )

        submitted = st.form_submit_button(
            "Submit Reviewer Feedback",
            use_container_width=True
        )

    if submitted:

        feedback_payload = {
            "claim_id": claim_id,
            "review_id": review_id,
            "reviewer_decision": reviewer_decision,
            "outcome_type": outcome_type,
            "denial_reason": denial_reason.strip() or None,
            "correction_action": correction_action.strip() or None,
            "appeal_result": appeal_result.strip() or None,
            "reviewer_notes": reviewer_notes.strip() or None
        }

        st.session_state["feedback_payload_preview"] = feedback_payload

        with st.spinner("Submitting reviewer feedback..."):

            try:
                feedback_response = submit_feedback(feedback_payload)

                st.session_state["feedback_api_response"] = feedback_response

                st.success("Reviewer feedback submitted successfully!")

            except APIError as error:
                st.error(f"Backend error: {str(error)}")

            except Exception as error:
                st.error(f"Unexpected error: {str(error)}")

    # Display the latest feedback and its memory status
    feedback_response = st.session_state.get("feedback_api_response")

    if feedback_response:

        st.markdown("---")
        st.markdown("### Hindsight Memory Status")

        memory_status = feedback_response.get("memory_status", "unknown")

        if memory_status == "stored":
            st.success("Feedback successfully stored in Hindsight memory.")

        elif memory_status == "pending":
            st.warning("Feedback is recorded, but Hindsight synchronization is pending.")

        elif memory_status == "failed":
            st.error("Hindsight memory synchronization failed.")

        else:
            st.info(f"Memory status: {memory_status}")

        st.markdown("### Backend Response")
        st.json(feedback_response)

        feedback_id = feedback_response.get("id")

        if memory_status in ["pending", "failed"] and feedback_id is not None:

            if st.button("Retry Hindsight Sync", use_container_width=True):

                with st.spinner("Retrying Hindsight synchronization..."):

                    try:
                        retry_response = retry_feedback_sync(feedback_id)

                        st.session_state["feedback_api_response"] = retry_response

                        st.success("Synchronization retry completed.")

                        st.rerun()

                    except APIError as error:
                        st.error(f"Retry failed: {str(error)}")

                    except Exception as error:
                        st.error(f"Unexpected error: {str(error)}")

# --------------------------------------------------
# PAGE ROUTING
# --------------------------------------------------

if selected_page == "Dashboard":
    dashboard_page()

elif selected_page == "New Claim":
    new_claim_page()

elif selected_page == "Review Results":
    review_results_page()

elif selected_page == "Reviewer Feedback":
    reviewer_feedback_page()

