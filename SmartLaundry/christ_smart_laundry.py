from pathlib import Path
from datetime import date, datetime, timedelta
import base64
import uuid

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px

# ------------------------------------------------------------
# CHRIST-inspired Smart Laundry Service Management Dashboard
# Demo application: data is stored in Streamlit session state.
# ------------------------------------------------------------

st.set_page_config(
    page_title="CHRIST | Smart Laundry",
    page_icon="🧺",
    layout="wide",
    initial_sidebar_state="expanded",
)

MAROON = "#7A1832"
DARK_MAROON = "#4C1023"
GOLD = "#C6A15B"
INK = "#24212A"
MUTED = "#77727A"
PALE = "#F7F4F2"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
    html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; }}
    .stApp {{ background: #F7F6F5; color: {INK}; }}
    [data-testid="stHeader"] {{ background: rgba(255,255,255,0); }}
    [data-testid="stSidebar"] {{ background: #25151C; }}
    [data-testid="stSidebar"] * {{ color: #F8F3F4 !important; }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label {{ padding: 7px 4px; }}
    h1, h2, h3 {{ color: {DARK_MAROON}; }}
    .eyebrow {{ color:{MAROON}; letter-spacing:2px; font-size:11px; font-weight:700; }}
    .section-title {{ font-family:'Playfair Display',serif; font-size:30px; color:{DARK_MAROON}; }}
    .subtle {{ color:{MUTED}; font-size:14px; }}
    div.stButton > button {{ background:{MAROON}; color:white; border:0; border-radius:9px; padding:.55rem 1rem; }}
    div.stButton > button:hover {{ background:{DARK_MAROON}; color:white; border:0; }}
    div[data-testid="stMetric"] {{ background:white; padding:18px 18px; border:1px solid #EEE7E8; border-radius:14px; box-shadow:0 4px 16px rgba(50,20,30,.04); }}
    div[data-testid="stForm"] {{ background:white; padding:20px; border:1px solid #EEE7E8; border-radius:14px; }}
    div[data-testid="stDataFrame"] {{ border:1px solid #EEE7E8; border-radius:12px; }}
    .pill {{ display:inline-block; padding:5px 10px; border-radius:20px; background:#F2E5E9; color:{MAROON}; font-size:12px; font-weight:700; }}
    .footer {{ color:#89828A; font-size:12px; text-align:center; padding:24px 0 8px; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------- Demo data -------------------------

def seed_orders():
    now = datetime.now()
    sample = [
        ("CU24001", "Aarav Nair", "Boys Hostel", "Wash & Fold", 12, 180, "Washing", now - timedelta(hours=4)),
        ("CU24002", "Diya Thomas", "Girls Hostel", "Wash & Iron", 8, 160, "Ready for Pickup", now - timedelta(days=1)),
        ("CU24003", "Ishaan Roy", "Boys Hostel", "Express Wash", 5, 150, "Picked Up", now - timedelta(hours=2)),
        ("CU24004", "Meera Das", "Girls Hostel", "Dry Cleaning", 3, 240, "Delivered", now - timedelta(days=2)),
        ("CU24005", "Rohan Mathew", "Boys Hostel", "Wash & Fold", 10, 150, "Booked", now - timedelta(minutes=30)),
        ("CU24006", "Ananya Rao", "Girls Hostel", "Wash & Iron", 7, 140, "Drying", now - timedelta(hours=5)),
    ]
    return pd.DataFrame(sample, columns=[
        "Order ID", "Student", "Hostel", "Service", "Quantity",
        "Amount (₹)", "Status", "Created At"
    ])

if "orders" not in st.session_state:
    st.session_state.orders = seed_orders()
if "feedback" not in st.session_state:
    st.session_state.feedback = []
if "notifications" not in st.session_state:
    st.session_state.notifications = [
        "Welcome to Smart Laundry. Book a pickup in a few clicks.",
        "Demo notice: service timings may vary by hostel.",
    ]
if "student_name" not in st.session_state:
    st.session_state.student_name = ""
if "student_id" not in st.session_state:
    st.session_state.student_id = ""

orders = st.session_state.orders

# ------------------------- Hero video -------------------------

def render_hero():
    video_path = Path(__file__).with_name("Video.mp4")
    video_markup = ""
    if video_path.exists():
        encoded = base64.b64encode(video_path.read_bytes()).decode("utf-8")
        video_markup = f"""
        <video class="hero-video" autoplay muted loop playsinline preload="auto">
          <source src="data:video/mp4;base64,{encoded}" type="video/mp4">
        </video>"""
    else:
        video_markup = '<div class="hero-fallback"></div>'

    hero_html = f"""
    <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
      * {{ box-sizing:border-box; }}
      html,body {{ margin:0; width:100%; height:100%; overflow:hidden; }}
      .hero {{ position:relative; width:100%; height:100vh; min-height:650px;
               overflow:hidden; background:#25151C; color:white; }}
      .hero-video,.hero-fallback {{ position:absolute; inset:0; width:100%; height:100%;
               object-fit:cover; }}
      .hero-fallback {{ background:linear-gradient(120deg,#25151C,#7A1832 55%,#171016); }}
      .shade {{ position:absolute; inset:0;
               background:linear-gradient(90deg,rgba(17,10,14,.76),rgba(17,10,14,.35) 60%,rgba(17,10,14,.2)),
                          linear-gradient(0deg,rgba(17,10,14,.32),transparent 50%); }}
      .nav {{ position:absolute; top:0; left:0; right:0; padding:25px 6%;
             display:flex; align-items:center; justify-content:space-between;
             border-bottom:1px solid rgba(255,255,255,.22); }}
      .brand {{ display:flex; gap:13px; align-items:center; }}
      .crest {{ width:43px; height:43px; border:1px solid #D7B76D; border-radius:50%;
               display:grid; place-items:center; color:#E4C77F; font-size:22px; }}
      .brand-name {{ font:700 18px Arial,sans-serif; letter-spacing:2px; }}
      .brand-sub {{ font:10px Arial,sans-serif; letter-spacing:1.5px; opacity:.8; margin-top:4px; }}
      .nav-tag {{ font:11px Arial,sans-serif; letter-spacing:2px; color:#E4C77F; }}
      .hero-copy {{ position:absolute; left:9%; top:50%; transform:translateY(-43%); max-width:760px; }}
      .kicker {{ color:#E4C77F; font:700 11px Arial,sans-serif; letter-spacing:4px; }}
      h1 {{ font:700 clamp(44px,6.5vw,86px)/1.03 Georgia,serif; margin:22px 0 18px; }}
      h1 span {{ color:#E4C77F; }}
      .desc {{ font:16px/1.8 Arial,sans-serif; color:rgba(255,255,255,.86); max-width:560px; }}
      .line {{ width:74px; height:3px; background:#D4B56C; margin:25px 0; }}
      .tagline {{ font:11px Arial,sans-serif; letter-spacing:3px; color:rgba(255,255,255,.72); }}
      .bottom {{ position:absolute; bottom:28px; left:6%; right:6%; display:flex;
                justify-content:space-between; color:rgba(255,255,255,.7);
                font:10px Arial,sans-serif; letter-spacing:2px; }}
      @media(max-width:650px) {{ .nav-tag {{ display:none; }} .hero-copy {{ left:7%; right:7%; }}
        .desc {{ font-size:14px; }} .bottom {{ font-size:8px; }} }}
    </style></head><body>
    <section class="hero">
      {video_markup}
      <div class="shade"></div>
      <div class="nav">
        <div class="brand"><div class="crest">✦</div><div>
          <div class="brand-name">CHRIST</div>
          <div class="brand-sub">DEEMED TO BE UNIVERSITY · BENGALURU</div>
        </div></div>
        <div class="nav-tag">EXCELLENCE &amp; SERVICE</div>
      </div>
      <div class="hero-copy">
        <div class="kicker">CAMPUS LIFE, MADE SIMPLER</div>
        <h1>Fresh clothes.<br><span>Clear mind.</span></h1>
        <div class="line"></div>
        <p class="desc">A smarter laundry experience for the CHRIST community.
        Schedule a pickup, follow every wash cycle and collect your clothes
        without disrupting your day.</p>
        <div class="tagline">SMART LAUNDRY SERVICE · STUDENT CONVENIENCE</div>
      </div>
      <div class="bottom"><span>CHRIST · BENGALURU</span><span>WASH · CARE · REPEAT</span></div>
    </section></body></html>
    """
    components.html(hero_html, height=760, scrolling=False)

# ------------------------- Sidebar -------------------------

with st.sidebar:
    st.markdown("## ✦ CHRIST")
    st.caption("SMART LAUNDRY SERVICES")
    st.markdown("---")
    page = st.radio(
        "NAVIGATION",
        ["Home", "Book a Laundry", "Track Orders", "Payments", "Admin Dashboard", "Feedback"],
        label_visibility="visible",
    )
    st.markdown("---")
    st.markdown("**STUDENT PROFILE**")
    name_input = st.text_input("Student name", value=st.session_state.student_name, key="profile_name")
    id_input = st.text_input("Student ID", value=st.session_state.student_id, key="profile_id")
    if st.button("Update profile", use_container_width=True):
        st.session_state.student_name = name_input.strip()
        st.session_state.student_id = id_input.strip()
        st.success("Profile updated.")
    st.markdown("---")
    st.caption("DEMO APPLICATION · NOT AN OFFICIAL UNIVERSITY PORTAL")

# ------------------------- Shared helpers -------------------------

def section_heading(kicker, title, subtitle=""):
    st.markdown(f'<div class="eyebrow">{kicker}</div><div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="subtle">{subtitle}</div>', unsafe_allow_html=True)
    st.write("")

def status_badge(status):
    colors = {
        "Booked": "#F0E7D5", "Picked Up": "#E4EDF8", "Washing": "#E8E2F4",
        "Drying": "#F9E9D8", "Ready for Pickup": "#DDF0E5", "Delivered": "#E7E7E7"
    }
    return f'<span style="background:{colors.get(status, "#eee")};padding:5px 10px;border-radius:20px;font-size:12px;">{status}</span>'

def add_notification(message):
    st.session_state.notifications.insert(0, message)
    st.session_state.notifications = st.session_state.notifications[:8]

# ------------------------- Pages -------------------------

if page == "Home":
    render_hero()
    st.write("")
    section_heading("YOUR CAMPUS CONVENIENCE", "Laundry, on your schedule",
                    "Everything you need to manage your laundry in one place.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total orders", len(orders), "All demo bookings")
    c2.metric("In progress", int(orders["Status"].isin(["Booked", "Picked Up", "Washing", "Drying"]).sum()))
    c3.metric("Ready to collect", int((orders["Status"] == "Ready for Pickup").sum()))
    c4.metric("Completed", int((orders["Status"] == "Delivered").sum()))
    st.write("")
    left, right = st.columns([1.35, 1])
    with left:
        st.markdown("### How it works")
        steps = [
            ("01", "Book a pickup", "Choose your service, quantity and convenient pickup slot."),
            ("02", "We take care", "Our laundry team washes, dries and prepares your clothes."),
            ("03", "Track in real time", "Follow the order status from pickup to ready for collection."),
        ]
        for n, title, desc in steps:
            st.markdown(f"**{n}  ·  {title}**")
            st.caption(desc)
    with right:
        st.markdown("### Latest updates")
        for note in st.session_state.notifications[:4]:
            st.info(note, icon="🔔")
    st.markdown("---")
    st.markdown("### Service menu")
    service_cols = st.columns(4)
    services = [("Wash & Fold", "₹15 / item", "Everyday laundry"),
                ("Wash & Iron", "₹20 / item", "Washed and pressed"),
                ("Express Wash", "₹30 / item", "Priority processing"),
                ("Dry Cleaning", "₹80 / item", "Delicate garment care")]
    for col, (service, price, detail) in zip(service_cols, services):
        with col:
            st.markdown(f"**{service}**")
            st.markdown(f"<span class='pill'>{price}</span>", unsafe_allow_html=True)
            st.caption(detail)

elif page == "Book a Laundry":
    section_heading("NEW SERVICE REQUEST", "Book your laundry",
                    "Enter your details and select a pickup slot.")
    prices = {"Wash & Fold": 15, "Wash & Iron": 20, "Express Wash": 30, "Dry Cleaning": 80}
    with st.form("booking_form", clear_on_submit=True):
        a, b = st.columns(2)
        with a:
            student = st.text_input("Student name", value=st.session_state.student_name, placeholder="Your full name")
            student_id = st.text_input("Student ID", value=st.session_state.student_id, placeholder="e.g. 246001")
            hostel = st.selectbox("Hostel / Residence", ["Boys Hostel", "Girls Hostel", "Off-campus"])
            service = st.selectbox("Laundry service", list(prices.keys()))
        with b:
            quantity = st.number_input("Number of garments", min_value=1, max_value=100, value=5)
            pickup_date = st.date_input("Preferred pickup date", min_value=date.today())
            pickup_slot = st.selectbox("Pickup time", ["7:00–9:00 AM", "9:00–11:00 AM", "1:00–3:00 PM", "5:00–7:00 PM"])
            special = st.text_input("Special instructions (optional)", placeholder="Separate whites, delicate items...")
        amount = int(quantity) * prices[service]
        st.markdown(f"### Estimated total: ₹{amount:,}")
        submitted = st.form_submit_button("Confirm laundry booking", use_container_width=True)
        if submitted:
            if not student.strip() or not student_id.strip():
                st.error("Please enter both your name and student ID.")
            else:
                order_id = "CU" + uuid.uuid4().hex[:6].upper()
                new_row = {
                    "Order ID": order_id, "Student": student.strip(), "Hostel": hostel,
                    "Service": service, "Quantity": int(quantity), "Amount (₹)": amount,
                    "Status": "Booked", "Created At": datetime.now(),
                    "Pickup Date": str(pickup_date), "Pickup Slot": pickup_slot,
                    "Student ID": student_id.strip(), "Instructions": special
                }
                st.session_state.orders = pd.concat(
                    [st.session_state.orders, pd.DataFrame([new_row])], ignore_index=True
                )
                st.session_state.student_name = student.strip()
                st.session_state.student_id = student_id.strip()
                add_notification(f"Booking {order_id} confirmed for {student}.")
                st.success(f"Booking confirmed! Your order ID is **{order_id}**.")
                st.toast("Laundry booking created successfully!")

elif page == "Track Orders":
    section_heading("ORDER CENTRE", "Track your laundry",
                    "Check the latest processing stage of your laundry request.")
    search_id = st.text_input("Enter order ID", placeholder="e.g. CU24001")
    view = orders.copy()
    if search_id.strip():
        view = view[view["Order ID"].str.contains(search_id.strip(), case=False, na=False)]
    if "student_id" in st.session_state and st.session_state.student_id:
        st.caption("Tip: use your order ID to find a specific booking.")
    if view.empty:
        st.warning("No matching orders found.")
    else:
        for _, row in view.sort_values("Created At", ascending=False).iterrows():
            with st.container(border=True):
                x, y, z = st.columns([1.2, 2, 1])
                x.markdown(f"**{row['Order ID']}**")
                y.markdown(f"**{row['Service']}** · {row['Quantity']} garments")
                z.markdown(status_badge(row["Status"]), unsafe_allow_html=True)
                st.caption(f"{row['Student']}  ·  {row['Hostel']}  ·  ₹{row['Amount (₹)']}")
                stages = ["Booked", "Picked Up", "Washing", "Drying", "Ready for Pickup", "Delivered"]
                st.progress((stages.index(row["Status"]) + 1) / len(stages) if row["Status"] in stages else 0)
                st.caption(" → ".join(stages))

elif page == "Payments":
    section_heading("PAYMENT CENTRE", "Payments & billing",
                    "Review order charges. Payment processing below is a demonstration only.")
    if orders.empty:
        st.info("No orders available.")
    else:
        payment_df = orders[["Order ID", "Student", "Service", "Amount (₹)", "Status"]].copy()
        payment_df["Payment status"] = payment_df["Status"].apply(
            lambda s: "Paid (demo)" if s == "Delivered" else "Pending"
        )
        st.dataframe(payment_df, use_container_width=True, hide_index=True)
        total = int(orders["Amount (₹)"].sum())
        paid = int(orders.loc[orders["Status"] == "Delivered", "Amount (₹)"].sum())
        a, b, c = st.columns(3)
        a.metric("Total billed", f"₹{total:,}")
        b.metric("Paid (delivered demo orders)", f"₹{paid:,}")
        c.metric("Pending", f"₹{total-paid:,}")
        st.warning("This prototype does not collect money or connect to a payment gateway.")

elif page == "Admin Dashboard":
    section_heading("OPERATIONS & INSIGHTS", "Admin dashboard",
                    "Monitor laundry activity and update order progress.")
    total_revenue = int(orders["Amount (₹)"].sum()) if not orders.empty else 0
    a, b, c, d = st.columns(4)
    a.metric("Orders", len(orders))
    b.metric("Revenue", f"₹{total_revenue:,}")
    c.metric("Active", int(orders["Status"].isin(["Booked", "Picked Up", "Washing", "Drying"]).sum()))
    d.metric("Delivered", int((orders["Status"] == "Delivered").sum()))
    st.markdown("### Order status management")
    if not orders.empty:
        selected_id = st.selectbox("Select order", orders["Order ID"].tolist())
        current_status = orders.loc[orders["Order ID"] == selected_id, "Status"].iloc[0]
        statuses = ["Booked", "Picked Up", "Washing", "Drying", "Ready for Pickup", "Delivered"]
        new_status = st.selectbox("Update status", statuses, index=statuses.index(current_status))
        if st.button("Save status update"):
            st.session_state.orders.loc[
                st.session_state.orders["Order ID"] == selected_id, "Status"
            ] = new_status
            add_notification(f"Order {selected_id} status updated to {new_status}.")
            st.success("Order status updated.")
            st.rerun()
    st.markdown("### Service performance")
    if not orders.empty:
        chart_data = orders.groupby("Service", as_index=False).agg(
            Orders=("Order ID", "count"), Revenue=("Amount (₹)", "sum")
        )
        p, q = st.columns(2)
        with p:
            st.plotly_chart(px.bar(chart_data, x="Service", y="Orders",
                title="Orders by service", color_discrete_sequence=[MAROON]), use_container_width=True)
        with q:
            st.plotly_chart(px.pie(chart_data, names="Service", values="Revenue",
                title="Revenue mix", hole=.55), use_container_width=True)
        st.markdown("### All bookings")
        st.dataframe(orders.sort_values("Created At", ascending=False),
                     use_container_width=True, hide_index=True)
        csv = orders.to_csv(index=False).encode("utf-8")
        st.download_button("Download bookings as CSV", csv,
                           file_name="christ_laundry_orders.csv", mime="text/csv")
    else:
        st.info("No bookings yet.")

elif page == "Feedback":
    section_heading("STUDENT VOICE", "Share your experience",
                    "Your feedback helps improve campus laundry services.")
    with st.form("feedback_form", clear_on_submit=True):
        f_name = st.text_input("Name", value=st.session_state.student_name)
        rating = st.slider("Rate the service", 1, 5, 4)
        category = st.selectbox("What is your feedback about?",
                                ["Pickup experience", "Washing quality", "Delivery time", "Pricing", "Other"])
        comment = st.text_area("Comments", placeholder="Tell us what went well or what we can improve...")
        if st.form_submit_button("Submit feedback"):
            if not f_name.strip() or not comment.strip():
                st.error("Please enter your name and a comment.")
            else:
                st.session_state.feedback.append({
                    "Name": f_name, "Rating": rating, "Category": category,
                    "Comment": comment, "Submitted": datetime.now().strftime("%d %b %Y, %I:%M %p")
                })
                st.success("Thank you for your feedback!")
    if st.session_state.feedback:
        st.markdown("### Recent feedback")
        st.dataframe(pd.DataFrame(st.session_state.feedback),
                     use_container_width=True, hide_index=True)

st.markdown('<div class="footer">CHRIST (Deemed to be University) · Smart Laundry Service Management · Academic prototype</div>',
            unsafe_allow_html=True)
