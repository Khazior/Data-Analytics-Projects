import os
import gdown
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="E-Commerce Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# CUSTOM CSS UNTUK TAMPILAN MODERN & BERSIH
# ==============================================================================
st.markdown(
    """
    <style>
        /* Font & background umum */
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            padding-left: 2.2rem;
            padding-right: 2.2rem;
            max-width: 1400px;
        }

        /* Hero Banner */
        .hero-banner {
            background: linear-gradient(135deg, #1E1B4B 0%, #3730A3 55%, #4F46E5 100%);
            border-radius: 18px;
            padding: 1.8rem 2.2rem;
            color: #FFFFFF;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 25px -5px rgba(79, 70, 229, 0.25);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.25);
            border-radius: 999px;
            padding: 0.25rem 0.85rem;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 0.65rem;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            margin: 0;
            line-height: 1.2;
            letter-spacing: -0.02em;
        }
        .hero-subtitle {
            font-size: 0.96rem;
            color: #E0E7FF;
            margin-top: 0.45rem;
            margin-bottom: 0;
        }

        /* KPI Cards */
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1.2rem 1.35rem;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
            height: 100%;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
        }
        .kpi-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.6rem;
        }
        .kpi-label {
            font-size: 0.84rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .kpi-icon {
            width: 36px;
            height: 36px;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.15rem;
        }
        .kpi-value {
            font-size: 1.75rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.15;
            letter-spacing: -0.02em;
        }
        .kpi-sub {
            font-size: 0.8rem;
            color: #64748B;
            margin-top: 0.35rem;
        }

        /* Chart Section Cards */
        .chart-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1.25rem 1.35rem 0.6rem 1.35rem;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
            margin-bottom: 1.1rem;
        }
        .chart-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0;
        }
        .chart-desc {
            font-size: 0.82rem;
            color: #64748B;
            margin-top: 0.15rem;
            margin-bottom: 0.5rem;
        }

        /* Sidebar polish (Dark/Black theme agar semua filter jelas terbaca) */
        [data-testid="stSidebar"] {
            background-color: #0B0F19;
            border-right: 1px solid #1E293B;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span {
            color: #F8FAFC;
        }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
            color: #94A3B8;
        }
        .sidebar-box {
            background: #111827;
            border: 1px solid #1F2937;
            border-radius: 12px;
            padding: 0.9rem 1rem;
            margin-bottom: 1rem;
            font-size: 0.84rem;
            color: #CBD5E1;
        }
        .sidebar-box strong {
            color: #F8FAFC;
        }

        /* Sembunyikan menu/footer bawaan agar lebih rapi */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        /* Samakan tinggi border card antar kolom yang sejajar */
        [data-testid="column"] > div > div > [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stHorizontalBlock"] [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] {
            height: 100%;
        }

        /* Tab styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            margin-bottom: 0.8rem;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 10px;
            padding: 0.45rem 1rem;
            font-weight: 600;
            font-size: 0.88rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# PALET WARNA & KONSTANTA
# ==============================================================================
PRIMARY = "#4F46E5"      # Indigo
PRIMARY_LIGHT = "#A5B4FC"
ACCENT = "#F97316"       # Coral / Orange untuk highlight #1
SECONDARY = "#0D9488"    # Teal
NEUTRAL_BAR = "#CBD5E1"
GRID_COLOR = "rgba(148, 163, 184, 0.16)"
TEXT_COLOR = "#F8FAFC"
MUTED_COLOR = "#94A3B8"

MONTH_LABELS = [
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
]

PAYMENT_LABELS = {
    "credit_card": "Kartu Kredit",
    "boleto": "Boleto",
    "voucher": "Voucher",
    "debit_card": "Kartu Debit",
    "not_defined": "Tidak Diketahui",
}

# ==============================================================================
# PEMUATAN DATA (LOKAL DULU, FALLBACK GOOGLE DRIVE)
# ==============================================================================
DATA_URL = "https://drive.google.com/uc?id=11HoUhA6iMfAAHvChYg2tEf9DeWlgn-6V"
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main_data.csv")


@st.cache_data(show_spinner="Memuat dataset e-commerce...")
def load_data(url: str, output_path: str) -> pd.DataFrame:
    if not os.path.exists(output_path):
        gdown.download(url, output_path, quiet=True)
    df = pd.read_csv(output_path)
    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"], errors="coerce"
    )
    df["order_date"] = df["order_purchase_timestamp"].dt.date
    df["month"] = df["order_purchase_timestamp"].dt.month
    df["year"] = df["order_purchase_timestamp"].dt.year
    return df


def format_compact(num: float, prefix: str = "") -> str:
    if num >= 1_000_000:
        return f"{prefix}{num / 1_000_000:.2f}M"
    if num >= 1_000:
        return f"{prefix}{num / 1_000:.1f}K"
    return f"{prefix}{num:,.0f}"


def shorten_id(raw_id: str) -> str:
    s = str(raw_id)
    if len(s) > 12:
        return f"{s[:6]}…{s[-4:]}"
    return s


def apply_clean_layout(fig: go.Figure, height: int = 360) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=20, t=12, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=TEXT_COLOR, size=12),
        hoverlabel=dict(
            bgcolor="#1E293B",
            font_color="#FFFFFF",
            font_size=12,
            bordercolor="#1E293B",
        ),
        xaxis=dict(gridcolor=GRID_COLOR, zeroline=False),
        yaxis=dict(gridcolor=GRID_COLOR, zeroline=False),
    )
    return fig


# ==============================================================================
# LOAD DATASET
# ==============================================================================
df = load_data(DATA_URL, DATA_PATH)

valid_dates = df["order_purchase_timestamp"].dropna()
min_date = valid_dates.min().date()
max_date = valid_dates.max().date()

# ==============================================================================
# SIDEBAR FILTER INTERAKTIF
# ==============================================================================
with st.sidebar:
    st.markdown("## 🛍️ E-Commerce Analytics")
    st.caption("Panel filter interaktif untuk mengeksplorasi performa penjualan, pembayaran, ulasan, dan penjual.")

    st.divider()
    st.markdown("### Filter Data")

    date_range = st.date_input(
        "Rentang Tanggal Pembelian",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date

    all_statuses = sorted(df["order_status"].dropna().unique().tolist())
    selected_statuses = st.multiselect(
        "Status Pesanan",
        options=all_statuses,
        default=all_statuses,
    )

    all_states = sorted(df["customer_state"].dropna().unique().tolist())
    selected_states = st.multiselect(
        "Negara Bagian (State)",
        options=all_states,
        default=[],
        placeholder="Semua negara bagian",
    )

    st.divider()
    st.markdown(
        f"""
        <div class="sidebar-box">
            <strong>Ringkasan Dataset</strong><br>
            Periode: {min_date.strftime('%d %b %Y')} – {max_date.strftime('%d %b %Y')}<br>
            Total baris: {len(df):,}<br>
            Total kolom: {df.shape[1]}
        </div>
        """,
        unsafe_allow_html=True,
    )

# Terapkan filter
filtered_df = df[
    (df["order_date"] >= start_date)
    & (df["order_date"] <= end_date)
    & (df["order_status"].isin(selected_statuses if selected_statuses else all_statuses))
].copy()

if selected_states:
    filtered_df = filtered_df[filtered_df["customer_state"].isin(selected_states)]

# ==============================================================================
# HERO BANNER
# ==============================================================================
st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-badge">📊 Business Intelligence Dashboard</div>
        <h1 class="hero-title">Analisis Performa E-Commerce</h1>
        <p class="hero-subtitle">
            Ringkasan interaktif penjualan kota, metode pembayaran, kepuasan ulasan pelanggan,
            penjual terbaik, serta tren musiman periode <strong>{start_date.strftime('%d %b %Y')}</strong>
            hingga <strong>{end_date.strftime('%d %b %Y')}</strong>.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered_df.empty:
    st.warning("Tidak ada data yang cocok dengan filter yang dipilih. Silakan ubah rentang tanggal atau filter di sidebar.")
    st.stop()

# ==============================================================================
# KPI CARDS
# ==============================================================================
total_orders = filtered_df["order_id"].nunique()
total_revenue = filtered_df["payment_value"].sum()
avg_review = filtered_df["review_score"].mean()
unique_customers = filtered_df["customer_unique_id"].nunique()

k1, k2, k3, k4 = st.columns(4)
kpi_items = [
    (
        k1,
        "Total Pesanan",
        f"{total_orders:,}",
        f"{len(filtered_df):,} baris transaksi tercatat",
        "📦",
        "#EEF2FF",
    ),
    (
        k2,
        "Total Pendapatan",
        format_compact(total_revenue, prefix="$ "),
        f"Rata-rata $ {(total_revenue / total_orders):,.2f} / pesanan",
        "💰",
        "#ECFDF5",
    ),
    (
        k3,
        "Rata-rata Ulasan",
        f"{avg_review:.2f} / 5.0",
        "Berdasarkan skor ulasan pelanggan",
        "⭐",
        "#FFF7ED",
    ),
    (
        k4,
        "Pelanggan Unik",
        f"{unique_customers:,}",
        f"Dari {filtered_df['customer_city'].nunique():,} kota berbeda",
        "👥",
        "#F0FDFA",
    ),
]

for col, label, value, sub, icon, bg in kpi_items:
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">{label}</span>
                    <div class="kpi-icon" style="background:{bg};">{icon}</div>
                </div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)

# ==============================================================================
# TABS: VISUALISASI & DATA
# ==============================================================================
tab_viz, tab_data = st.tabs(["📈 Ringkasan Visual", "🗂️ Data & Ekspor"])

with tab_viz:
    # --------------------------------------------------------------------------
    # BARIS 1: KOTA TERATAS & METODE PEMBAYARAN
    # --------------------------------------------------------------------------
    col_left, col_right = st.columns([1.35, 1])

    with col_left:
        with st.container(border=True):
            st.markdown("#### 1. Kota dengan Penjualan Tertinggi")
            st.caption("10 kota teratas berdasarkan jumlah transaksi. Kota peringkat #1 ditandai warna aksen.")

            city_sales = (
                filtered_df["customer_city"]
                .value_counts()
                .head(10)
                .reset_index()
            )
            city_sales.columns = ["city", "count"]
            city_sales["city_label"] = city_sales["city"].str.title()
            city_sales = city_sales.sort_values("count", ascending=True)
            top_city_name = city_sales.iloc[-1]["city_label"]
            city_sales["color"] = [
                ACCENT if c == top_city_name else PRIMARY for c in city_sales["city_label"]
            ]

            fig_city = go.Figure(
                go.Bar(
                    x=city_sales["count"],
                    y=city_sales["city_label"],
                    orientation="h",
                    marker=dict(color=city_sales["color"], line=dict(width=0)),
                    text=city_sales["count"].map(lambda x: f"{x:,}"),
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>Jumlah: %{x:,}<extra></extra>",
                )
            )
            max_city = city_sales["count"].max()
            apply_clean_layout(fig_city, height=370)
            fig_city.update_layout(margin=dict(l=0, r=36, t=12, b=10))
            fig_city.update_xaxes(
                title_text="Jumlah Transaksi",
                showgrid=True,
                range=[0, max_city * 1.18],
            )
            fig_city.update_yaxes(
                title_text="",
                showgrid=False,
                automargin=True,
                tickfont=dict(size=11),
            )
            st.plotly_chart(fig_city, use_container_width=True)

    with col_right:
        with st.container(border=True):
            st.markdown("#### 2. Metode Pembayaran Terpopuler")
            st.caption("Proporsi 5 metode pembayaran terbanyak.")

            payment_method = (
                filtered_df["payment_type"]
                .value_counts()
                .head(5)
                .reset_index()
            )
            payment_method.columns = ["payment_type", "count"]
            payment_method["label"] = payment_method["payment_type"].map(
                lambda x: PAYMENT_LABELS.get(x, str(x).replace("_", " ").title())
            )
            total_pay = payment_method["count"].sum()
            payment_method["legend_label"] = payment_method.apply(
                lambda r: f"{r['label']} ({(r['count'] / total_pay * 100):.1f}%)",
                axis=1,
            )

            fig_pay = go.Figure(
                go.Pie(
                    labels=payment_method["legend_label"],
                    values=payment_method["count"],
                    customdata=payment_method["label"],
                    hole=0.52,
                    domain=dict(x=[0, 1], y=[0.16, 1.0]),
                    marker=dict(
                        colors=[PRIMARY, SECONDARY, ACCENT, "#6366F1", "#94A3B8"],
                        line=dict(color="#0E1117", width=2),
                    ),
                    textinfo="percent",
                    textposition="inside",
                    insidetextorientation="horizontal",
                    textfont=dict(size=12, color="#FFFFFF"),
                    hovertemplate="<b>%{customdata}</b><br>Jumlah: %{value:,}<br>Porsi: %{percent}<extra></extra>",
                )
            )
            fig_pay.add_annotation(
                text=f"<b>{format_compact(payment_method['count'].sum())}</b><br><span style='font-size:11px;color:#94A3B8;'>Transaksi</span>",
                x=0.5,
                y=0.58,
                font=dict(size=16, color="#F8FAFC"),
                showarrow=False,
            )
            apply_clean_layout(fig_pay, height=370)
            fig_pay.update_layout(
                margin=dict(l=10, r=10, t=4, b=16),
                uniformtext_minsize=9,
                uniformtext_mode="hide",
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.02,
                    xanchor="center",
                    x=0.5,
                    font=dict(color="#E2E8F0"),
                ),
            )
            st.plotly_chart(fig_pay, use_container_width=True)

    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # BARIS 2: SKOR ULASAN & PENJUAL TERATAS
    # --------------------------------------------------------------------------
    col_l2, col_r2 = st.columns([1, 1.35])

    with col_l2:
        with st.container(border=True):
            st.markdown("#### 3. Distribusi Skor Ulasan")
            st.caption("Sebaran penilaian pelanggan dari 1 hingga 5 bintang.")

            review_counts = (
                filtered_df["review_score"]
                .dropna()
                .astype(int)
                .value_counts()
                .sort_index()
                .reset_index()
            )
            review_counts.columns = ["score", "count"]
            score_colors = {
                1: "#EF4444",
                2: "#F97316",
                3: "#F59E0B",
                4: "#10B981",
                5: "#059669",
            }
            review_counts["label"] = review_counts["score"].map(lambda s: f"{s} ★")
            review_counts["color"] = review_counts["score"].map(
                lambda s: score_colors.get(s, PRIMARY)
            )

            fig_review = go.Figure(
                go.Bar(
                    x=review_counts["label"],
                    y=review_counts["count"],
                    marker=dict(color=review_counts["color"], line=dict(width=0)),
                    text=review_counts["count"].map(lambda x: f"{x:,}"),
                    textposition="outside",
                    hovertemplate="<b>Skor %{x}</b><br>Jumlah: %{y:,}<extra></extra>",
                )
            )
            apply_clean_layout(fig_review, height=370)
            fig_review.update_xaxes(title_text="Skor Ulasan", showgrid=False)
            fig_review.update_yaxes(title_text="Jumlah Ulasan", showgrid=True)
            st.plotly_chart(fig_review, use_container_width=True)

    with col_r2:
        with st.container(border=True):
            st.markdown("#### 4. Penjual Teratas (Top 10 Sellers)")
            st.caption("10 penjual dengan jumlah pesanan terbanyak. Arahkan kursor untuk melihat ID lengkap.")

            top_seller = (
                filtered_df["seller_id"]
                .value_counts()
                .head(10)
                .reset_index()
            )
            top_seller.columns = ["seller_id", "count"]
            top_seller["short_id"] = top_seller["seller_id"].map(shorten_id)
            top_seller = top_seller.sort_values("count", ascending=True)
            top_seller_id = top_seller.iloc[-1]["seller_id"]
            top_seller["color"] = [
                ACCENT if s == top_seller_id else SECONDARY for s in top_seller["seller_id"]
            ]

            fig_seller = go.Figure(
                go.Bar(
                    x=top_seller["count"],
                    y=top_seller["short_id"],
                    orientation="h",
                    customdata=top_seller["seller_id"],
                    marker=dict(color=top_seller["color"], line=dict(width=0)),
                    text=top_seller["count"].map(lambda x: f"{x:,}"),
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="<b>Seller ID:</b> %{customdata}<br>Jumlah: %{x:,}<extra></extra>",
                )
            )
            max_seller = top_seller["count"].max()
            apply_clean_layout(fig_seller, height=370)
            fig_seller.update_layout(margin=dict(l=0, r=36, t=12, b=10))
            fig_seller.update_xaxes(
                title_text="Jumlah Pesanan",
                showgrid=True,
                range=[0, max_seller * 1.18],
            )
            fig_seller.update_yaxes(
                title_text="",
                showgrid=False,
                automargin=True,
                tickfont=dict(size=11),
            )
            st.plotly_chart(fig_seller, use_container_width=True)

    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # BARIS 3: WAKTU TERSIBUK DALAM SETAHUN (FULL WIDTH)
    # --------------------------------------------------------------------------
    with st.container(border=True):
        monthly_sales = (
            filtered_df.dropna(subset=["month"])
            .groupby("month")["order_id"]
            .nunique()
            .reindex(range(1, 13), fill_value=0)
            .reset_index()
        )
        monthly_sales.columns = ["month", "orders"]
        monthly_sales["month_name"] = [MONTH_LABELS[m - 1] for m in monthly_sales["month"]]
        peak_row = monthly_sales.loc[monthly_sales["orders"].idxmax()]

        st.markdown("#### 5. Waktu Tersibuk dalam Setahun")
        st.caption(
            f"Tren jumlah pesanan unik per bulan. Puncak transaksi terjadi pada bulan "
            f"**{peak_row['month_name']}** dengan **{peak_row['orders']:,}** pesanan."
        )

        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=monthly_sales["month_name"],
                y=monthly_sales["orders"],
                mode="lines+markers",
                name="Pesanan Unik",
                line=dict(color=PRIMARY, width=3, shape="spline"),
                marker=dict(size=8, color="#FFFFFF", line=dict(color=PRIMARY, width=2.5)),
                fill="tozeroy",
                fillcolor="rgba(79, 70, 229, 0.10)",
                hovertemplate="<b>Bulan %{x}</b><br>Pesanan: %{y:,}<extra></extra>",
            )
        )
        fig_trend.add_trace(
            go.Scatter(
                x=[peak_row["month_name"]],
                y=[peak_row["orders"]],
                mode="markers+text",
                name="Bulan Puncak",
                marker=dict(size=13, color=ACCENT, line=dict(color="#FFFFFF", width=2)),
                text=[f"Puncak: {peak_row['orders']:,}"],
                textposition="top center",
                textfont=dict(color=ACCENT, size=12, family="Inter, Segoe UI, sans-serif"),
                hovertemplate="<b>Puncak (%{x})</b><br>Pesanan: %{y:,}<extra></extra>",
            )
        )
        apply_clean_layout(fig_trend, height=340)
        fig_trend.update_layout(showlegend=False)
        fig_trend.update_xaxes(title_text="Bulan", showgrid=False)
        fig_trend.update_yaxes(title_text="Jumlah Pesanan Unik", showgrid=True)
        st.plotly_chart(fig_trend, use_container_width=True)

with tab_data:
    with st.container(border=True):
        st.markdown("#### Pratinjau Data Terfilter")
        st.caption(
            f"Menampilkan 500 baris pertama dari **{len(filtered_df):,}** total baris sesuai filter aktif."
        )
        display_cols = [
            "order_id",
            "order_status",
            "order_purchase_timestamp",
            "customer_city",
            "customer_state",
            "payment_type",
            "payment_value",
            "review_score",
            "product_category_name",
        ]
        existing_cols = [c for c in display_cols if c in filtered_df.columns]
        st.dataframe(
            filtered_df[existing_cols].head(500),
            use_container_width=True,
            hide_index=True,
        )

        csv_bytes = filtered_df[existing_cols].head(5000).to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Unduh Sampel Data (CSV, maks 5.000 baris)",
            data=csv_bytes,
            file_name="ecommerce_filtered_data.csv",
            mime="text/csv",
        )

st.markdown(
    """
    <div style="text-align:center; color:#94A3B8; font-size:0.8rem; margin-top:1.5rem;">
        Dashboard Analitik E-Commerce • Dibangun dengan Streamlit & Plotly
    </div>
    """,
    unsafe_allow_html=True,
)
