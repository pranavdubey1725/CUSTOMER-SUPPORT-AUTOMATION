import streamlit as st
import requests

API_URL = "http://localhost:8000/api"

st.set_page_config(page_title="Customer Support AI", layout="wide")
st.title("Customer Support AI — Agent Dashboard")

tab1, tab2, tab3 = st.tabs(["Submit Ticket", "Review Tickets", "Supervisor Metrics"])

with tab1:
    st.subheader("Submit a New Ticket")
    subject = st.text_input("Subject")
    body = st.text_area("Customer Message", height=150)

    if st.button("Submit Ticket"):
        if not subject or not body:
            st.warning("Please fill in both subject and message.")
        else:
            with st.spinner("Analyzing ticket..."):
                response = requests.post(f"{API_URL}/tickets", json={
                    "subject": subject,
                    "body": body
                })
            if response.status_code == 200:
                data = response.json()
                st.success("Ticket submitted and analyzed!")

                col1, col2, col3 = st.columns(3)
                col1.metric("Intent", data["intent"].upper())
                col2.metric("Urgency", f"{data['urgency']} / 5")
                col3.metric("Queue", data["queue"])

                st.markdown("### AI Draft Reply")
                st.info(data["draft_reply"])
            else:
                st.error("Something went wrong. Is the backend running?")

with tab2:
    st.subheader("Review Tickets")

    col_left, col_right = st.columns([1, 1])
    with col_left:
        show_filter = st.selectbox("Filter by status", ["open", "resolved", "all"])
    with col_right:
        if st.button("Refresh"):
            st.rerun()

    response = requests.get(f"{API_URL}/tickets")
    if response.status_code == 200:
        tickets = response.json()

        if show_filter != "all":
            tickets = [t for t in tickets if t["status"] == show_filter]

        if not tickets:
            st.info("No tickets found.")
        else:
            for ticket in tickets:
                urgency = ticket["urgency"]
                color = "🔴" if urgency >= 4 else "🟡" if urgency >= 3 else "🟢"
                status_badge = "✅ Resolved" if ticket["status"] == "resolved" else "🕐 Open"

                with st.expander(f"{color} #{ticket['id']} — {ticket['subject']} | {ticket['intent'].upper()} | {status_badge}"):
                    st.markdown(f"**Customer message:** {ticket['body']}")

                    col1, col2 = st.columns(2)
                    col1.metric("Urgency", f"{urgency} / 5")
                    col2.metric("Queue", ticket["queue"])

                    if ticket["status"] == "resolved":
                        action = ticket.get("agent_action", "unknown")
                        st.success(f"Agent action: **{action}**")
                        st.markdown(f"**Final reply sent:** {ticket.get('final_reply', '')}")
                    else:
                        st.markdown("**AI Draft Reply:**")
                        edited = st.text_area(
                            "Edit if needed",
                            value=ticket["draft_reply"] or "",
                            key=f"reply_{ticket['id']}",
                            height=120
                        )

                        col_a, col_b, col_c = st.columns(3)

                        if col_a.button("✅ Approve", key=f"approve_{ticket['id']}"):
                            requests.post(f"{API_URL}/tickets/{ticket['id']}/respond", json={
                                "action": "approved",
                                "final_reply": edited
                            })
                            st.success("Approved and sent!")
                            st.rerun()

                        if col_b.button("✏️ Send Edited", key=f"edit_{ticket['id']}"):
                            requests.post(f"{API_URL}/tickets/{ticket['id']}/respond", json={
                                "action": "edited",
                                "final_reply": edited
                            })
                            st.success("Edited reply sent!")
                            st.rerun()

                        if col_c.button("❌ Reject", key=f"reject_{ticket['id']}"):
                            requests.post(f"{API_URL}/tickets/{ticket['id']}/respond", json={
                                "action": "rejected",
                                "final_reply": ""
                            })
                            st.warning("Ticket rejected.")
                            st.rerun()
    else:
        st.error("Could not load tickets. Is the backend running?")

with tab3:
    st.subheader("Supervisor Metrics")

    if st.button("Refresh Metrics"):
        st.rerun()

    response = requests.get(f"{API_URL}/analytics/overview")
    if response.status_code == 200:
        data = response.json()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Tickets", data["total"])
        col2.metric("Open", data["open"])
        col3.metric("Resolved", data["resolved"])
        col4.metric("AI Deflection Rate", f"{data['deflection_rate']}%")

        st.markdown("---")

        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown("### Agent Actions")
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("✅ Approved", data["approved"])
            col_b.metric("✏️ Edited", data["edited"])
            col_c.metric("❌ Rejected", data["rejected"])

            st.markdown("### Tickets by Intent")
            for intent, count in data["intent_breakdown"].items():
                st.progress(count / max(data["intent_breakdown"].values()), text=f"{intent.upper()}: {count}")

        with col_right:
            st.markdown("### Tickets by Queue")
            for queue, count in data["queue_breakdown"].items():
                st.progress(count / max(data["queue_breakdown"].values()), text=f"{queue}: {count}")

            st.markdown("### Tickets by Urgency")
            for urgency, count in data["urgency_breakdown"].items():
                label = f"Urgency {urgency}: {count} tickets"
                st.progress(count / max(data["urgency_breakdown"].values()), text=label)
    else:
        st.error("Could not load metrics. Is the backend running?")
