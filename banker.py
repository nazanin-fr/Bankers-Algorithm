
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Banker's Algorithm",
    page_icon="🏦",
    layout="wide"
)

# داده‌های اولیه
max_matrix = [
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3]
]

# ذخیره وضعیت سیستم
if "available" not in st.session_state:
    st.session_state.available = [3, 3, 2]

if "allocation" not in st.session_state:
    st.session_state.allocation = [
        [0, 1, 0],
        [2, 0, 0],
        [3, 0, 2],
        [2, 1, 1],
        [0, 0, 2]
    ]

available = st.session_state.available
allocation = st.session_state.allocation


# محاسبه ماتریس نیاز
def calculate_need():
    return [
        [maximum - allocated
         for maximum, allocated in zip(max_row, alloc_row)]
        for max_row, alloc_row in zip(max_matrix, allocation)
    ]


need = calculate_need()


# الگوریتم بررسی وضعیت امن
def safety_check():
    work = available.copy()
    finish = [False] * len(allocation)
    safe_sequence = []

    while len(safe_sequence) < len(allocation):
        found = False

        for process_id in range(len(allocation)):
            if not finish[process_id] and all(
                required <= free
                for required, free in zip(
                    need[process_id], work
                )
            ):
                for resource_id in range(len(work)):
                    work[resource_id] += allocation[
                        process_id
                    ][resource_id]

                finish[process_id] = True
                safe_sequence.append(process_id)
                found = True

        if not found:
            return False, safe_sequence

    return True, safe_sequence


# الگوریتم درخواست منابع
def request_resources(process_id, request_vector):

    if any(
        amount > remaining
        for amount, remaining in zip(
            request_vector, need[process_id]
        )
    ):
        return False, "درخواست بیشتر از نیاز پردازه است."

    if any(
        amount > free
        for amount, free in zip(
            request_vector, available
        )
    ):
        return False, "منابع کافی موجود نیست."

    # تخصیص موقت منابع
    for resource_id, amount in enumerate(request_vector):
        available[resource_id] -= amount
        allocation[process_id][resource_id] += amount
        need[process_id][resource_id] -= amount

    is_safe, sequence = safety_check()

    if is_safe:
        return True, "درخواست پذیرفته شد."

    # بازگرداندن منابع در وضعیت ناامن
    for resource_id, amount in enumerate(request_vector):
        available[resource_id] += amount
        allocation[process_id][resource_id] -= amount
        need[process_id][resource_id] += amount

    return False, "درخواست رد شد؛ سیستم ناامن می‌شود."


# ---------------- رابط گرافیکی ----------------

st.title("🏦 Banker's Algorithm")
st.caption("Operating Systems - Deadlock Avoidance")
st.write("شبیه‌ساز آموزشی الگوریتم بانکدار برای اجتناب از بن‌بست")

st.divider()

# نمایش منابع موجود
st.subheader("Available Resources")

col1, col2, col3 = st.columns(3)

resource_a = col1.empty()
resource_b = col2.empty()
resource_c = col3.empty()

st.divider()

# نمایش ماتریس‌ها
processes = ["P0", "P1", "P2", "P3", "P4"]
resources = ["A", "B", "C"]

left, middle, right = st.columns(3)

with left:
    st.subheader("Allocation")
    allocation_table = st.empty()

with middle:
    st.subheader("Max")
    st.dataframe(
        pd.DataFrame(
            max_matrix,
            index=processes,
            columns=resources
        )
    )

with right:
    st.subheader("Need")
    need_table = st.empty()

st.divider()

# دکمه بررسی امنیت
st.subheader("Safety Check")

check_button = st.button("بررسی وضعیت امن سیستم")
safety_result = st.empty()

st.divider()

# بخش درخواست منابع
st.subheader("Resource Request")

process_id = st.selectbox(
    "پردازه موردنظر را انتخاب کنید",
    options=range(5),
    format_func=lambda p: f"P{p}"
)

c1, c2, c3 = st.columns(3)

request_a = c1.number_input(
    "Resource A", min_value=0, step=1
)

request_b = c2.number_input(
    "Resource B", min_value=0, step=1
)

request_c = c3.number_input(
    "Resource C", min_value=0, step=1
)

if st.button("ارسال درخواست منابع"):

    request_vector = [
        request_a,
        request_b,
        request_c
    ]

    accepted, message = request_resources(
        process_id, request_vector
    )

    if accepted:
        st.success(message)
    else:
        st.error(message)


# نمایش مقادیر به‌روز سیستم
resource_a.metric("Resource A", available[0])
resource_b.metric("Resource B", available[1])
resource_c.metric("Resource C", available[2])

allocation_table.dataframe(
    pd.DataFrame(
        allocation,
        index=processes,
        columns=resources
    )
)

need_table.dataframe(
    pd.DataFrame(
        need,
        index=processes,
        columns=resources
    )
)

# نمایش وضعیت و توالی امن
if check_button:
    is_safe, sequence = safety_check()

    if is_safe:
        safety_result.success(
            "Safe State | توالی امن: " +
            " → ".join(f"P{p}" for p in sequence)
        )
    else:
        safety_result.error("Unsafe State | وضعیت ناامن")


# بازگشت به وضعیت اولیه
st.divider()

if st.button("🔄 بازنشانی سیستم"):
    st.session_state.pop("available", None)
    st.session_state.pop("allocation", None)
    st.rerun()
st.markdown("""
<style>

/* پس‌زمینه اصلی سایت */
.stApp {
    background: radial-gradient(
        ellipse at top right,
        #4C1D95 0%,
        #281B3C 40%,
        #10091C 100%
    );
}

/* عنوان اصلی */
h1 {
    color: #C4B5FD !important;
}

/* عنوان بخش‌ها */
h2, h3 {
    color: #93c5fd !important;
}

/* کارت منابع */
[data-testid="stMetric"] {
    background: linear-gradient(
        145deg, #1e293b, #0f172a
    );
    border: 1px solid #334155;
    padding: 22px;
    border-radius: 18px;
    box-shadow: 0 8px 25px #00000040;
}

/* اعداد منابع */
[data-testid="stMetricValue"] {
    color: #38bdf8 !important;
    font-weight: bold;
}

/* عنوان منابع */
[data-testid="stMetricLabel"] {
    color: #cbd5e1 !important;
}

/* طراحی دکمه‌ها */
.stButton > button {
    background: linear-gradient(
        135deg, #7C3AED, #C026D3
    );
}

/* افکت حرکت موس روی دکمه */
.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 0 25px #3b82f680;
}

/* طراحی جدول‌ها */
[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 12px;
    overflow: hidden;
}

/* نوار بالای سایت */
[data-testid="stHeader"] {
    background: transparent;
}

/* خطوط جداکننده */
hr {
    border-color: #334155 !important;
}

/* مخفی کردن فوتر */
footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)