import os
from datetime import date
from decimal import Decimal, InvalidOperation
import pandas as pd
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="God's Canopy Fundraising",
    page_icon="🌤️",
    layout="wide",
)

SCHOOL = "God's Canopy Children's Center & Day Care"
MTN_NUMBER = "0784734615"
AIRTEL_NUMBER = "0730457113"

def get_secret(section, key, default=None):
    try:
        return st.secrets[section][key]
    except Exception:
        return os.getenv(key.upper(), default)

@st.cache_resource
def get_supabase():
    url = get_secret("supabase", "url")
    key = get_secret("supabase", "service_role_key")
    if not url or not key:
        return None
    return create_client(url, key)

def money(value):
    try:
        return f"UGX {float(value):,.0f}"
    except (TypeError, ValueError):
        return "UGX 0"

def load_data():
    db = get_supabase()
    pledges = db.table("pledges").select("*").order("created_at", desc=True).execute().data or []
    payments = db.table("payments").select("*").order("payment_date", desc=True).execute().data or []
    return pd.DataFrame(pledges), pd.DataFrame(payments)

def admin_logged_in():
    return st.session_state.get("admin_logged_in", False)

def show_public_page(db):
    st.title("🌤️ God's Canopy Fundraising Pledge")
    st.subheader("Seguku Expansion Project")
    st.info("URGENT: We have only three weeks to relocate from our current premises.")
    st.markdown(
        f"""**Dear Brethren,**

        I humbly invite you to stand with me in faith, love and partnership as we
        expand **{SCHOOL}** at our new venue in Seguku.

        This vision is bigger than one person. Together, we can create a safe,
        welcoming and nurturing place where children can learn, grow and thrive.

        Your support will help us secure and prepare a better learning space,
        improve early-learning and day-care facilities, and sustain a
        Christ-centred environment for the children."""
    )
    st.markdown("### Why your support matters")
    st.markdown(
        "- A bigger, safer and better learning environment.\n"
        "- Improved facilities for early learning and day care.\n"
        "- A nurturing environment where children can develop and flourish.\n"
        "- Help to meet the urgent relocation deadline and continue the school's work."
    )
    st.markdown("---")
    st.markdown("### Make your pledge")
    st.caption("Your pledge is recorded separately from payments. You can make one or more payments later.")
    with st.form("pledge_form", clear_on_submit=True):
        full_name = st.text_input("Full name *", max_chars=100, placeholder="Enter your full name")
        phone = st.text_input("WhatsApp / mobile number *", max_chars=20, placeholder="e.g. 07XXXXXXXX")
        amount_text = st.text_input("Pledge amount (UGX) *", placeholder="e.g. 100000")
        method = st.selectbox("Preferred contribution channel", ["MTN Mobile Money", "Airtel Money", "Either / not decided"])
        note = st.text_area("Optional message", max_chars=500, placeholder="A short message to Mrs Alice (optional)")
        submitted = st.form_submit_button("Submit my pledge", type="primary", use_container_width=True)

    if submitted:
        errors = []
        if len(full_name.strip()) < 2:
            errors.append("Please enter your full name.")
        if len(phone.strip()) < 9:
            errors.append("Please enter a valid contact number.")
        try:
            amount = Decimal(amount_text.replace(",", "").replace(" ", ""))
            if amount <= 0 or amount != amount.to_integral_value():
                errors.append("Enter a positive whole-number pledge amount.")
        except (InvalidOperation, AttributeError):
            amount = None
            errors.append("Enter a valid pledge amount in UGX.")
        if errors:
            for error in errors:
                st.error(error)
        else:
            try:
                result = db.table("pledges").insert({
                    "full_name": full_name.strip(),
                    "phone": phone.strip(),
                    "pledge_amount": int(amount),
                    "preferred_method": method,
                    "supporter_note": note.strip() or None,
                    "status": "Pledged",
                }).execute()
                row = result.data[0] if result.data else {}
                pledge_ref = row.get("id", "submitted")
                st.success("Thank you! Your pledge has been recorded.")
                st.write(f"**Your pledge reference:** `{pledge_ref}`")
                st.markdown(
                    f"Please send your contribution to one of these numbers:\n\n"
                    f"- **MTN Mobile Money:** {MTN_NUMBER}\n"
                    f"- **Airtel Money:** {AIRTEL_NUMBER}"
                )
                st.warning("After payment, please share the Mobile Money transaction confirmation with Mrs Alice. Never share your Mobile Money PIN.")
            except Exception as exc:
                st.error("We could not save your pledge. Please try again or contact Mrs Alice.")
                st.caption(f"Technical detail: {exc}")

    st.markdown("---")
    st.markdown("### How to contribute")
    c1, c2 = st.columns(2)
    with c1:
        st.metric("MTN Mobile Money", MTN_NUMBER)
    with c2:
        st.metric("Airtel Money", AIRTEL_NUMBER)
    st.caption("WhatsApp or call: 0784734615 / 0730457113")
    st.caption("Payments are verified and entered by the campaign administrator. A submitted pledge is not automatically a confirmed payment.")

def show_admin_page(db):
    st.title("🔐 Campaign administration")
    if not admin_logged_in():
        st.write("This area is for authorised campaign administrators only.")
        with st.form("admin_login"):
            password = st.text_input("Administrator password", type="password")
            ok = st.form_submit_button("Sign in", type="primary")
        if ok:
            expected = get_secret("admin", "password")
            if expected and password == expected:
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error("Incorrect password or administrator password not configured.")
        return

    top1, top2 = st.columns([5, 1])
    with top1:
        st.caption("Signed in to the private campaign register.")
    with top2:
        if st.button("Log out"):
            st.session_state.admin_logged_in = False
            st.rerun()

    try:
        pledges, payments = load_data()
    except Exception as exc:
        st.error("Could not load campaign records. Check the Supabase connection and database setup.")
        st.caption(str(exc))
        return

    if pledges.empty:
        total_pledged = 0
        total_paid = 0
        supporters = 0
        paid_by_pledge = {}
    else:
        pledges["pledge_amount"] = pd.to_numeric(pledges["pledge_amount"], errors="coerce").fillna(0)
        total_pledged = pledges["pledge_amount"].sum()
        supporters = len(pledges)
        paid_by_pledge = {}
        if not payments.empty:
            payments["amount"] = pd.to_numeric(payments["amount"], errors="coerce").fillna(0)
            paid_by_pledge = payments.groupby("pledge_id")["amount"].sum().to_dict()
        total_paid = sum(paid_by_pledge.values())

    outstanding = max(total_pledged - total_paid, 0)
    a, b, c, d = st.columns(4)
    a.metric("Supporters", f"{supporters:,}")
    b.metric("Total pledged", money(total_pledged))
    c.metric("Payments received", money(total_paid))
    d.metric("Outstanding", money(outstanding))

    st.markdown("### Record a payment")
    if pledges.empty:
        st.info("No pledges have been submitted yet.")
    else:
        pledge_options = {
            f"{r['full_name']} — {money(r['pledge_amount'])} — {str(r['id'])[:8]}": r
            for _, r in pledges.iterrows()
        }
        with st.form("payment_form", clear_on_submit=True):
            chosen = st.selectbox("Select supporter / pledge", list(pledge_options.keys()))
            payment_amount = st.number_input("Amount received (UGX)", min_value=1, step=1000, value=10000)
            payment_method = st.selectbox("Payment channel", ["MTN Mobile Money", "Airtel Money", "Cash / Bank / Other"])
            transaction_ref = st.text_input("Mobile Money transaction ID / receipt reference")
            payment_day = st.date_input("Date payment was received", value=date.today())
            recorded_by = st.text_input("Recorded by", placeholder="Administrator's name")
            payment_submit = st.form_submit_button("Save verified payment", type="primary")
        if payment_submit:
            selected = pledge_options[chosen]
            try:
                db.table("payments").insert({
                    "pledge_id": str(selected["id"]),
                    "amount": int(payment_amount),
                    "payment_method": payment_method,
                    "transaction_reference": transaction_ref.strip() or None,
                    "payment_date": payment_day.isoformat(),
                    "recorded_by": recorded_by.strip() or "Administrator",
                }).execute()
                st.success("Payment recorded successfully.")
                st.rerun()
            except Exception as exc:
                st.error("Payment could not be saved.")
                st.caption(str(exc))

    st.markdown("---")
    st.markdown("### Pledge register")
    if not pledges.empty:
        pledges["amount_paid"] = pledges["id"].astype(str).map(
            lambda x: paid_by_pledge.get(x, 0)
        )
        pledges["balance"] = (pledges["pledge_amount"] - pledges["amount_paid"]).clip(lower=0)
        pledges["payment_status"] = pledges.apply(
            lambda r: "Unpaid" if r["amount_paid"] <= 0 else ("Paid" if r["balance"] <= 0 else "Partially paid"),
            axis=1,
        )
        display_cols = ["created_at", "full_name", "phone", "pledge_amount", "amount_paid", "balance", "payment_status", "preferred_method", "id"]
        display = pledges[[c for c in display_cols if c in pledges.columns]].copy()
        display = display.rename(columns={
            "created_at": "Date pledged", "full_name": "Supporter", "phone": "Phone",
            "pledge_amount": "Pledged (UGX)", "amount_paid": "Paid (UGX)",
            "balance": "Balance (UGX)", "payment_status": "Payment status",
            "preferred_method": "Preferred method", "id": "Pledge ID",
        })
        st.dataframe(display, use_container_width=True, hide_index=True)
        st.download_button(
            "Download pledge register (CSV)",
            data=display.to_csv(index=False).encode("utf-8-sig"),
            file_name="gods_canopy_pledge_register.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.markdown("### Payment history")
    if payments.empty:
        st.caption("No payments have been recorded yet.")
    else:
        if not pledges.empty:
            name_map = dict(zip(pledges["id"].astype(str), pledges["full_name"]))
            payments["supporter"] = payments["pledge_id"].astype(str).map(name_map).fillna("Unknown")
        st.dataframe(payments, use_container_width=True, hide_index=True)
        st.download_button(
            "Download payment history (CSV)",
            data=payments.to_csv(index=False).encode("utf-8-sig"),
            file_name="gods_canopy_payment_history.csv",
            mime="text/csv",
            use_container_width=True,
        )

def main():
    st.sidebar.title("God's Canopy")
    page = st.sidebar.radio("Navigate", ["Make a pledge", "Admin dashboard"])
    db = get_supabase()
    if db is None:
        st.error("Database connection is not configured yet.")
        st.markdown("Add your Supabase URL and service role key in `.streamlit/secrets.toml` locally or in Streamlit Community Cloud → App settings → Secrets.")
        st.code('[supabase]\nurl = "https://YOUR-PROJECT.supabase.co"\nservice_role_key = "YOUR-SERVICE-ROLE-KEY"\n\n[admin]\npassword = "CREATE-A-STRONG-ADMIN-PASSWORD"', language="toml")
        st.stop()
    if page == "Make a pledge":
        show_public_page(db)
    else:
        show_admin_page(db)

if __name__ == "__main__":
    main()
