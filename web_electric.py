import streamlit as st
import json
import os
import csv
import io

DATA_FILE = "houses_data.json"

# ==========================================
# 1. ฟังก์ชันจัดการข้อมูลและการคำนวณ
# ==========================================
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def calculate_electric(prev_m, curr_m):
    units = round(curr_m - prev_m, 2)
    if units <= 50:
        rate = 3.0
        tier_name = "🟢 ใช้น้อย (0-50 หน่วย)"
    elif units <= 150:
        rate = 4.0
        tier_name = "🟡 ใช้ปานกลาง (51-150 หน่วย)"
    else:
        rate = 5.0
        tier_name = "🔴 ใช้เยอะ (>150 หน่วย)"
        
    bill = round(units * rate, 2)
    detail_text = (
        f"1. **หาหน่วยที่ใช้:** {curr_m:,.2f} - {prev_m:,.2f} = **`{units:,.2f} หน่วย`**\n"
        f"2. **เกณฑ์อัตราค่าไฟ:** เข้าเกณฑ์ **{tier_name}** คิดหน่วยละ **`{rate:.2f} บาท`**\n"
        f"3. **คำนวณยอดชำระ:** {units:,.2f} หน่วย × {rate:.2f} บาท = **`{bill:,.2f} บาท`**"
    )
    return units, rate, tier_name, bill, detail_text

def convert_to_csv(data):
    output = io.StringIO()
    output.write('\ufeff')
    writer = csv.writer(output)
    writer.writerow(["ลำดับ", "ชื่อเจ้าของบ้าน", "มิเตอร์เดือนก่อน", "มิเตอร์ปัจจุบัน", "หน่วยที่ใช้ (หน่วย)", "เกณฑ์", "เรท (บาท/หน่วย)", "ยอดชำระ (บาท)"])
    for idx, h in enumerate(data, start=1):
        writer.writerow([idx, h["name"], h["prev_meter"], h["curr_meter"], h["units"], h["tier"], h["rate"], h["bill"]])
    return output.getvalue().encode("utf-8")

# ฟังก์ชันแสดงกล่องเงื่อนไขและขั้นตอนการทำงานของระบบ
def render_system_rules():
    st.subheader("📖 เงื่อนไขและหลักการทำงานของระบบ")
    
    col_r1, col_r2 = st.columns(2)
    with col_r1:
        st.markdown("#### 1. เกณฑ์อัตราค่าไฟฟ้า (แบบอัตราก้าวหน้า)")
        st.table([
            {"ระดับการใช้ไฟ": "🟢 ระดับที่ 1 (ใช้น้อย)", "จำนวนหน่วย (หน่วย)": "0 – 50 หน่วย", "อัตราค่าไฟ": "3.00 บาท / หน่วย"},
            {"ระดับการใช้ไฟ": "🟡 ระดับที่ 2 (ปานกลาง)", "จำนวนหน่วย (หน่วย)": "51 – 150 หน่วย", "อัตราค่าไฟ": "4.00 บาท / หน่วย"},
            {"ระดับการใช้ไฟ": "🔴 ระดับที่ 3 (ใช้เยอะ)", "จำนวนหน่วย (หน่วย)": "มากกว่า 150 หน่วย", "อัตราค่าไฟ": "5.00 บาท / หน่วย"},
        ])
        st.caption("สูตรคำนวณ: `ยอดชำระ (บาท) = (มิเตอร์ปัจจุบัน - มิเตอร์เดือนก่อน) × อัตราค่าไฟตามเกณฑ์`")

    with col_r2:
        st.markdown("#### 2. เงื่อนไขการตรวจสอบและขั้นตอนการทำงาน")
        st.markdown("""
        * **เงื่อนไขตรวจสอบข้อมูล (Validation):**
          1. ชื่อเจ้าของบ้านต้องไม่เว้นว่าง
          2. เลขมิเตอร์เดือนปัจจุบัน **ต้องมากกว่าหรือเท่ากับ** เดือนก่อนเสมอ (ป้องกันหน่วยติดลบ)
        * **ขั้นตอนการทำงานของระบบ (Workflow):**
          1. **รับข้อมูล:** กรอกชื่อและเลขมิเตอร์ผ่านแถบเมนูด้านซ้าย
          2. **ประมวลผล:** ระบบคำนวณส่วนต่างหน่วยไฟและคัดแยกเรทราคาอัตโนมัติ
          3. **บันทึกถาวร:** จัดเก็บข้อมูลลงฐานข้อมูลไฟล์ JSON (`houses_data.json`)
          4. **สรุปผล & ส่งออก:** แสดงตาราง กราฟเปรียบเทียบ และส่งออกเป็นไฟล์ Excel/CSV ได้ทันที
        """)

# ==========================================
# 2. ตั้งค่าหน้าเว็บและระบบสลับโหมด ขาว-ดำ
# ==========================================
st.set_page_config(page_title="Smart Electric Dashboard", page_icon="⚡", layout="wide")

if "houses_data" not in st.session_state:
    st.session_state.houses_data = load_data()

with st.sidebar:
    dark_mode = st.toggle("🌙 โหมดพื้นหลังสีดำ (Dark Mode)", value=False)
    st.divider()

if dark_mode:
    bg_main = "#0f172a"
    bg_sidebar = "#1e293b"
    bg_card = "#1e293b"
    bg_input = "#334155"
    border_card = "#475569"
    text_main = "#f8fafc"
    text_sub = "#cbd5e1"
    code_bg = "#334155"
    code_text = "#38bdf8"
else:
    bg_main = "#ffffff"
    bg_sidebar = "#f1f5f9"
    bg_card = "#f8fafc"
    bg_input = "#ffffff"
    border_card = "#cbd5e1"
    text_main = "#0f172a"
    text_sub = "#475569"
    code_bg = "#e2e8f0"
    code_text = "#0369a1"

st.markdown(f"""
<style>
    .stApp, header[data-testid="stHeader"] {{
        background-color: {bg_main};
        color: {text_main};
    }}
    section[data-testid="stSidebar"] {{
        background-color: {bg_sidebar};
    }}
    h1, h2, h3, h4, p, label, li, td, th, .stMarkdown, button[data-baseweb="tab"] {{
        color: {text_main} !important;
    }}
    input, div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="select"] > div {{
        background-color: {bg_input} !important;
        color: {text_main} !important;
        border-color: {border_card} !important;
    }}
    input::placeholder {{
        color: {text_sub} !important;
        opacity: 0.7;
    }}
    button[data-testid="stNumberInputStepUp"], button[data-testid="stNumberInputStepDown"] {{
        background-color: {bg_input} !important;
        color: {text_main} !important;
        border-color: {border_card} !important;
    }}
    details, summary, table {{
        background-color: {bg_card} !important;
        color: {text_main} !important;
        border-color: {border_card} !important;
    }}
    code {{
        background-color: {code_bg} !important;
        color: {code_text} !important;
        font-weight: bold;
    }}
    div[data-testid="stMetric"] {{
        background-color: {bg_card};
        border: 1px solid {border_card};
        border-left: 5px solid #f59e0b;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    }}
    div[data-testid="stMetric"] label {{
        color: {text_sub} !important;
    }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
        color: {text_main} !important;
    }}
    .main-header {{
        background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
        padding: 20px 25px;
        border-radius: 12px;
        margin-bottom: 20px;
    }}
    .main-header h1 {{
        color: #ffffff !important;
        margin: 0;
        font-size: 1.8rem;
    }}
    .main-header p {{
        color: #dbeafe !important;
        margin: 5px 0 0 0;
        font-size: 0.95rem;
    }}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. แถบด้านข้าง (Sidebar): ฟอร์มกรอกข้อมูล + เกณฑ์ราคา
# ==========================================
with st.sidebar:
    st.header("📝 บันทึกมิเตอร์ไฟฟ้า")
    with st.form("meter_form", clear_on_submit=True):
        owner_name = st.text_input("ชื่อเจ้าของบ้าน", placeholder="เช่น บ้านคุณสมชาย")
        prev_meter = st.number_input("เลขมิเตอร์เดือนก่อน (หน่วย)", min_value=0.0, step=1.0)
        curr_meter = st.number_input("เลขมิเตอร์เดือนปัจจุบัน (หน่วย)", min_value=0.0, step=1.0)
        submitted = st.form_submit_button("⚡ คำนวณและบันทึกข้อมูล", type="primary", use_container_width=True)

    if submitted:
        if owner_name.strip() == "":
            st.warning("⚠️ กรุณากรอกชื่อเจ้าของบ้าน")
        elif curr_meter < prev_meter:
            st.error("❌ มิเตอร์ปัจจุบันต้องไม่น้อยกว่าเดือนก่อน")
        else:
            units, rate, tier_name, bill, detail_text = calculate_electric(prev_meter, curr_meter)
            st.session_state.houses_data.append({
                "name": owner_name.strip(),
                "prev_meter": prev_meter,
                "curr_meter": curr_meter,
                "units": units,
                "tier": tier_name,
                "rate": rate,
                "bill": bill,
                "detail": detail_text
            })
            save_data(st.session_state.houses_data)
            st.toast(f"บันทึกข้อมูล {owner_name} เรียบร้อย!", icon="✅")
            if units <= 50:
                st.balloons()

    st.divider()
    with st.expander("📌 เกณฑ์อัตราค่าไฟฟ้า", expanded=True):
        st.markdown("""
        - **0 – 50 หน่วย:** `3.00 บาท/หน่วย`
        - **51 – 150 หน่วย:** `4.00 บาท/หน่วย`
        - **มากกว่า 150 หน่วย:** `5.00 บาท/หน่วย`
        """)

# ==========================================
# 4. พื้นที่แสดงผลหลัก (Main Dashboard)
# ==========================================
st.markdown("""
<div class="main-header">
    <h1>⚡ Smart Electric Billing Dashboard</h1>
    <p>ระบบบริหารจัดการและคำนวณค่าไฟฟ้าอัจฉริยะ บันทึกข้อมูลอัตโนมัติ พร้อมรายงานสรุป</p>
</div>
""", unsafe_allow_html=True)

if len(st.session_state.houses_data) > 0:
    total_houses = len(st.session_state.houses_data)
    total_units = sum(h["units"] for h in st.session_state.houses_data)
    total_bill = sum(h["bill"] for h in st.session_state.houses_data)
    avg_bill = total_bill / total_houses

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🏠 จำนวนบ้านทั้งหมด", f"{total_houses} หลัง")
    c2.metric("🔌 หน่วยไฟฟ้ารวม", f"{total_units:,.2f} หน่วย")
    c3.metric("💰 ยอดเงินค่าไฟรวม", f"{total_bill:,.2f} บาท")
    c4.metric("📊 ค่าไฟเฉลี่ยต่อหลัง", f"{avg_bill:,.2f} บาท")

    st.write("")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 ตารางสรุปยอดและส่งออกไฟล์",
        "📈 กราฟวิเคราะห์การใช้ไฟ",
        "🛠️ จัดการรายบ้าน (วิธีคำนวณ / แก้ไข / ลบ)",
        "📖 เงื่อนไขและหลักการทำงาน"
    ])

    # --- แท็บที่ 1: ตารางสรุปยอด ---
    with tab1:
        display_table = []
        for idx, h in enumerate(st.session_state.houses_data, start=1):
            display_table.append({
                "ที่": idx,
                "ชื่อเจ้าของบ้าน": h["name"],
                "เดือนก่อน": h["prev_meter"],
                "ปัจจุบัน": h["curr_meter"],
                "หน่วยที่ใช้": h["units"],
                "เกณฑ์การใช้งาน": h["tier"],
                "เรท (บาท)": h["rate"],
                "ยอดชำระ (บาท)": h["bill"]
            })

        max_unit = max(h["units"] for h in st.session_state.houses_data)
        st.dataframe(
            display_table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "หน่วยที่ใช้": st.column_config.ProgressColumn(
                    "หน่วยที่ใช้ (หน่วย)",
                    format="%.2f",
                    min_value=0,
                    max_value=max(max_unit, 200),
                ),
                "ยอดชำระ (บาท)": st.column_config.NumberColumn(
                    "ยอดชำระ (บาท)",
                    format="฿ %.2f"
                )
            }
        )

        col_dl, col_clear = st.columns([3, 1])
        with col_dl:
            csv_bytes = convert_to_csv(st.session_state.houses_data)
            st.download_button(
                label="📥 ดาวน์โหลดรายงานทั้งหมด (Excel / CSV)",
                data=csv_bytes,
                file_name="electric_bill_report.csv",
                mime="text/csv",
                type="primary"
            )
        with col_clear:
            if st.button("🗑️ ล้างข้อมูลทั้งหมด", use_container_width=True):
                st.session_state.houses_data = []
                save_data([])
                st.toast("ล้างข้อมูลทั้งหมดเรียบร้อย", icon="🗑️")
                st.rerun()

    # --- แท็บที่ 2: กราฟวิเคราะห์ ---
    with tab2:
        st.subheader("📊 เปรียบเทียบปริมาณการใช้ไฟฟ้า (หน่วย) รายบ้าน")
        chart_units = {h["name"]: h["units"] for h in st.session_state.houses_data}
        st.bar_chart(chart_units, color="#2563eb")

        st.subheader("💵 เปรียบเทียบยอดชำระค่าไฟฟ้า (บาท) รายบ้าน")
        chart_bills = {h["name"]: h["bill"] for h in st.session_state.houses_data}
        st.bar_chart(chart_bills, color="#f59e0b")

    # --- แท็บที่ 3: ดูวิธีคำนวณ / แก้ไข / ลบ ---
    with tab3:
        house_options = [f"{i+1}. {h['name']} — ยอด {h['bill']:,.2f} บาท" for i, h in enumerate(st.session_state.houses_data)]
        selected_label = st.selectbox("เลือกบ้านที่ต้องการจัดการ:", house_options)
        selected_idx = house_options.index(selected_label)
        selected_house = st.session_state.houses_data[selected_idx]

        col_info, col_edit = st.columns(2)

        with col_info:
            st.markdown("#### 🧾 รายละเอียดวิธีคำนวณ")
            st.info(f"**เจ้าของบ้าน:** {selected_house['name']}\n\n{selected_house['detail']}")
            if st.button(f"🗑️ ลบข้อมูลของ '{selected_house['name']}'", type="secondary", use_container_width=True):
                deleted_name = selected_house['name']
                st.session_state.houses_data.pop(selected_idx)
                save_data(st.session_state.houses_data)
                st.toast(f"ลบข้อมูล {deleted_name} แล้ว", icon="🗑️")
                st.rerun()

        with col_edit:
            st.markdown("#### ✏️ แก้ไขข้อมูลมิเตอร์")
            with st.form("edit_form"):
                edit_name = st.text_input("ชื่อเจ้าของบ้าน", value=selected_house["name"])
                edit_prev = st.number_input("มิเตอร์เดือนก่อน", min_value=0.0, step=1.0, value=float(selected_house["prev_meter"]))
                edit_curr = st.number_input("มิเตอร์ปัจจุบัน", min_value=0.0, step=1.0, value=float(selected_house["curr_meter"]))
                
                if st.form_submit_button("💾 บันทึกการแก้ไข", type="primary", use_container_width=True):
                    if edit_name.strip() == "":
                        st.warning("⚠️ ชื่อเจ้าของบ้านห้ามเว้นว่าง")
                    elif edit_curr < edit_prev:
                        st.error("❌ เลขมิเตอร์ปัจจุบันต้องไม่น้อยกว่าเดือนก่อน")
                    else:
                        u, r, t, b, d = calculate_electric(edit_prev, edit_curr)
                        st.session_state.houses_data[selected_idx] = {
                            "name": edit_name.strip(),
                            "prev_meter": edit_prev,
                            "curr_meter": edit_curr,
                            "units": u,
                            "tier": t,
                            "rate": r,
                            "bill": b,
                            "detail": d
                        }
                        save_data(st.session_state.houses_data)
                        st.toast("อัปเดตข้อมูลเรียบร้อย!", icon="✅")
                        st.rerun()

    # --- แท็บที่ 4: เงื่อนไขและหลักการทำงาน ---
    with tab4:
        render_system_rules()
else:
    st.info("👈 เริ่มต้นใช้งานโดยกรอกข้อมูลมิเตอร์ไฟฟ้าที่ **แถบเมนูด้านซ้ายมือ** ได้เลยครับ")
    st.divider()
    render_system_rules()
