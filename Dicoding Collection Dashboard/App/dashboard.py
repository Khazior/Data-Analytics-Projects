# Dashboard Analisis Data Penjualan - Dicoding Collection
# Jalankan dengan: streamlit run dashboard.py

import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import streamlit as st
from babel.numbers import format_currency
import numpy as np

# ── Konfigurasi halaman ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dicoding Collection Dashboard",
    page_icon="👕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Styling visual (sudut membulat) ──────────────────────────────────────────
st.markdown(
    """
    <style>
        div[data-testid="stPyplot"] img,
        div[data-testid="stMainBlockContainer"] div[data-testid="stImage"] img,
        section.main div[data-testid="stImage"] img {
            border-radius: 14px;
            overflow: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Palet warna konsisten ────────────────────────────────────────────────────
PRIMARY   = "#4F81BD"
SECONDARY = "#C0504D"
ACCENT    = "#9BBB59"
NEUTRAL   = "#D3D3D3"
BG_CARD   = "#F9F9F9"

PALETTE_BAR   = [PRIMARY, NEUTRAL, NEUTRAL, NEUTRAL, NEUTRAL]
PALETTE_MULTI = [PRIMARY, SECONDARY, ACCENT, "#F79646", "#8064A2"]

sns.set_theme(style="whitegrid", rc={"axes.spines.top": False, "axes.spines.right": False})

# ── Helper functions ─────────────────────────────────────────────────────────

def create_daily_orders_df(df: pd.DataFrame) -> pd.DataFrame:
    daily = (
        df.resample(rule="D", on="order_date")
        .agg(order_count=("order_id", "nunique"), revenue=("total_price", "sum"))
        .reset_index()
    )
    return daily


def create_sum_order_items_df(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("product_name")["quantity_x"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"quantity_x": "quantity"})
    )


def create_category_df(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("product_type")["quantity_x"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"quantity_x": "quantity"})
    )


def create_bygender_df(df: pd.DataFrame) -> pd.DataFrame:
    gen = (
        df.groupby("gender")["customer_id"]
        .nunique()
        .reset_index()
        .rename(columns={"customer_id": "customer_count"})
    )
    return gen


def create_byage_df(df: pd.DataFrame) -> pd.DataFrame:
    age = (
        df.groupby("age_group")["customer_id"]
        .nunique()
        .reset_index()
        .rename(columns={"customer_id": "customer_count"})
    )
    age["age_group"] = pd.Categorical(age["age_group"], ["Youth", "Adults", "Seniors"])
    return age.sort_values("age_group")


def create_bystate_df(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("state")["customer_id"]
        .nunique()
        .reset_index()
        .rename(columns={"customer_id": "customer_count"})
        .sort_values("customer_count", ascending=False)
    )


def create_bycolour_df(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("colour")["quantity_x"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
        .rename(columns={"quantity_x": "quantity"})
    )


def create_bysize_df(df: pd.DataFrame) -> pd.DataFrame:
    size_order = ["XS", "S", "M", "L", "XL"]
    temp = df.copy()
    temp["size_clean"] = temp["size"].astype(str).str.strip().str.upper()
    temp = temp[temp["size_clean"].isin(size_order)]
    size_df = (
        temp.groupby("size_clean")["quantity_x"]
        .sum()
        .reset_index()
        .rename(columns={"size_clean": "size", "quantity_x": "quantity"})
    )
    size_df["size"] = pd.Categorical(size_df["size"], size_order)
    return size_df.sort_values("size")


def create_rfm_df(df: pd.DataFrame) -> pd.DataFrame:
    rfm = (
        df.groupby("customer_id", as_index=False)
        .agg(max_order=("order_date", "max"), frequency=("order_id", "nunique"), monetary=("total_price", "sum"))
    )
    rfm["max_order"] = rfm["max_order"].dt.date
    recent_date = df["order_date"].dt.date.max()
    rfm["recency"] = rfm["max_order"].apply(lambda x: (recent_date - x).days)
    rfm.drop("max_order", axis=1, inplace=True)
    return rfm


# ── Load & preprocess data ───────────────────────────────────────────────────

@st.cache_data
def load_data() -> pd.DataFrame:    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "all_data.csv")

    df = pd.read_csv(
        file_path,
        low_memory=False,
    )
    for col in ["order_date", "delivery_date"]:
        df[col] = pd.to_datetime(df[col])
    df.sort_values("order_date", inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df


all_df = load_data()

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://github.com/dicodingacademy/assets/raw/main/logo.png", width=180)
    st.markdown("## 🗓️ Filter Tanggal")

    min_date = all_df["order_date"].min().date()
    max_date = all_df["order_date"].max().date()

    start_date, end_date = st.date_input(
        "Rentang Waktu",
        value=[min_date, max_date],
        min_value=min_date,
        max_value=max_date,
    )

    st.markdown("---")
    st.markdown("## 🏷️ Filter Kategori")
    categories = ["Semua"] + sorted(all_df["product_type"].dropna().unique().tolist())
    selected_category = st.selectbox("Kategori Produk", categories)

    st.markdown("---")
    st.markdown("### 📌 Tentang")
    st.caption("Dashboard Analisis Penjualan\nDicoding Collection © 2024")

# ── Filter dataframe ─────────────────────────────────────────────────────────
main_df = all_df[
    (all_df["order_date"] >= str(start_date)) & (all_df["order_date"] <= str(end_date))
]
if selected_category != "Semua":
    main_df = main_df[main_df["product_type"] == selected_category]

# ── Buat turunan dataframe ───────────────────────────────────────────────────
daily_orders_df  = create_daily_orders_df(main_df)
sum_order_df     = create_sum_order_items_df(main_df)
category_df      = create_category_df(main_df)
bygender_df      = create_bygender_df(main_df)
byage_df         = create_byage_df(main_df)
bystate_df       = create_bystate_df(main_df)
bycolour_df      = create_bycolour_df(main_df)
bysize_df        = create_bysize_df(main_df)
rfm_df           = create_rfm_df(main_df)

# ════════════════════════════════════════════════════════════════════════════
# HEADER
# ════════════════════════════════════════════════════════════════════════════
st.title("👕 Dicoding Collection — Sales Dashboard")
st.markdown(
    f"<p style='color:gray;font-size:14px;'>Periode: <b>{start_date}</b> s/d <b>{end_date}</b></p>",
    unsafe_allow_html=True,
)
st.divider()

# ════════════════════════════════════════════════════════════════════════════
# KPI METRICS
# ════════════════════════════════════════════════════════════════════════════
k1, k2, k3, k4 = st.columns(4)

total_orders  = int(daily_orders_df["order_count"].sum())
total_revenue = daily_orders_df["revenue"].sum()
total_items   = int(main_df["quantity_x"].sum())
total_customers = int(main_df["customer_id"].nunique())

k1.metric("🛒 Total Order",    f"{total_orders:,}")
k2.metric("💰 Total Revenue",  format_currency(total_revenue, "AUD", locale="en_AU"))
k3.metric("📦 Total Item Terjual", f"{total_items:,}")
k4.metric("👤 Pelanggan Unik", f"{total_customers:,}")

st.divider()

# ════════════════════════════════════════════════════════════════════════════
# SECTION 1 — TREN HARIAN
# ════════════════════════════════════════════════════════════════════════════
st.subheader("📈 Tren Order & Pendapatan Harian")

col_chart, col_stat = st.columns([3, 1])

with col_chart:
    fig, ax1 = plt.subplots(figsize=(14, 5.4))
    ax2 = ax1.twinx()

    ax1.fill_between(
        daily_orders_df["order_date"], daily_orders_df["order_count"],
        alpha=0.25, color=PRIMARY,
    )
    ax1.plot(
        daily_orders_df["order_date"], daily_orders_df["order_count"],
        color=PRIMARY, linewidth=2, label="Jumlah Order",
    )
    ax2.plot(
        daily_orders_df["order_date"], daily_orders_df["revenue"],
        color=SECONDARY, linewidth=1.5, linestyle="--", label="Revenue (AUD)",
    )

    ax1.set_ylabel("Jumlah Order", color=PRIMARY, fontsize=10)
    ax2.set_ylabel("Revenue (AUD)", color=SECONDARY, fontsize=10)
    ax1.tick_params(axis="y", labelcolor=PRIMARY)
    ax2.tick_params(axis="y", labelcolor=SECONDARY)
    ax1.tick_params(axis="x", labelsize=8)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=9)

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)

with col_stat:
    st.metric("Rata-rata Order/Hari", f"{daily_orders_df['order_count'].mean():.1f}")
    st.metric("Hari Paling Ramai", str(daily_orders_df.loc[daily_orders_df['order_count'].idxmax(), 'order_date'].date()))
    st.metric("Peak Revenue", format_currency(daily_orders_df['revenue'].max(), "AUD", locale="en_AU"))

st.divider()

# ════════════════════════════════════════════════════════════════════════════
# SECTION 2 — PRODUK TERLARIS & TERBURUK
# ════════════════════════════════════════════════════════════════════════════
st.subheader("🏆 Produk Terlaris & Terendah")

colors_best  = [PRIMARY] + [NEUTRAL] * 4
colors_worst = [SECONDARY] + [NEUTRAL] * 4

fig, (ax_best, ax_worst) = plt.subplots(1, 2, figsize=(16, 5))

top5    = sum_order_df.head(5)
bottom5 = sum_order_df.tail(5).sort_values("quantity")

ax_best.barh(top5["product_name"], top5["quantity"], color=colors_best)
ax_best.set_title("5 Produk Terlaris", fontsize=13, fontweight="bold")
ax_best.set_xlabel("Total Terjual (unit)")
ax_best.invert_yaxis()
if not top5.empty:
    ax_best.set_xlim(0, top5["quantity"].max() * 1.15)
    for i, v in enumerate(top5["quantity"]):
        ax_best.text(v + top5["quantity"].max() * 0.015, i, f"{v:,}", va="center", fontsize=9)

ax_worst.barh(bottom5["product_name"], bottom5["quantity"], color=colors_worst)
ax_worst.set_title("5 Produk Terendah", fontsize=13, fontweight="bold")
ax_worst.set_xlabel("Total Terjual (unit)")
if not bottom5.empty:
    ax_worst.set_xlim(0, bottom5["quantity"].max() * 1.15)
    for i, v in enumerate(bottom5["quantity"]):
        ax_worst.text(v + bottom5["quantity"].max() * 0.015, i, f"{v:,}", va="center", fontsize=9)

fig.tight_layout()
st.pyplot(fig)

st.divider()

# ════════════════════════════════════════════════════════════════════════════
# SECTION 3 — KATEGORI & UKURAN
# ════════════════════════════════════════════════════════════════════════════
st.subheader("📊 Distribusi Kategori & Ukuran Produk")

col_cat, col_size = st.columns(2)

with col_cat:
    fig, ax = plt.subplots(figsize=(6, 5.2))
    colors_cat = PALETTE_MULTI[: len(category_df)]
    wedges, texts, autotexts = ax.pie(
        category_df["quantity"],
        labels=category_df["product_type"],
        autopct="%1.1f%%",
        colors=colors_cat,
        startangle=140,
        pctdistance=0.82,
    )
    for t in autotexts:
        t.set_fontsize(9)
    ax.set_title("Distribusi Penjualan per Kategori", fontweight="bold")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)

with col_size:
    fig, ax = plt.subplots(figsize=(6, 5.2))
    if not bysize_df.empty:
        total_size = bysize_df["quantity"].sum()
        bars = ax.bar(bysize_df["size"].astype(str), bysize_df["quantity"],
                      color=PALETTE_MULTI[: len(bysize_df)], edgecolor="white", linewidth=0.8)
        size_labels = [
            f"{v:,}\n({v / total_size * 100:.1f}%)" if total_size else f"{v:,}"
            for v in bysize_df["quantity"]
        ]
        ax.bar_label(bars, labels=size_labels, padding=3, fontsize=8.5)
    ax.set_title("Penjualan per Ukuran (Size)", fontweight="bold")
    ax.set_xlabel("Ukuran")
    ax.set_ylabel("Total Unit")
    ax.set_ylim(0, bysize_df["quantity"].max() * 1.22 if not bysize_df.empty else 1)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)

st.divider()

# ════════════════════════════════════════════════════════════════════════════
# SECTION 4 — DEMOGRAFI PELANGGAN
# ════════════════════════════════════════════════════════════════════════════
st.subheader("👥 Demografi Pelanggan")

col_gen, col_age = st.columns(2)

with col_gen:
    fig, ax = plt.subplots(figsize=(6, 4))
    gen_sorted = bygender_df.sort_values("customer_count", ascending=False)
    colors_gen = [PRIMARY if i == 0 else NEUTRAL for i in range(len(gen_sorted))]
    bars = ax.bar(gen_sorted["gender"], gen_sorted["customer_count"],
                  color=colors_gen, edgecolor="white")
    total_gen = gen_sorted["customer_count"].sum()
    gen_labels = [
        f"{v:,}\n({v / total_gen * 100:.1f}%)" if total_gen else f"{v:,}"
        for v in gen_sorted["customer_count"]
    ]
    ax.bar_label(bars, labels=gen_labels, padding=3, fontsize=8.5)
    ax.set_title("Pelanggan per Gender", fontweight="bold")
    ax.set_ylabel("Jumlah Pelanggan")
    if not gen_sorted.empty:
        ax.set_ylim(0, gen_sorted["customer_count"].max() * 1.22)
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)

with col_age:
    fig, ax = plt.subplots(figsize=(6, 4))
    colors_age = [ACCENT if ag == "Adults" else (PRIMARY if ag == "Seniors" else SECONDARY)
                  for ag in byage_df["age_group"].astype(str)]
    bars = ax.bar(byage_df["age_group"].astype(str), byage_df["customer_count"],
                  color=colors_age, edgecolor="white")
    total_age = byage_df["customer_count"].sum()
    age_labels = [
        f"{v:,}\n({v / total_age * 100:.1f}%)" if total_age else f"{v:,}"
        for v in byage_df["customer_count"]
    ]
    ax.bar_label(bars, labels=age_labels, padding=3, fontsize=8.5)
    ax.set_title("Pelanggan per Kelompok Usia", fontweight="bold")
    ax.set_ylabel("Jumlah Pelanggan")
    if not byage_df.empty:
        ax.set_ylim(0, byage_df["customer_count"].max() * 1.22)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)

fig, ax = plt.subplots(figsize=(12, 4.5))
top_states = bystate_df.head(8)
total_state = bystate_df["customer_count"].sum()
colors_state = [PRIMARY] + [NEUTRAL] * (len(top_states) - 1)
bars = ax.barh(top_states["state"][::-1], top_states["customer_count"][::-1],
               color=colors_state[::-1])
if not top_states.empty:
    ax.set_xlim(0, top_states["customer_count"].max() * 1.15)
    for bar, val in zip(bars, top_states["customer_count"][::-1]):
        pct = f" ({val / total_state * 100:.1f}%)" if total_state else ""
        ax.text(val + top_states["customer_count"].max() * 0.012, bar.get_y() + bar.get_height() / 2,
                f"{val:,}{pct}", va="center", fontsize=9)
ax.set_title("Top 8 State berdasarkan Pelanggan", fontweight="bold")
ax.set_xlabel("Jumlah Pelanggan")
fig.tight_layout()
st.pyplot(fig, use_container_width=True)

st.divider()

# ════════════════════════════════════════════════════════════════════════════
# SECTION 5 — WARNA FAVORIT
# ════════════════════════════════════════════════════════════════════════════
st.subheader("🎨 Warna Produk Terfavorit")

fig, ax = plt.subplots(figsize=(12, 4))
color_map = {
    "red": "#E74C3C", "blue": "#3498DB", "green": "#27AE60",
    "yellow": "#F1C40F", "orange": "#E67E22", "violet": "#9B59B6",
    "indigo": "#2C3E8C", "pink": "#FF69B4", "black": "#2C3E50",
    "white": "#BDC3C7", "grey": "#95A5A6", "gray": "#95A5A6",
}
bar_colors = [color_map.get(c.lower(), PRIMARY) for c in bycolour_df["colour"]]
bars = ax.bar(bycolour_df["colour"], bycolour_df["quantity"], color=bar_colors, edgecolor="white", linewidth=0.8)
if not bycolour_df.empty:
    total_colour = bycolour_df["quantity"].sum()
    colour_labels = [
        f"{v:,}\n({v / total_colour * 100:.1f}%)" if total_colour else f"{v:,}"
        for v in bycolour_df["quantity"]
    ]
    ax.bar_label(bars, labels=colour_labels, padding=3, fontsize=8.5)
    ax.set_ylim(0, bycolour_df["quantity"].max() * 1.22)
ax.set_title("Top 10 Warna Produk (berdasarkan unit terjual)", fontweight="bold")
ax.set_ylabel("Total Unit Terjual")
ax.tick_params(axis="x", rotation=20)
fig.tight_layout()
st.pyplot(fig)

st.divider()

# ════════════════════════════════════════════════════════════════════════════
# SECTION 6 — RFM ANALYSIS
# ════════════════════════════════════════════════════════════════════════════
st.subheader("⭐ Analisis RFM — Pelanggan Terbaik")

col_rm1, col_rm2, col_rm3 = st.columns(3)
col_rm1.metric("Avg Recency (hari)", f"{rfm_df['recency'].mean():.1f}")
col_rm2.metric("Avg Frequency (order)", f"{rfm_df['frequency'].mean():.2f}")
col_rm3.metric("Avg Monetary", format_currency(rfm_df["monetary"].mean(), "AUD", locale="en_AU"))

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Recency — lower is better
top_recency = rfm_df.nsmallest(10, "recency")
bars_r = axes[0].barh(top_recency["customer_id"].astype(str), top_recency["recency"],
                      color=PRIMARY, edgecolor="white")
axes[0].set_title("Top 10 Pelanggan — Recency\n(hari sejak order terakhir)", fontweight="bold", fontsize=10)
axes[0].set_xlabel("Recency (hari)")
axes[0].invert_yaxis()
if not top_recency.empty:
    max_r = max(top_recency["recency"].max(), 1)
    axes[0].set_xlim(0, max_r * 1.25)
    for bar, v in zip(bars_r, top_recency["recency"]):
        axes[0].text(v + max_r * 0.02, bar.get_y() + bar.get_height() / 2,
                     f"{int(v)} hari", va="center", fontsize=8)

# Frequency
top_freq = rfm_df.nlargest(10, "frequency")
bars_f = axes[1].barh(top_freq["customer_id"].astype(str), top_freq["frequency"],
                      color=ACCENT, edgecolor="white")
axes[1].set_title("Top 10 Pelanggan — Frequency\n(jumlah order)", fontweight="bold", fontsize=10)
axes[1].set_xlabel("Frekuensi Order")
axes[1].invert_yaxis()
if not top_freq.empty:
    max_f = top_freq["frequency"].max()
    axes[1].set_xlim(0, max_f * 1.18)
    for bar, v in zip(bars_f, top_freq["frequency"]):
        axes[1].text(v + max_f * 0.02, bar.get_y() + bar.get_height() / 2,
                     f"{int(v):,}", va="center", fontsize=8)

# Monetary
top_monetary = rfm_df.nlargest(10, "monetary")
bars_m = axes[2].barh(top_monetary["customer_id"].astype(str), top_monetary["monetary"],
                      color=SECONDARY, edgecolor="white")
axes[2].set_title("Top 10 Pelanggan — Monetary\n(total pembelian AUD)", fontweight="bold", fontsize=10)
axes[2].set_xlabel("Total Pembelian (AUD)")
axes[2].invert_yaxis()
if not top_monetary.empty:
    max_m = top_monetary["monetary"].max()
    axes[2].set_xlim(0, max_m * 1.22)
    for bar, v in zip(bars_m, top_monetary["monetary"]):
        axes[2].text(v + max_m * 0.02, bar.get_y() + bar.get_height() / 2,
                     f"${v:,.0f}", va="center", fontsize=8)

for ax in axes:
    ax.yaxis.set_tick_params(labelsize=8)
    ax.xaxis.set_tick_params(labelsize=8)

fig.tight_layout()
st.pyplot(fig)

st.divider()

# ════════════════════════════════════════════════════════════════════════════
# SECTION 7 — TABEL DATA
# ════════════════════════════════════════════════════════════════════════════
with st.expander("📋 Lihat Data Mentah (10 baris pertama)"):
    st.dataframe(
        main_df.head(10).reset_index(drop=True),
        use_container_width=True,
    )

# ── Footer ───────────────────────────────────────────────────────────────────
st.markdown(
    "<hr><p style='text-align:center;color:gray;font-size:12px;'>"
    "Copyright © Dicoding 2024 | Dashboard by Gibran</p>",
    unsafe_allow_html=True,
)
