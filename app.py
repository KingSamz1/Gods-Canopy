import os
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="God's Canopy | Seguku Expansion",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

SCHOOL = "God's Canopy Children's Center & Day Care"
PROJECT = "Seguku Expansion Project"
TARGET_UGX = 10_000_000
MTN_NUMBER = "0784734615"
AIRTEL_NUMBER = "0730457113"
ASSETS = Path(__file__).parent / "assets"

st.markdown("""
<style>
/* Use Streamlit's active theme variables so the page stays readable in light and dark mode. */
.block-container {padding-top:1.5rem; padding-bottom:2.5rem; max-width:1180px;}
.stApp {color:var(--text-color);}
.hero-title {color:var(--text-color) !important; font-size:clamp(2rem,4vw,3.2rem); font-weight:850; line-height:1.05; margin:0;}
.hero-sub {color:var(--text-color) !important; opacity:.92; font-size:1.12rem; font-weight:650; margin-top:.35rem;}
.eyebrow {color:var(--primary-color,#df1674); font-weight:800; letter-spacing:.08em; text-transform:uppercase; font-size:.78rem;}
.target-card {background:linear-gradient(110deg,#082b78,#1456b8); color:#ffffff; padding:1.2rem 1.4rem; border-radius:18px; border:3px solid #ffd323;}
.target-label {font-size:.9rem; font-weight:700; color:#ffffff; opacity:.96;}
.target-number {font-size:clamp(1.8rem,4vw,2.7rem); font-weight:900; color:#ffdf32; line-height:1.15;}
.metric-card {background:var(--secondary-background-color); color:var(--text-color); border:1px solid color-mix(in srgb, var(--text-color) 18%, transparent); border-radius:14px; padding:1rem; min-height:112px;}
.metric-label {color:var(--text-color); opacity:.82; font-size:.82rem; font-weight:700;}
.metric-value {color:var(--text-color); font-size:1.35rem; font-weight:850; margin-top:.25rem;}
.section-heading {color:var(--text-color); font-size:1.35rem; font-weight:850;}
.callout {background:var(--secondary-background-color); color:var(--text-color); border:1px solid color-mix(in srgb, var(--text-color) 16%, transparent); border-left:5px solid #e4b900; padding:1rem; border-radius:10px; line-height:1.65;}
.stButton>button[kind="primaryFormSubmit"], .stFormSubmitButton>button {background:#df1674; border:0; color:white; font-weight:800;}
.small-muted {color:var(--text-color); opacity:.78; font-size:.82rem;}
[data-testid="stMetricLabel"], [data-testid="stCaptionContainer"] {color:var(--text-color);}
</style>
""", unsafe_allow_html=True)


def get_secret(section, key, default=None):
    try:
        return st.secrets[section][key]
    except Exception:
        return os.getenv(f"{section}_{key}".upper(), default)


@st.cache_resource
def get_supabase():
    url = get_secret("supabase", "url")
    key = get_secret("supabase", "service_role_key")
    if not url or not key:
        return None
    return create_client(url, key)


def money(value):
    try:
        return f"UGX {int(float(value)):,.0f}"
    except (TypeError, ValueError):
        return "UGX 0"


def load_data(db):
    pledges = db.table("pledges").select("*").order("created_at", desc=True).execute().data or []
    payments = db.table("payments").select("*").order("payment_date", desc=True).execute().data or []
    return pd.DataFrame(pledges), pd.DataFrame(payments)


def campaign_totals(pledges, payments):
    pledged = 0
    received = 0
    supporters = len(pledges)
    paid_by_pledge = {}
    if not pledges.empty and "pledge_amount" in pledges:
        pledged = int(pd.to_numeric(pledges["pledge_amount"], errors="coerce").fillna(0).sum())
    if not payments.empty and "amount" in payments:
        payments = payments.copy()
        payments["amount"] = pd.to_numeric(payments["amount"], errors="coerce").fillna(0)
        received = int(payments["amount"].sum())
        if "pledge_id" in payments:
            paid_by_pledge = payments.groupby("pledge_id")["amount"].sum().to_dict()
    return pledged, received, supporters, paid_by_pledge


def show_progress(pledged, received, supporters, compact=False):
    remaining = max(TARGET_UGX - received, 0)
    percent = min(received / TARGET_UGX, 1.0) if TARGET_UGX else 0
    st.markdown(
        f'''<div class="target-card">
        <div class="target-label">PROJECT FUNDRAISING TARGET</div>
        <div class="target-number">{money(TARGET_UGX)}</div>
        <div style="font-size:.88rem;opacity:.95">Ten Million Uganda Shillings • {PROJECT}</div>
        </div>''',
        unsafe_allow_html=True,
    )
    st.write("")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-label">TOTAL PLEDGED</div><div class="metric-value">{money(pledged)}</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="metric-label">MONEY RECEIVED</div><div class="metric-value">{money(received)}</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="metric-label">SUPPORTERS</div><div class="metric-value">{supporters:,}</div></div>', unsafe_allow_html=True)
    st.write("")
    st.progress(percent, text=f"{percent * 100:.1f}% of the UGX 10,000,000 target received")
    st.caption(f"{money(remaining)} still needed to reach the target. Progress is based on verified payments, not pledges.")


def show_public_page(db):
    # Branding row
    left, middle, right = st.columns([1.05, 3.8, 1.05], vertical_alignment="center")
    with left:
        portrait = ASSETS / "mrs_alice_mugerwa.jpg"
        if portrait.exists():
            st.image(str(portrait), width="stretch")
    with middle:
        st.markdown('<div class="eyebrow">A call to stand together</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-title">God’s Canopy</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="hero-sub">Children’s Center & Day Care</div><div style="color:#df1674;font-weight:800;margin-top:.35rem">NEW VENUE • SEGUKU | EXPANSION PROJECT</div>', unsafe_allow_html=True)
        st.caption("Mrs Alice Mugerwa • Project lead")
    with right:
        logo = ASSETS / "gods_canopy_logo.png"
        if logo.exists():
            st.image(str(logo), width="stretch")

    st.markdown("<div class='callout'><b>Dear Brethren,</b><br/>I humbly invite you to stand with me in faith, love and partnership as we expand God's Canopy Children's Center & Day Care at our new venue in Seguku. The school must vacate its current premises soon, and your support will help us prepare a safe, welcoming and nurturing place where children can learn, grow and thrive.</div>", unsafe_allow_html=True)
    st.write("")

    try:
        pledges, payments = load_data(db)
        pledged, received, supporters, _ = campaign_totals(pledges, payments)
        show_progress(pledged, received, supporters)
    except Exception as exc:
        st.warning("Live fundraising figures are temporarily unavailable. You can still submit your pledge.")
        st.caption(f"Dashboard detail: {exc}")

    st.markdown('<div class="section-heading">Why your support matters</div>', unsafe_allow_html=True)
    w1, w2, w3 = st.columns(3)
    with w1:
        st.markdown("**🏫 A better learning space**\n\nHelp create a bigger, safer and more welcoming environment for children.")
    with w2:
        st.markdown("**📚 Improved facilities**\n\nSupport better early-learning and day-care facilities for daily care and development.")
    with w3:
        st.markdown("**💛 Protect the vision**\n\nHelp the school relocate and continue providing a nurturing, Christ-centred environment.")

    st.divider()
    st.markdown('<div class="section-heading">Make your pledge</div>', unsafe_allow_html=True)
    st.caption("Enter your details and the amount you would like to contribute. You may pay in one instalment or several instalments.")
    with st.form("pledge_form", clear_on_submit=True):
        full_name = st.text_input("Full name *", max_chars=100, placeholder="Enter your full name")
        phone = st.text_input("WhatsApp / mobile number *", max_chars=20, placeholder="e.g. 07XXXXXXXX")
        amount_text = st.text_input("Pledge amount (UGX) *", placeholder="e.g. 100000")
        method = st.radio("Preferred contribution channel", ["MTN Mobile Money", "Airtel Money", "Either / not decided"], horizontal=True)
        note = st.text_area("Optional message to Mrs Alice", max_chars=500, placeholder="Write a short encouragement (optional)")
        submitted = st.form_submit_button("Submit my pledge", type="primary", width="stretch")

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
                st.markdown(f"**Send your contribution to:**\n\n- MTN Mobile Money: **{MTN_NUMBER}**\n- Airtel Money: **{AIRTEL_NUMBER}**")
                st.info("After paying, please send the Mobile Money confirmation to Mrs Alice so the payment can be verified and recorded. Never share your Mobile Money PIN.")
            except Exception as exc:
                st.error("We could not save your pledge. Please try again or contact Mrs Alice.")
                st.caption(f"Technical detail: {exc}")

    st.divider()
    st.markdown('<div class="section-heading">Send your contribution</div>', unsafe_allow_html=True)
    p1, p2 = st.columns(2)
    with p1:
        st.markdown(f"**🟡 MTN Mobile Money**\n\n### {MTN_NUMBER}")
    with p2:
        st.markdown(f"**🔴 Airtel Money**\n\n### {AIRTEL_NUMBER}")
    st.markdown(f"**WhatsApp or call:** {MTN_NUMBER} / {AIRTEL_NUMBER}")
    st.caption("Pledges and payments are recorded separately. Only payments checked by the campaign administrator count towards the amount received.")



def show_delete_tools(db, pledges, payments):
    """Allow an authenticated administrator to remove selected test rows."""
    with st.expander("🧹 Delete test records", expanded=False):
        st.warning(
            "Permanent action: only delete entries that you created for testing. "
            "Do not delete genuine pledges or verified contributions. Deletion cannot be undone."
        )
        record_type = st.radio(
            "Which test record do you want to remove?",
            ["Payment record", "Pledge record"],
            horizontal=True,
            key="delete_record_type",
        )

        if record_type == "Payment record":
            if payments.empty:
                st.info("There are no payment records to delete.")
                return

            pledge_names = {}
            if not pledges.empty:
                pledge_names = dict(zip(pledges["id"].astype(str), pledges["full_name"].astype(str)))

            payment_options = {}
            for _, row in payments.iterrows():
                payment_id = str(row.get("id", ""))
                pledge_id = str(row.get("pledge_id", ""))
                supporter = pledge_names.get(pledge_id, "Supporter record not found")
                amount = money(row.get("amount", 0))
                pay_date = str(row.get("payment_date", "Date not recorded"))
                reference = str(row.get("transaction_reference") or "No transaction reference")
                label = f"{pay_date} | {supporter} | {amount} | {reference} | ID {payment_id[:8]}"
                payment_options[label] = payment_id

            selected_label = st.selectbox(
                "Select the payment record",
                list(payment_options.keys()),
                key="delete_payment_choice",
            )
            st.caption("Deleting this payment removes it from the received total and the associated pledge balance.")
            confirmed = st.checkbox(
                "I confirm this is a test payment and not a genuine contribution.",
                key="confirm_delete_payment",
            )
            typed = st.text_input("Type DELETE to confirm", key="confirm_delete_payment_text")
            if st.button(
                "Permanently delete selected payment",
                type="secondary",
                disabled=not (confirmed and typed.strip() == "DELETE"),
                key="delete_payment_button",
            ):
                try:
                    db.table("payments").delete().eq("id", payment_options[selected_label]).execute()
                    st.success("Selected payment record deleted. Fundraising totals will refresh now.")
                    st.rerun()
                except Exception as exc:
                    st.error("The payment could not be deleted. Check database DELETE permission.")
                    st.caption(str(exc))

        else:
            if pledges.empty:
                st.info("There are no pledge records to delete.")
                return

            pledge_options = {}
            for _, row in pledges.iterrows():
                pledge_id = str(row.get("id", ""))
                label = (
                    f"{row.get('full_name', 'Unknown')} | {row.get('phone', 'No phone')} | "
                    f"{money(row.get('pledge_amount', 0))} | ID {pledge_id[:8]}"
                )
                pledge_options[label] = pledge_id

            selected_label = st.selectbox(
                "Select the pledge record",
                list(pledge_options.keys()),
                key="delete_pledge_choice",
            )
            selected_pledge_id = pledge_options[selected_label]
            linked_payments = 0
            if not payments.empty and "pledge_id" in payments.columns:
                linked_payments = int((payments["pledge_id"].astype(str) == selected_pledge_id).sum())

            if linked_payments:
                st.error(
                    f"This pledge has {linked_payments} linked payment record(s). "
                    "Delete the relevant test payment record(s) first. The pledge can only be deleted after it has no linked payments."
                )
            else:
                st.caption("This pledge has no linked payment records. Deleting it removes its pledged amount from the campaign total.")

            confirmed = st.checkbox(
                "I confirm this is a test pledge and not a genuine supporter commitment.",
                key="confirm_delete_pledge",
                disabled=bool(linked_payments),
            )
            typed = st.text_input(
                "Type DELETE PLEDGE to confirm",
                key="confirm_delete_pledge_text",
                disabled=bool(linked_payments),
            )
            if st.button(
                "Permanently delete selected pledge",
                type="secondary",
                disabled=bool(linked_payments) or not (confirmed and typed.strip() == "DELETE PLEDGE"),
                key="delete_pledge_button",
            ):
                try:
                    db.table("pledges").delete().eq("id", selected_pledge_id).execute()
                    st.success("Selected pledge record deleted. Campaign totals will refresh now.")
                    st.rerun()
                except Exception as exc:
                    st.error("The pledge could not be deleted. Check database DELETE permission.")
                    st.caption(str(exc))

def show_admin_page(db):
    st.title("🔐 Campaign administration")
    if not st.session_state.get("admin_logged_in", False):
        st.write("This area is for authorised campaign administrators only.")
        with st.form("admin_login"):
            password = st.text_input("Administrator password", type="password")
            ok = st.form_submit_button("Sign in", type="primary")
        if ok:
            expected = get_secret("admin", "password")
            if expected and password == expected:
                st.session_state.admin_logged_in = True
                st.rerun()
            st.error("Incorrect password or administrator password not configured.")
        return

    top1, top2 = st.columns([5, 1])
    with top1:
        st.caption("Private supporter register and verified payment records.")
    with top2:
        if st.button("Log out"):
            st.session_state.admin_logged_in = False
            st.rerun()

    try:
        pledges, payments = load_data(db)
    except Exception as exc:
        st.error("Could not load campaign records. Check Supabase connection and permissions.")
        st.caption(str(exc))
        return

    total_pledged, total_paid, supporters, paid_by_pledge = campaign_totals(pledges, payments)
    outstanding = max(total_pledged - total_paid, 0)
    show_progress(total_pledged, total_paid, supporters)
    st.metric("Unpaid / outstanding pledge balance", money(outstanding))

    st.divider()
    st.markdown('<div class="section-heading">Record a verified payment</div>', unsafe_allow_html=True)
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
            already_paid = int(paid_by_pledge.get(str(selected["id"]), 0))
            remaining_on_pledge = max(int(selected["pledge_amount"]) - already_paid, 0)
            if int(payment_amount) > remaining_on_pledge:
                st.error(f"This payment is greater than the remaining pledge balance of {money(remaining_on_pledge)}.")
                st.stop()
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

    st.divider()
    st.markdown('<div class="section-heading">Pledge register</div>', unsafe_allow_html=True)
    if not pledges.empty:
        pledges = pledges.copy()
        pledges["pledge_amount"] = pd.to_numeric(pledges["pledge_amount"], errors="coerce").fillna(0)
        pledges["amount_paid"] = pledges["id"].astype(str).map(lambda x: paid_by_pledge.get(x, 0))
        pledges["balance"] = (pledges["pledge_amount"] - pledges["amount_paid"]).clip(lower=0)
        pledges["payment_status"] = pledges.apply(
            lambda r: "Unpaid" if r["amount_paid"] <= 0 else ("Paid" if r["balance"] <= 0 else "Partially paid"), axis=1
        )
        cols = ["created_at", "full_name", "phone", "pledge_amount", "amount_paid", "balance", "payment_status", "preferred_method", "id"]
        display = pledges[[c for c in cols if c in pledges.columns]].copy().rename(columns={
            "created_at": "Date pledged", "full_name": "Supporter", "phone": "Phone",
            "pledge_amount": "Pledged (UGX)", "amount_paid": "Paid (UGX)",
            "balance": "Balance (UGX)", "payment_status": "Payment status",
            "preferred_method": "Preferred method", "id": "Pledge ID",
        })
        st.dataframe(display, width="stretch", hide_index=True)
        st.download_button("Download pledge register (CSV)", display.to_csv(index=False).encode("utf-8-sig"), "gods_canopy_pledge_register.csv", "text/csv")
    else:
        st.info("No pledge records yet.")

    st.markdown('<div class="section-heading">Payment history</div>', unsafe_allow_html=True)
    if not payments.empty:
        payments = payments.copy()
        if not pledges.empty:
            name_map = dict(zip(pledges["id"].astype(str), pledges["full_name"]))
            payments["supporter"] = payments["pledge_id"].astype(str).map(name_map).fillna("Unknown")
        st.dataframe(payments, width="stretch", hide_index=True)
        st.download_button("Download payment history (CSV)", payments.to_csv(index=False).encode("utf-8-sig"), "gods_canopy_payment_history.csv", "text/csv")
    else:
        st.caption("No payments have been recorded yet.")

    st.divider()
    show_delete_tools(db, pledges, payments)


def main():
    logo = ASSETS / "gods_canopy_logo.png"

    # Display the logo when the asset is present; do not crash if it is absent.
    if logo.exists():
        st.sidebar.image(str(logo), width="stretch")

    st.sidebar.title("God's Canopy")
    page = st.sidebar.radio("Navigate", ["Campaign & Make a Pledge", "Admin Dashboard"])
    db = get_supabase()
    if db is None:
        st.error("Database connection is not configured yet.")
        st.markdown("Add your Supabase URL and service-role API key in `.streamlit/secrets.toml` locally or in Streamlit Community Cloud → App settings → Secrets.")
        st.code('[supabase]\nurl = "https://YOUR-PROJECT.supabase.co"\nservice_role_key = "YOUR-SUPABASE-SECRET-API-KEY"\n\n[admin]\npassword = "YOUR-STRONG-ADMIN-PASSWORD"', language="toml")
        st.stop()
    if page == "Campaign & Make a Pledge":
        show_public_page(db)
    else:
        show_admin_page(db)


if __name__ == "__main__":
    main()