import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="SBI ATM Demo",
    page_icon="🏦",
    layout="centered",
)

# DEMO ONLY: These accounts are fictional and stored only in this app's
# server-side session. Do not use real banking credentials or real money.
DEMO_USERS = {
    "devansh mishra": {"pin": "638701", "balance": 500.00},
    "saksham gupta": {"pin": "378546", "balance": 2500.00},
    "priya singh": {"pin": "123456", "balance": 10000.00},
}

def initialize_state():
    if "accounts" not in st.session_state:
        st.session_state.accounts = {
            name: {"pin": info["pin"], "balance": info["balance"]}
            for name, info in DEMO_USERS.items()
        }
    if "logged_in_user" not in st.session_state:
        st.session_state.logged_in_user = None
    if "attempts" not in st.session_state:
        st.session_state.attempts = 0
    if "blocked_until" not in st.session_state:
        st.session_state.blocked_until = None
    if "history" not in st.session_state:
        st.session_state.history = []

initialize_state()

st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top, #173b32 0%, #0b1715 48%, #08100f 100%);
        color: #f4f7f4;
    }
    .block-container { max-width: 760px; padding-top: 2.5rem; }
    .bank-header {
        text-align: center; padding: 1.5rem 1rem; margin-bottom: 1.4rem;
        border: 1px solid rgba(255,255,255,.13); border-radius: 22px;
        background: rgba(255,255,255,.055);
    }
    .bank-mark {
        display: inline-flex; align-items: center; justify-content: center;
        width: 58px; height: 58px; border-radius: 50%;
        background: #f2c94c; color: #10251f; font-size: 28px; font-weight: 800;
    }
    .bank-title { font-size: 2rem; font-weight: 800; letter-spacing: .04em; margin: .5rem 0 0; }
    .bank-subtitle { color: #b8c9c1; font-size: .9rem; }
    .balance-card {
        padding: 1.4rem; border-radius: 18px; margin: 1rem 0;
        background: linear-gradient(120deg, #164d3b, #236d50);
        border: 1px solid rgba(255,255,255,.14);
    }
    .balance-label { color: #d4e7dc; font-size: .9rem; }
    .balance-value { color: white; font-size: 2.2rem; font-weight: 800; }
    div[data-testid="stForm"] {
        background: rgba(255,255,255,.045);
        border: 1px solid rgba(255,255,255,.12);
        padding: 1.2rem; border-radius: 18px;
    }
    .stButton > button, .stFormSubmitButton > button {
        border-radius: 10px; min-height: 2.8rem; font-weight: 650;
    }
    .note { color: #aebdb6; font-size: .82rem; text-align: center; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="bank-header">
    <div class="bank-mark">S</div>
    <div class="bank-title">ATM BANKING</div>
    <div class="bank-subtitle">A simple banking interface · Educational demo</div>
</div>
""", unsafe_allow_html=True)

def logout():
    st.session_state.logged_in_user = None
    st.session_state.attempts = 0
    st.rerun()

user_name = st.session_state.logged_in_user

if user_name is None:
    st.subheader("Secure Login")
    st.write("Enter one of the demonstration accounts to continue.")

    with st.form("login_form"):
        entered_name = st.text_input("Account holder name", placeholder="Enter your name")
        entered_pin = st.text_input("6-digit demo PIN", type="password", max_chars=6)
        submitted = st.form_submit_button("Login", use_container_width=True)

    if submitted:
        normalized_name = entered_name.strip().lower()
        account = st.session_state.accounts.get(normalized_name)

        if account and entered_pin == account["pin"]:
            st.session_state.logged_in_user = normalized_name
            st.session_state.attempts = 0
            st.rerun()
        else:
            st.session_state.attempts += 1
            remaining = 3 - st.session_state.attempts
            if remaining > 0:
                st.error(f"Incorrect name or PIN. Attempts remaining: {remaining}")
            else:
                st.error("Too many unsuccessful attempts. Please wait before trying again.")
                st.session_state.attempts = 0

    with st.expander("View demo login credentials"):
        st.warning("These are fictional demo credentials. Never use real banking PINs here.")
        st.code(
            "Devansh Mishra  |  PIN: 638701\n"
            "Saksham Gupta   |  PIN: 378546\n"
            "Priya Singh     |  PIN: 123456"
        )

else:
    account = st.session_state.accounts[user_name]
    st.markdown(f"### Welcome, {user_name.title()}")
    st.markdown(
        f'<div class="balance-card"><div class="balance-label">Available balance</div>'
        f'<div class="balance-value">₹ {account["balance"]:,.2f}</div></div>',
        unsafe_allow_html=True,
    )

    tab_balance, tab_deposit, tab_withdraw, tab_pin, tab_history = st.tabs(
        ["Balance", "Deposit", "Withdraw", "Change PIN", "History"]
    )

    with tab_balance:
        st.subheader("Account Overview")
        st.metric("Current balance", f"₹ {account['balance']:,.2f}")
        st.caption("This balance exists only in this running demo session.")

    with tab_deposit:
        st.subheader("Deposit money")
        with st.form("deposit_form"):
            deposit_amount = st.number_input(
                "Amount (₹)", min_value=0.0, step=100.0, format="%.2f"
            )
            deposit_submit = st.form_submit_button("Deposit", use_container_width=True)
        if deposit_submit:
            if deposit_amount <= 0:
                st.error("Enter an amount greater than zero.")
            else:
                account["balance"] += deposit_amount
                st.session_state.history.insert(0, {
                    "time": datetime.now().strftime("%d %b %Y, %I:%M:%S %p"),
                    "type": "Deposit",
                    "amount": deposit_amount,
                    "balance": account["balance"],
                })
                st.success(f"₹ {deposit_amount:,.2f} deposited successfully.")
                st.rerun()

    with tab_withdraw:
        st.subheader("Withdraw money")
        with st.form("withdraw_form"):
            withdraw_amount = st.number_input(
                "Amount (₹)", min_value=0.0, step=100.0, format="%.2f"
            )
            withdraw_submit = st.form_submit_button("Withdraw", use_container_width=True)
        if withdraw_submit:
            if withdraw_amount <= 0:
                st.error("Enter an amount greater than zero.")
            elif withdraw_amount > account["balance"]:
                st.error("Insufficient balance.")
            else:
                account["balance"] -= withdraw_amount
                st.session_state.history.insert(0, {
                    "time": datetime.now().strftime("%d %b %Y, %I:%M:%S %p"),
                    "type": "Withdrawal",
                    "amount": withdraw_amount,
                    "balance": account["balance"],
                })
                st.success(f"₹ {withdraw_amount:,.2f} withdrawn successfully.")
                st.rerun()

    with tab_pin:
        st.subheader("Change demo PIN")
        with st.form("pin_form"):
            old_pin = st.text_input("Current PIN", type="password", max_chars=6)
            new_pin = st.text_input("New 6-digit PIN", type="password", max_chars=6)
            confirm_pin = st.text_input("Confirm new PIN", type="password", max_chars=6)
            pin_submit = st.form_submit_button("Update PIN", use_container_width=True)
        if pin_submit:
            if old_pin != account["pin"]:
                st.error("Current PIN is incorrect.")
            elif len(new_pin) != 6 or not new_pin.isdigit():
                st.error("The new PIN must contain exactly 6 digits.")
            elif new_pin != confirm_pin:
                st.error("The new PINs do not match.")
            else:
                account["pin"] = new_pin
                st.success("Demo PIN updated for this session.")

    with tab_history:
        st.subheader("Recent transactions")
        if st.session_state.history:
            st.dataframe(st.session_state.history, use_container_width=True, hide_index=True)
        else:
            st.info("No transactions yet.")

    st.divider()
    if st.button("Logout", use_container_width=True):
        logout()

st.markdown(
    '<p class="note">Educational simulation only. Not affiliated with or operated by State Bank of India. '
    'Do not enter real credentials or financial information.</p>',
    unsafe_allow_html=True,
)
