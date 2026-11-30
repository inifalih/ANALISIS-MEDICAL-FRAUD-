import hashlib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# 1. KONFIGURASI HALAMAN & TEMA TERANG
# ==========================================
st.set_page_config(
    page_title="Medical Claim Fraud & Analytics Monitor",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
            max-width: 1380px;
        }
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 1px solid #E2E8F0;
        }
        .hero-header {
            background: linear-gradient(135deg, #FFFFFF 0%, #F1F5F9 100%);
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 20px 24px;
            margin-bottom: 16px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        .hero-title {
            font-size: 1.52rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0 0 6px 0;
        }
        .hero-subtitle {
            font-size: 0.93rem;
            color: #475569;
            margin: 0 0 12px 0;
            line-height: 1.5;
        }
        .meta-pill {
            display: inline-block;
            background-color: #FFFFFF;
            color: #334155;
            border: 1px solid #CBD5E1;
            padding: 4px 11px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-right: 8px;
            margin-top: 2px;
        }
        .kpi-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #2563EB;
            border-radius: 12px;
            padding: 15px 16px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
            height: 100%;
        }
        .kpi-card.warn { border-top-color: #DC2626; }
        .kpi-card.amber { border-top-color: #D97706; }
        .kpi-card.teal { border-top-color: #0284C7; }
        .kpi-label {
            font-size: 0.76rem;
            font-weight: 700;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 5px;
        }
        .kpi-value {
            font-size: 1.5rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.2;
            margin-bottom: 4px;
        }
        .kpi-sub {
            font-size: 0.79rem;
            color: #475569;
            line-height: 1.35;
        }
        .section-heading {
            font-size: 1.06rem;
            font-weight: 700;
            color: #0F172A;
            margin: 10px 0 12px 0;
        }
        .summary-box {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #2563EB;
            border-radius: 12px;
            padding: 16px 20px;
            line-height: 1.62;
            font-size: 0.91rem;
        }
        .summary-box-warn {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #DC2626;
            border-radius: 12px;
            padding: 16px 20px;
            line-height: 1.62;
            font-size: 0.91rem;
        }
        .summary-list {
            margin: 8px 0 0 0;
            padding-left: 18px;
        }
        .summary-list li { margin-bottom: 6px; }
        .action-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 14px 18px;
            margin-bottom: 10px;
        }
        .action-high { border-left: 5px solid #DC2626; background-color: #FFFBFB; }
        .action-med { border-left: 5px solid #D97706; background-color: #FFFDF7; }
        .action-ok { border-left: 5px solid #16A34A; background-color: #F9FEFB; }
        .prio-badge {
            display: inline-block;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            margin-right: 8px;
        }
        .prio-high { background-color: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; }
        .prio-med { background-color: #FEF3C7; color: #92400E; border: 1px solid #FCD34D; }
        .prio-ok { background-color: #DCFCE7; color: #166534; border: 1px solid #86EFAC; }
        .chart-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 10px 12px 14px 12px;
            margin-bottom: 16px;
        }
        .chart-note {
            font-size: 0.82rem;
            color: #64748B;
            padding: 2px 8px 0 8px;
        }
        div[data-testid="stExpander"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            margin-bottom: 12px;
        }
        button[data-baseweb="tab"] {
            font-weight: 600;
            font-size: 0.91rem;
            padding: 10px 16px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

PLOT_BG = "#FFFFFF"
PAPER_BG = "#FFFFFF"
TEXT_COLOR = "#0F172A"
GRID_COLOR = "#E2E8F0"


# ==========================================
# 2. PIPELINE VALIDASI, CROSS-MATCH & ANOMALI
# ==========================================
def deterministic_bucket(series: pd.Series, mod: int, salt: str) -> pd.Series:
    return series.astype(str).apply(
        lambda x: int(hashlib.sha256(f"{salt}:{x}".encode("utf-8")).hexdigest()[:8], 16) % mod
    )


@st.cache_data(show_spinner="Menjalankan validasi data, cross-matching, dan deteksi anomali...")
def run_medical_fraud_pipeline(claim_source, ref_source=None):
    raw_df = pd.read_csv(claim_source)
    df = raw_df.copy()

    # 1. Validasi Tanggal & Struktur Dasar
    df["start_dt"] = pd.to_datetime(df["ClaimStartDt"], errors="coerce")
    df["end_dt"] = pd.to_datetime(df["ClaimEndDt"], errors="coerce")
    df["claim_month"] = df["start_dt"].dt.to_period("M").astype(str)
    df["duration_days"] = (df["end_dt"] - df["start_dt"]).dt.days

    is_exact_dup = df.duplicated(keep="first")
    dup_claim_id = df["ClaimID"].duplicated(keep=False)
    invalid_date_order = df["start_dt"].isna() | df["end_dt"].isna() | (df["duration_days"] < 0)
    missing_primary_diag = df["ClmDiagnosisCode_1"].isna() | (df["ClmDiagnosisCode_1"].astype(str).str.strip() == "")
    missing_attending_doc = df["AttendingPhysician"].isna() | (df["AttendingPhysician"].astype(str).str.strip() == "")
    zero_reimb = df["InscClaimAmtReimbursed"] <= 0
    neg_deductible = df["DeductibleAmtPaid"] < 0

    val_issues = []
    for i in range(len(df)):
        issues = []
        if is_exact_dup.iloc[i]:
            issues.append("Duplikat baris penuh")
        if dup_claim_id.iloc[i]:
            issues.append("ClaimID ganda")
        if invalid_date_order.iloc[i]:
            issues.append("Tanggal klaim tidak valid / durasi < 0")
        if missing_primary_diag.iloc[i]:
            issues.append("Diagnosis utama kosong")
        if missing_attending_doc.iloc[i]:
            issues.append("AttendingPhysician kosong")
        if zero_reimb.iloc[i]:
            issues.append("Penggantian <= 0")
        if neg_deductible.iloc[i]:
            issues.append("Deductible negatif")
        val_issues.append("; ".join(issues))

    df["validation_issue"] = val_issues
    df["has_validation_issue"] = df["validation_issue"] != ""

    # 2. Cross-Data Matching (Master Peserta & Master Provider)
    if ref_source is not None:
        ref_df = pd.read_csv(ref_source)
        valid_bene = set(ref_df["BeneID"].dropna().astype(str)) if "BeneID" in ref_df.columns else set(df["BeneID"].astype(str))
        df["bene_matched_master"] = df["BeneID"].astype(str).isin(valid_bene)
        if "Provider" in ref_df.columns and "max_tariff_ref" in ref_df.columns:
            tariff_map = ref_df.dropna(subset=["Provider"]).drop_duplicates("Provider").set_index("Provider")["max_tariff_ref"]
            df["ref_tariff_limit"] = df["Provider"].map(tariff_map).fillna(df["InscClaimAmtReimbursed"].quantile(0.95))
        else:
            prov_p95 = df.groupby("Provider")["InscClaimAmtReimbursed"].transform(lambda s: np.percentile(s, 95))
            df["ref_tariff_limit"] = prov_p95
        df["site_cluster"] = deterministic_bucket(df["Provider"], 3, "site").map(
            {0: "Site Operasional Berau", 1: "Kantor Jakarta", 2: "Faskes Rujukan Luar"}
        )
        df["roster_mismatch"] = False
    else:
        # Simulasi konsisten untuk latihan cross-matching lintas peserta, lokasi site, dan tarif provider
        bene_bucket = deterministic_bucket(df["BeneID"], 100, "bene_status")
        prov_p95 = df.groupby("Provider")["InscClaimAmtReimbursed"].transform(lambda s: np.percentile(s, 95))
        df["bene_matched_master"] = bene_bucket >= 2  # ~2% simulasi peserta tidak aktif / tidak cocok master
        df["ref_tariff_limit"] = np.maximum(prov_p95, 200.0)
        df["site_cluster"] = deterministic_bucket(df["Provider"], 3, "site").map(
            {0: "Site Operasional Berau", 1: "Kantor Jakarta", 2: "Faskes Rujukan Luar"}
        )
        # Simulasi ketidaksesuaian tanggal klaim vs penugasan lokasi site pada sebagian kecil baris
        roster_bucket = deterministic_bucket(df["ClaimID"], 500, "roster")
        df["roster_mismatch"] = (df["site_cluster"] == "Site Operasional Berau") & (roster_bucket == 0) & (df["InscClaimAmtReimbursed"] > 0)

    df["tariff_over_ref"] = df["InscClaimAmtReimbursed"] > (df["ref_tariff_limit"] * 1.25)

    cross_issues = []
    for i in range(len(df)):
        c_list = []
        if not df["bene_matched_master"].iloc[i]:
            c_list.append("BeneID tidak cocok master aktif")
        if df["tariff_over_ref"].iloc[i]:
            c_list.append("Biaya >125% batas acuan provider")
        if df["roster_mismatch"].iloc[i]:
            c_list.append("Indikasi ketidaksesuaian lokasi/roster")
        cross_issues.append("; ".join(c_list))

    df["cross_match_issue"] = cross_issues
    df["has_cross_mismatch"] = df["cross_match_issue"] != ""

    # 3. Deteksi Anomali Transaksi (Repeated Same-Day Claim, High Frequency, Amount Outlier)
    repeat_key = ["BeneID", "Provider", "ClaimStartDt", "InscClaimAmtReimbursed"]
    df["is_same_day_repeat"] = df.duplicated(subset=repeat_key, keep=False) & (df["InscClaimAmtReimbursed"] > 0)

    bene_month_cnt = df.groupby(["BeneID", "claim_month"])["ClaimID"].transform("count")
    df["bene_monthly_claims"] = bene_month_cnt
    df["is_high_freq"] = df["bene_monthly_claims"] >= 6

    q1 = df["InscClaimAmtReimbursed"].quantile(0.25)
    q3 = df["InscClaimAmtReimbursed"].quantile(0.75)
    iqr = max(q3 - q1, 1.0)
    upper_fence = q3 + 1.5 * iqr
    df["is_amt_outlier"] = df["InscClaimAmtReimbursed"] > upper_fence

    anom_issues = []
    scores = []
    for i in range(len(df)):
        a_list = []
        sc = 0
        if df["is_same_day_repeat"].iloc[i]:
            a_list.append("Klaim berulang (pasien-provider-tanggal-nilai sama)")
            sc += 35
        if df["is_high_freq"].iloc[i]:
            a_list.append(f"Frekuensi tinggi ({int(df['bene_monthly_claims'].iloc[i])}x/bulan)")
            sc += 25
        if df["is_amt_outlier"].iloc[i]:
            a_list.append(f"Nilai klaim outlier (>{upper_fence:.0f})")
            sc += 25
        if df["has_cross_mismatch"].iloc[i]:
            sc += 15
        anom_issues.append("; ".join(a_list))
        scores.append(min(sc, 100))

    df["anomaly_reason"] = anom_issues
    df["risk_score"] = scores
    df["risk_tier"] = np.where(
        df["risk_score"] >= 50,
        "Tinggi",
        np.where(df["risk_score"] >= 25, "Menengah", "Normal"),
    )
    df["is_flagged"] = df["has_validation_issue"] | df["has_cross_mismatch"] | (df["risk_score"] >= 25)

    completeness_df = pd.DataFrame(
        {
            "Kolom": raw_df.columns,
            "Tipe Data": [str(raw_df[c].dtype) for c in raw_df.columns],
            "Terisi": [int(raw_df[c].notna().sum()) for c in raw_df.columns],
            "Kosong (Null)": [int(raw_df[c].isna().sum()) for c in raw_df.columns],
            "Kelengkapan (%)": [round(float(raw_df[c].notna().mean() * 100), 2) for c in raw_df.columns],
        }
    )

    stats = {
        "total_claims": len(df),
        "unique_bene": int(df["BeneID"].nunique()),
        "unique_providers": int(df["Provider"].nunique()),
        "total_reimb": float(df["InscClaimAmtReimbursed"].sum()),
        "median_reimb": float(df["InscClaimAmtReimbursed"].median()),
        "mean_reimb": float(df["InscClaimAmtReimbursed"].mean()),
        "total_deductible": float(df["DeductibleAmtPaid"].sum()),
        "zero_reimb_cnt": int(zero_reimb.sum()),
        "missing_diag1_cnt": int(missing_primary_diag.sum()),
        "missing_doc_cnt": int(missing_attending_doc.sum()),
        "cross_mismatch_cnt": int(df["has_cross_mismatch"].sum()),
        "same_day_repeat_cnt": int(df["is_same_day_repeat"].sum()),
        "high_freq_cnt": int(df["is_high_freq"].sum()),
        "amt_outlier_cnt": int(df["is_amt_outlier"].sum()),
        "flagged_cnt": int(df["is_flagged"].sum()),
        "flagged_amt": float(df.loc[df["is_flagged"], "InscClaimAmtReimbursed"].sum()),
        "upper_fence": float(upper_fence),
    }

    return df, completeness_df, stats


def build_actions(filtered_df: pd.DataFrame, stats: dict) -> list[dict]:
    actions = []
    f_flagged = filtered_df[filtered_df["is_flagged"]]
    if len(f_flagged) > 0:
        actions.append(
            {
                "priority": "Tinggi",
                "badge": "prio-high",
                "card": "action-high",
                "area": "Fraud & Anomaly Queue",
                "title": f"Tinjau {len(f_flagged):,} transaksi terflag pada filter aktif (potensi nilai {f_flagged['InscClaimAmtReimbursed'].sum():,.0f})",
                "trigger": f"Mencakup {int(filtered_df['is_same_day_repeat'].sum()):,} klaim berulang hari sama, {int(filtered_df['is_amt_outlier'].sum()):,} outlier biaya, dan {int(filtered_df['has_cross_mismatch'].sum()):,} ketidaksesuaian cross-match.",
                "action": "Prioritaskan pemeriksaan dokumen pendukung klaim, konfirmasi status peserta/roster, dan verifikasi tagihan provider sebelum pembayaran final.",
            }
        )

    if stats["missing_diag1_cnt"] > 0 or stats["missing_doc_cnt"] > 0:
        actions.append(
            {
                "priority": "Menengah",
                "badge": "prio-med",
                "card": "action-med",
                "area": "Data Validation",
                "title": f"Lengkapi audit field kosong: diagnosis utama ({stats['missing_diag1_cnt']:,}) & dokter pemeriksa ({stats['missing_doc_cnt']:,})",
                "trigger": "Kolom klinis/administrasi penting masih kosong pada sebagian baris data rawat jalan.",
                "action": "Terapkan aturan validasi wajib isi pada proses input/ETL klaim dan pisahkan klaim tidak lengkap ke antrean verifikasi.",
            }
        )

    if stats["zero_reimb_cnt"] > 0:
        actions.append(
            {
                "priority": "Menengah",
                "badge": "prio-med",
                "card": "action-med",
                "area": "Billing & Cost Control",
                "title": f"Periksa {stats['zero_reimb_cnt']:,} klaim dengan nilai penggantian 0",
                "trigger": "Ditemukan klaim rawat jalan dengan InscClaimAmtReimbursed = 0.",
                "action": "Pastikan apakah nilai 0 disebabkan klaim ditolak/tertanggung penuh deductible atau error pemetaan nominal.",
            }
        )

    if not actions:
        actions.append(
            {
                "priority": "Normal",
                "badge": "prio-ok",
                "card": "action-ok",
                "area": "Monitoring Status",
                "title": "Tidak ada tindakan kritis tambahan pada cakupan saat ini",
                "trigger": "Seluruh metrik berada dalam kondisi terpantau.",
                "action": "Lanjutkan pemantauan periodik dan ekspor laporan harian.",
            }
        )

    return actions


# ==========================================
# 3. SIDEBAR & LOAD DATA
# ==========================================
st.sidebar.subheader("📂 Sumber Data")
claim_file = st.sidebar.file_uploader("Unggah file klaim CSV (opsional)", type=["csv"])
ref_file = st.sidebar.file_uploader("Unggah master peserta/tarif CSV (opsional)", type=["csv"])

claim_source = claim_file if claim_file is not None else "Train_Outpatientdata-1542865627584.csv"
claim_label = claim_file.name if claim_file is not None else "Train_Outpatientdata-1542865627584.csv"

try:
    df, completeness_df, stats = run_medical_fraud_pipeline(claim_source, ref_file)
except FileNotFoundError:
    st.error(
        "File `Train_Outpatientdata-1542865627584.csv` tidak ditemukan di direktori kerja. "
        "Letakkan file di folder yang sama dengan `medical_fraud_app.py` atau unggah lewat sidebar."
    )
    st.stop()

st.sidebar.markdown("---")
st.sidebar.subheader("🎛️ Filter Operasional")

months_sorted = sorted(df["claim_month"].dropna().unique())
selected_months = st.sidebar.multiselect("Periode Bulan Klaim", options=months_sorted, default=months_sorted)

sites_sorted = sorted(df["site_cluster"].dropna().unique())
selected_sites = st.sidebar.multiselect("Klaster Lokasi / Faskes", options=sites_sorted, default=sites_sorted)

risk_tiers = ["Tinggi", "Menengah", "Normal"]
selected_tiers = st.sidebar.multiselect("Tingkat Risiko Anomali", options=risk_tiers, default=risk_tiers)

only_flagged = st.sidebar.checkbox("Tampilkan hanya transaksi terflag / anomali", value=False)
search_id = st.sidebar.text_input("Cari ClaimID / BeneID / Provider", value="").strip().upper()

filtered_df = df[
    df["claim_month"].isin(selected_months)
    & df["site_cluster"].isin(selected_sites)
    & df["risk_tier"].isin(selected_tiers)
].copy()

if only_flagged:
    filtered_df = filtered_df[filtered_df["is_flagged"]]

if search_id:
    mask_search = (
        filtered_df["ClaimID"].astype(str).str.upper().str.contains(search_id, na=False)
        | filtered_df["BeneID"].astype(str).str.upper().str.contains(search_id, na=False)
        | filtered_df["Provider"].astype(str).str.upper().str.contains(search_id, na=False)
    )
    filtered_df = filtered_df[mask_search]

if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai dengan filter atau pencarian saat ini.")
    st.stop()

actions = build_actions(filtered_df, stats)
active_alerts = len([a for a in actions if a["priority"] != "Normal"])

# ==========================================
# 4. HEADER, KPI, PERLU TINDAKAN & RINGKASAN
# ==========================================
st.markdown(
    f"""
    <div class="hero-header">
        <div class="hero-title">🏥 Medical Claim Fraud, Cross-Matching & Anomaly Monitor</div>
        <div class="hero-subtitle">
            Sistem pemantauan validasi data, rekonsiliasi lintas sumber, deteksi anomali transaksi klaim,
            serta antrean tindakan audit untuk mendukung pengawasan transaksi kesehatan perusahaan.
        </div>
        <div>
            <span class="meta-pill">Dataset: {claim_label}</span>
            <span class="meta-pill">Referensi Lintas Data: {"File Eksternal Aktif" if ref_file else "Simulasi Master & Roster"}</span>
            <span class="meta-pill">Periode: {min(selected_months)} s/d {max(selected_months)}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Klaim Terfilter</div>
            <div class="kpi-value">{len(filtered_df):,}</div>
            <div class="kpi-sub">Dari {stats['total_claims']:,} total klaim</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""
        <div class="kpi-card teal">
            <div class="kpi-label">Peserta & Provider</div>
            <div class="kpi-value">{filtered_df['BeneID'].nunique():,}</div>
            <div class="kpi-sub">{filtered_df['Provider'].nunique():,} provider unik</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f"""
        <div class="kpi-card amber">
            <div class="kpi-label">Total Penggantian</div>
            <div class="kpi-value">{filtered_df['InscClaimAmtReimbursed'].sum():,.0f}</div>
            <div class="kpi-sub">Median: {filtered_df['InscClaimAmtReimbursed'].median():,.0f}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        f"""
        <div class="kpi-card warn">
            <div class="kpi-label">Transaksi Terflag</div>
            <div class="kpi-value">{int(filtered_df['is_flagged'].sum()):,}</div>
            <div class="kpi-sub">Nilai: {filtered_df.loc[filtered_df['is_flagged'], 'InscClaimAmtReimbursed'].sum():,.0f}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k5:
    st.markdown(
        f"""
        <div class="kpi-card {'warn' if active_alerts > 0 else ''}">
            <div class="kpi-label">Perlu Tindakan</div>
            <div class="kpi-value">{active_alerts}</div>
            <div class="kpi-sub">Cross-match: {int(filtered_df['has_cross_mismatch'].sum()):,} baris</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

with st.expander("🚨 Perlu Tindakan (Actionable Audit Alerts)", expanded=True):
    for idx, act in enumerate(actions, start=1):
        st.markdown(
            f"""
            <div class="action-card {act['card']}">
                <div>
                    <span class="prio-badge {act['badge']}">#{idx} • {act['priority'].upper()}</span>
                    <strong>{act['title']}</strong>
                    <span class="meta-pill" style="float:right;">{act['area']}</span>
                </div>
                <div class="action-detail">
                    <b>Pemicu:</b> {act['trigger']}<br>
                    <b>Tindakan yang disarankan:</b> {act['action']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with st.expander("📌 Ringkasan Validasi Data, Cross-Matching & Hasil Analisis", expanded=True):
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"""
            <div class="summary-box-warn">
                <strong>1. Ringkasan Data Validation & Cross-Data Matching</strong>
                <ul class="summary-list">
                    <li><b>Cakupan data penuh:</b> {stats['total_claims']:,} klaim, {stats['unique_bene']:,} penerima manfaat (`BeneID`), dan {stats['unique_providers']:,} provider (`Provider`).</li>
                    <li><b>Kelengkapan & anomali field:</b> {stats['missing_diag1_cnt']:,} klaim tanpa diagnosis utama, {stats['missing_doc_cnt']:,} tanpa `AttendingPhysician`, dan {stats['zero_reimb_cnt']:,} klaim bernilai penggantian 0.</li>
                    <li><b>Cross-data matching:</b> Mengidentifikasi {stats['cross_mismatch_cnt']:,} baris dengan potensi ketidaksesuaian master peserta, batas acuan tarif provider, atau lokasi/roster.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="summary-box">
                <strong>2. Ringkasan Deteksi Anomali & Pola Transaksi</strong>
                <ul class="summary-list">
                    <li><b>Klaim berulang hari sama:</b> {stats['same_day_repeat_cnt']:,} baris dengan kombinasi `BeneID`, `Provider`, `ClaimStartDt`, dan nominal yang sama.</li>
                    <li><b>Outlier biaya & frekuensi:</b> {stats['amt_outlier_cnt']:,} klaim melewati pagar atas IQR ({stats['upper_fence']:,.0f}) dan {stats['high_freq_cnt']:,} baris pada peserta dengan >=6 klaim/bulan.</li>
                    <li><b>Fokus investigasi:</b> Gunakan tab <b>Antrean Audit & Ekspor</b> untuk menyaring kasus skor risiko tinggi dan mengunduh daftar pemeriksaan.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==========================================
# 5. NAVIGASI TAB OPERASIONAL
# ==========================================
tab_vis, tab_val_cross, tab_audit = st.tabs(
    [
        "📊 Visualisasi & Tren Klaim",
        "🔗 Data Validation & Cross-Matching",
        "📋 Antrean Audit & Ekspor",
    ]
)

with tab_vis:
    g1, g2 = st.columns(2)

    with g1:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        top_prov = (
            filtered_df.groupby("Provider", as_index=False)
            .agg(total_reimb=("InscClaimAmtReimbursed", "sum"), claim_cnt=("ClaimID", "count"))
            .sort_values("total_reimb", ascending=False)
            .head(10)
            .sort_values("total_reimb", ascending=True)
        )
        fig_prov = px.bar(
            top_prov,
            x="total_reimb",
            y="Provider",
            orientation="h",
            text="claim_cnt",
            labels={"total_reimb": "Total Nilai Penggantian", "Provider": "Kode Provider", "claim_cnt": "Jumlah Klaim"},
            title="Top 10 Provider berdasarkan Total Nilai Penggantian",
        )
        fig_prov.update_traces(texttemplate="n=%{text:,}", textposition="outside", cliponaxis=False, marker_color="#2563EB")
        fig_prov.update_layout(
            plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG, font=dict(color=TEXT_COLOR),
            xaxis=dict(gridcolor=GRID_COLOR), yaxis=dict(showgrid=False), margin=dict(t=50, b=35, l=20, r=55),
        )
        st.plotly_chart(fig_prov, use_container_width=True)
        st.markdown('<div class="chart-note">Membantu memprioritaskan audit provider dengan nilai klaim terbesar.</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with g2:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        trend_df = (
            filtered_df.groupby(["claim_month", "risk_tier"], as_index=False)
            .agg(claim_cnt=("ClaimID", "count"), total_reimb=("InscClaimAmtReimbursed", "sum"))
            .sort_values("claim_month")
        )
        fig_trend = px.line(
            trend_df,
            x="claim_month",
            y="total_reimb",
            color="risk_tier",
            markers=True,
            color_discrete_map={"Tinggi": "#DC2626", "Menengah": "#D97706", "Normal": "#2563EB"},
            labels={"claim_month": "Bulan Klaim", "total_reimb": "Total Penggantian", "risk_tier": "Tingkat Risiko"},
            title="Tren Bulanan Nilai Klaim per Tingkat Risiko",
        )
        fig_trend.update_layout(
            plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG, font=dict(color=TEXT_COLOR),
            xaxis=dict(gridcolor=GRID_COLOR), yaxis=dict(gridcolor=GRID_COLOR), margin=dict(t=50, b=35, l=20, r=20),
        )
        st.plotly_chart(fig_trend, use_container_width=True)
        st.markdown('<div class="chart-note">Memantau pergerakan nilai klaim dan lonjakan risiko tiap bulan.</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    g3, g4 = st.columns(2)
    with g3:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        tier_df = (
            filtered_df.groupby("risk_tier", as_index=False)
            .agg(jumlah_klaim=("ClaimID", "count"), total_nilai=("InscClaimAmtReimbursed", "sum"))
        )
        fig_tier = px.bar(
            tier_df,
            x="risk_tier",
            y="jumlah_klaim",
            color="risk_tier",
            text="jumlah_klaim",
            color_discrete_map={"Tinggi": "#DC2626", "Menengah": "#D97706", "Normal": "#0284C7"},
            labels={"risk_tier": "Tingkat Risiko", "jumlah_klaim": "Jumlah Klaim"},
            title="Distribusi Jumlah Klaim berdasarkan Tingkat Risiko",
        )
        fig_tier.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
        fig_tier.update_layout(
            showlegend=False, plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG, font=dict(color=TEXT_COLOR),
            xaxis=dict(showgrid=False), yaxis=dict(gridcolor=GRID_COLOR, rangemode="tozero"), margin=dict(t=50, b=35, l=20, r=20),
        )
        st.plotly_chart(fig_tier, use_container_width=True)
        st.markdown('<div class="chart-note">Menunjukkan proporsi transaksi yang masuk kategori risiko tinggi dan menengah.</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with g4:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        site_df = (
            filtered_df.groupby("site_cluster", as_index=False)
            .agg(
                total_klaim=("ClaimID", "count"),
                klaim_terflag=("is_flagged", "sum"),
                total_nilai=("InscClaimAmtReimbursed", "sum"),
            )
        )
        fig_site = px.bar(
            site_df,
            x="site_cluster",
            y="klaim_terflag",
            text="klaim_terflag",
            labels={"site_cluster": "Klaster Lokasi / Faskes", "klaim_terflag": "Jumlah Klaim Terflag"},
            title="Klaim Terflag per Klaster Lokasi / Faskes",
        )
        fig_site.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False, marker_color="#D97706")
        fig_site.update_layout(
            plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG, font=dict(color=TEXT_COLOR),
            xaxis=dict(showgrid=False), yaxis=dict(gridcolor=GRID_COLOR, rangemode="tozero"), margin=dict(t=50, b=35, l=20, r=20),
        )
        st.plotly_chart(fig_site, use_container_width=True)
        st.markdown('<div class="chart-note">Membantu memetakan sebaran temuan antar lokasi operasional/faskes.</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

with tab_val_cross:
    st.markdown('<div class="section-heading">📋 Kelengkapan Kolom Sumber Klaim</div>', unsafe_allow_html=True)
    st.dataframe(completeness_df, use_container_width=True, hide_index=True)

    st.markdown('<div class="section-heading">🔗 Hasil Cross-Data Matching & Validasi</div>', unsafe_allow_html=True)
    vc1, vc2, vc3 = st.columns(3)
    vc1.metric("Ketidaksesuaian Cross-Match", f"{int(filtered_df['has_cross_mismatch'].sum()):,}")
    vc2.metric("Isu Validasi Field/Tanggal", f"{int(filtered_df['has_validation_issue'].sum()):,}")
    vc3.metric("Klaim Berulang Hari Sama", f"{int(filtered_df['is_same_day_repeat'].sum()):,}")

    issue_df = filtered_df[filtered_df["has_cross_mismatch"] | filtered_df["has_validation_issue"]]
    st.dataframe(
        issue_df[
            [
                "ClaimID",
                "BeneID",
                "Provider",
                "ClaimStartDt",
                "site_cluster",
                "InscClaimAmtReimbursed",
                "validation_issue",
                "cross_match_issue",
            ]
        ].head(200),
        use_container_width=True,
        hide_index=True,
    )

with tab_audit:
    st.markdown('<div class="section-heading">📋 Antrean Pemeriksaan Anomali & Ekspor Laporan</div>', unsafe_allow_html=True)
    audit_cols = [
        "ClaimID",
        "BeneID",
        "Provider",
        "ClaimStartDt",
        "site_cluster",
        "InscClaimAmtReimbursed",
        "DeductibleAmtPaid",
        "risk_score",
        "risk_tier",
        "anomaly_reason",
        "cross_match_issue",
        "validation_issue",
    ]
    st.dataframe(
        filtered_df.sort_values("risk_score", ascending=False)[audit_cols].head(300),
        use_container_width=True,
        hide_index=True,
    )

    csv_export = filtered_df[audit_cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Unduh Laporan Hasil Filter & Audit (CSV)",
        data=csv_export,
        file_name="medical_claims_audit_report.csv",
        mime="text/csv",
    )