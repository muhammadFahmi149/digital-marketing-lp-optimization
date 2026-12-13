"""Dasbor Interaktif Optimasi Anggaran Pemasaran Digital (Gradio).

Menjalankan solver Two-Phase Simplex (from scratch) + verifikasi SciPy HiGHS,
menampilkan lintasan konvergensi, Front Pareto (Konversi vs Impresi),
serta analisis dualitas & sensitivitas secara langsung (live).
"""

import argparse
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import linprog
import gradio as gr


def load_channel_params():
    """Muat parameter kanal dari CSV outputs jika ada, fallback ke KaggleHub."""
    candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "01_parameter_kanal.csv"),
        "/content/outputs/01_parameter_kanal.csv",
    ]
    for path in candidates:
        if os.path.exists(path):
            return pd.read_csv(path)

    import kagglehub

    dataset_dir = kagglehub.dataset_download("manishabhatt22/marketing-campaign-performance-dataset")
    csv_files = [f for f in os.listdir(dataset_dir) if f.lower().endswith(".csv")]
    df = pd.read_csv(os.path.join(dataset_dir, csv_files[0]))
    df["Acquisition_Cost_Num"] = (
        df["Acquisition_Cost"].astype(str).str.replace(r"[$,]", "", regex=True).astype(float)
    )
    df["Conv_per_Dollar"] = (df["Clicks"] * df["Conversion_Rate"]) / df["Acquisition_Cost_Num"]
    df["Impr_per_Dollar"] = df["Impressions"] / df["Acquisition_Cost_Num"]
    params = (
        df.groupby("Channel_Used", as_index=False)
          .agg(
              Jumlah_Kampanye=("Campaign_ID", "count"),
              Avg_Cost=("Acquisition_Cost_Num", "mean"),
              Avg_ROI=("ROI", "mean"),
              Avg_Conversion_Rate=("Conversion_Rate", "mean"),
              r_i=("Conv_per_Dollar", "mean"),
              v_i=("Impr_per_Dollar", "mean"),
          )
          .sort_values("r_i", ascending=False)
          .reset_index(drop=True)
    )
    params.insert(0, "Var", [f"x{i+1}" for i in range(len(params))])
    return params


BASE_PARAMS = load_channel_params()
CHANNELS = BASE_PARAMS["Channel_Used"].tolist()
VAR_NAMES = BASE_PARAMS["Var"].tolist()
R_BASE = BASE_PARAMS["r_i"].to_numpy(dtype=float)
V_BASE = BASE_PARAMS["v_i"].to_numpy(dtype=float)
N_CH = len(CHANNELS)


def build_lp_matrices(r_vec, v_vec, b_total, l_bound, u_bound, v_min):
    m = len(r_vec)
    A = np.vstack([np.ones((1, m)), np.eye(m), -np.eye(m), -v_vec.reshape(1, -1)])
    b = np.concatenate([[b_total], np.full(m, u_bound), -np.full(m, l_bound), [-v_min]])
    names = (
        ["Total Anggaran (B_total)"]
        + [f"Batas Atas {c} (U_{i+1})" for i, c in enumerate(CHANNELS)]
        + [f"Batas Bawah {c} (L_{i+1})" for i, c in enumerate(CHANNELS)]
        + ["Target Impresi Minimal (V_min)"]
    )
    is_ge = [False] + [False] * m + [True] * m + [True]
    return A, b, names, is_ge


def two_phase_simplex(c, A_ub, b_ub, var_names, tol=1e-9, max_iter=500):
    """Two-Phase Simplex (maksimasi c^T x s.t. A_ub x <= b_ub, x >= 0) dengan log iterasi."""
    m, n_vars = A_ub.shape
    A, b = A_ub.astype(float).copy(), b_ub.astype(float).copy()
    slack_cols, art_cols, basis = [], [], []
    col_names = list(var_names)

    for i in range(m):
        col = np.zeros(m)
        if b[i] >= 0:
            col[i] = 1.0
            col_names.append(f"s{i+1}")
            basis.append(n_vars + i)
        else:
            A[i], b[i], col[i] = -A[i], -b[i], -1.0
            col_names.append(f"e{i+1}")
            art = np.zeros(m)
            art[i] = 1.0
            art_cols.append((i, art))
            basis.append(n_vars + m + len(art_cols) - 1)
        slack_cols.append(col)

    S = np.column_stack(slack_cols)
    n_struct = n_vars + m
    Art = np.column_stack([ac for _, ac in art_cols]) if art_cols else np.empty((m, 0))
    art_indices = list(range(n_struct, n_struct + len(art_cols)))
    col_names += [f"a{row_i+1}" for row_i, _ in art_cols]

    tab = np.hstack([A, S, Art, b.reshape(-1, 1)])
    history, step = [], 0

    def extract_x(T, cur_basis):
        x = np.zeros(n_vars)
        for r_i, b_col in enumerate(cur_basis):
            if b_col < n_vars:
                x[b_col] = T[r_i, -1]
        return x

    def pivot_loop(tableau, cur_basis, obj_row, phase_label, names):
        nonlocal step
        T = np.vstack([tableau, obj_row.reshape(1, -1)])
        for r_i, b_col in enumerate(cur_basis):
            if abs(T[-1, b_col]) > tol:
                T[-1] -= T[-1, b_col] * T[r_i]

        def log(enter="-", leave="-"):
            history.append({
                "Iterasi": step,
                "Fase": phase_label,
                "Var_Masuk": enter,
                "Var_Keluar": leave,
                "Obj_Fase": round(float(T[-1, -1]), 4),
                "Z_Konversi": round(float(c @ extract_x(T[:-1], cur_basis)), 4),
            })

        log()
        for _ in range(max_iter):
            reduced = T[-1, :-1]
            if np.min(reduced) >= -tol:
                break
            enter = int(np.argmin(reduced))
            col = T[:-1, enter]
            valid = np.where(col > tol)[0]
            if len(valid) == 0:
                return None, None, None
            ratios = T[valid, -1] / col[valid]
            cand = valid[np.isclose(ratios, np.min(ratios), atol=tol)]
            leave_row = int(cand[np.argmin([cur_basis[r_i] for r_i in cand])])
            leave_var = cur_basis[leave_row]

            T[leave_row] /= T[leave_row, enter]
            for r_i in range(T.shape[0]):
                if r_i != leave_row and abs(T[r_i, enter]) > tol:
                    T[r_i] -= T[r_i, enter] * T[leave_row]

            cur_basis[leave_row] = enter
            step += 1
            log(names[enter], names[leave_var])
        return T[:-1], T[-1], cur_basis

    if art_indices:
        obj_p1 = np.zeros(tab.shape[1])
        obj_p1[art_indices] = 1.0
        tab, obj1_end, basis = pivot_loop(tab, basis, obj_p1, "Fase I (Kelayakan)", col_names)
        if obj1_end is None or abs(obj1_end[-1]) >= 1e-6:
            return None
        tab = np.hstack([tab[:, :n_struct], tab[:, -1:]])
        col_names = col_names[:n_struct]

    obj_p2 = np.zeros(n_struct + 1)
    obj_p2[:n_vars] = -c
    tab_opt, obj2_end, basis_opt = pivot_loop(tab, basis, obj_p2, "Fase II (Optimalitas)", col_names)
    if obj2_end is None:
        return None
    return extract_x(tab_opt, basis_opt), float(obj2_end[-1]), pd.DataFrame(history), tab_opt, obj2_end, basis_opt


def compute_pareto_front(r_vec, v_vec, b_total, l_bound, u_bound, n_points=25):
    """Metode epsilon-constraint: trade-off maksimasi Konversi vs Impresi."""
    A0, b0, _, _ = build_lp_matrices(r_vec, v_vec, b_total, l_bound, u_bound, v_min=0.0)
    res_z = linprog(c=-r_vec, A_ub=A0, b_ub=b0, bounds=(0, None), method="highs")
    res_v = linprog(c=-v_vec, A_ub=A0, b_ub=b0, bounds=(0, None), method="highs")
    if not (res_z.success and res_v.success):
        return pd.DataFrame(columns=["Impresi", "Konversi"])

    v_lo, v_hi = float(v_vec @ res_z.x), float(-res_v.fun)
    eps_grid = np.linspace(v_lo, v_hi, n_points)
    pts = []
    for eps in eps_grid:
        Ae, be, _, _ = build_lp_matrices(r_vec, v_vec, b_total, l_bound, u_bound, v_min=eps)
        res = linprog(c=-r_vec, A_ub=Ae, b_ub=be, bounds=(0, None), method="highs")
        if res.success:
            pts.append({"Impresi": float(v_vec @ res.x), "Konversi": float(-res.fun)})
    return pd.DataFrame(pts)


def run_dashboard(b_total, l_bound, u_bound, v_min_pct, fb_delta_pct):
    """Callback utama Gradio untuk menghitung solusi, grafik, dan tabel secara live."""
    plt.close("all")
    r_vec = R_BASE.copy()
    # Indeks Facebook pada BASE_PARAMS (urut r_i) bisa dicari dinamis agar aman
    fb_idx = CHANNELS.index("Facebook")
    r_vec[fb_idx] *= 1.0 + fb_delta_pct / 100.0

    x_base = np.full(N_CH, b_total / N_CH)
    z_base = float(r_vec @ x_base)
    v_base = float(V_BASE @ x_base)
    v_min = (v_min_pct / 100.0) * v_base

    A_ub, b_ub, c_names, is_ge = build_lp_matrices(r_vec, V_BASE, b_total, l_bound, u_bound, v_min)
    res_p = linprog(c=-r_vec, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")

    if not res_p.success:
        warn = (
            f"### ⚠️ Model Tidak Layak (*Infeasible*)\n\n"
            f"Kombinasi batas saat ini (`B_total = ${b_total:,.0f}`, `L_i = ${l_bound:,.0f}`, "
            f"`U_i = ${u_bound:,.0f}`, `V_min = {v_min_pct:.1f}%`) tidak memiliki solusi yang memenuhi semua kendala.\n\n"
            f"**Tips:** Pastikan `6 × L_i ≤ B_total ≤ 6 × U_i` dan turunkan `Target Impresi Minimal`."
        )
        empty_df = pd.DataFrame()
        return warn, None, empty_df, empty_df, None, empty_df, None, None, empty_df

    simplex_out = two_phase_simplex(r_vec, A_ub, b_ub, VAR_NAMES)
    assert simplex_out is not None, "Two-Phase Simplex gagal pada masalah layak."
    x_s, z_s, hist_df, tab_opt, obj_opt, basis_opt = simplex_out

    x_opt = res_p.x
    z_opt = float(-res_p.fun)
    v_opt = float(V_BASE @ x_opt)
    assert np.allclose(x_s, x_opt, atol=1e-5) and np.isclose(z_s, z_opt, atol=1e-5)

    res_d = linprog(c=b_ub, A_ub=-A_ub.T, b_ub=-r_vec, bounds=(0, None), method="highs")
    y_dual = res_d.x
    w_opt = float(res_d.fun)
    shadow_signed = np.where(is_ge, -y_dual, y_dual)
    slack_vals = b_ub - (A_ub @ x_opt)

    gain_abs = z_opt - z_base
    gain_pct = (gain_abs / z_base) * 100.0
    summary_md = (
        f"### Ringkasan Solusi Optimal (Live)\n"
        f"| Metrik | Baseline (Merata) | Optimal Simpleks | Selisih / Status |\n"
        f"| :--- | :---: | :---: | :---: |\n"
        f"| **Total Konversi ($Z$)** | {z_base:,.2f} | **{z_opt:,.2f}** | **+{gain_abs:,.2f} (+{gain_pct:.2f}%)** |\n"
        f"| **Total Impresi ($V$)** | {v_base:,.1f} | **{v_opt:,.1f}** | Target ≥ {v_min:,.1f} (Surplus +{v_opt - v_min:,.1f}) |\n"
        f"| **Dualitas Kuat ($Z^* = W^*$)** | — | {z_opt:,.4f} == {w_opt:,.4f} | ✅ Terbukti (`|Z*-W*| = {abs(z_opt-w_opt):.1e}`) |\n"
        f"| **Iterasi Two-Phase Simplex** | — | {int(hist_df['Iterasi'].max())} iterasi | ✅ Identik dengan SciPy HiGHS |"
    )

    primal_df = pd.DataFrame({
        "Kanal": CHANNELS,
        "r_i (Konv/$)": np.round(r_vec, 6),
        "Baseline ($)": np.round(x_base, 2),
        "Optimal ($)": np.round(x_opt, 2),
        "Porsi (%)": np.round((x_opt / b_total) * 100.0, 1),
        "Konversi Optimal": np.round(r_vec * x_opt, 2),
    })

    dual_df = pd.DataFrame({
        "Kendala": c_names,
        "Shadow_Price_per_1k": np.round(shadow_signed * 1000.0, 4),
        "Status": ["Binding" if abs(s) < 1e-6 else "Non-Binding" for s in slack_vals],
    })

    # Plot 1: Alokasi Baseline vs Optimal
    fig_alloc, ax = plt.subplots(figsize=(9.5, 4.4))
    pos, w = np.arange(N_CH), 0.36
    ax.bar(pos - w / 2, x_base / 1000, width=w, label="Baseline (Merata)", color="#94A3B8")
    bars = ax.bar(pos + w / 2, x_opt / 1000, width=w, label="Optimal Simpleks (x*)", color="#1D4ED8")
    ax.axhline(u_bound / 1000, color="#DC2626", linestyle="--", linewidth=1.2, label=f"Batas Atas (${u_bound/1000:.0f}k)")
    ax.axhline(l_bound / 1000, color="#D97706", linestyle=":", linewidth=1.4, label=f"Batas Bawah (${l_bound/1000:.0f}k)")
    for b_rect in bars:
        h = b_rect.get_height()
        ax.annotate(f"${h:.1f}k", (b_rect.get_x() + b_rect.get_width() / 2, h),
                    xytext=(0, 3), textcoords="offset points", ha="center", fontsize=9, fontweight="bold", color="#1E3A8A")
    ax.set_xticks(pos)
    ax.set_xticklabels(CHANNELS, fontsize=9.5)
    ax.set_ylabel("Alokasi (Ribu USD)")
    ax.set_ylim(0, max(u_bound, np.max(x_base)) / 1000 * 1.18)
    ax.set_title(f"Alokasi Anggaran: Baseline vs Optimal (+{gain_pct:.2f}% Konversi)", fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8.5, loc="upper right")
    fig_alloc.tight_layout()

    # Plot 2: Konvergensi Two-Phase Simplex
    fig_conv, ax = plt.subplots(figsize=(9.5, 4.4))
    p1 = hist_df[hist_df["Fase"].str.startswith("Fase I")]
    p2 = hist_df[hist_df["Fase"].str.startswith("Fase II")]
    ax.plot(p1["Iterasi"], p1["Z_Konversi"], "o--", color="#64748B", linewidth=2, label="Fase I (Kelayakan)")
    ax.plot(p2["Iterasi"], p2["Z_Konversi"], "s-", color="#059669", linewidth=2.3, label="Fase II (Optimalitas)")
    ax.axhline(z_base, color="#94A3B8", linestyle=":", linewidth=1.3, label=f"Baseline ({z_base:.2f})")
    ax.axhline(z_opt, color="#1D4ED8", linestyle="--", linewidth=1.2, label=f"Optimal Z* ({z_opt:.2f})")
    if len(p2) > 0:
        ax.axvline(int(p2["Iterasi"].iloc[0]), color="#F59E0B", linestyle="-.", linewidth=1.2)
    ax.set_xlabel("Iterasi Simpleks")
    ax.set_ylabel("Nilai Objektif Z (Konversi)")
    ax.set_title("Lintasan Konvergensi Algoritma Two-Phase Simplex", fontweight="bold")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8.5, loc="lower right")
    fig_conv.tight_layout()

    # Plot 3: Front Pareto (Konversi vs Impresi via epsilon-constraint)
    pareto_df = compute_pareto_front(r_vec, V_BASE, b_total, l_bound, u_bound)
    fig_pareto, ax = plt.subplots(figsize=(9.5, 4.4))
    if not pareto_df.empty:
        ax.plot(pareto_df["Impresi"], pareto_df["Konversi"], "o-", color="#1D4ED8", linewidth=2.2, markersize=4.5, label="Front Pareto (Efisien)")
    ax.scatter([v_opt], [z_opt], color="#059669", s=110, zorder=5, label=f"Solusi Aktif (V={v_opt:,.0f}, Z={z_opt:.2f})")
    ax.scatter([v_base], [z_base], color="#DC2626", marker="X", s=110, zorder=5, label="Baseline Merata (Terdominasi)")
    ax.axvline(v_min, color="#D97706", linestyle="--", linewidth=1.2, label=f"Target V_min ({v_min:,.0f})")
    ax.set_xlabel("Total Impresi (V)")
    ax.set_ylabel("Total Konversi (Z)")
    ax.set_title("Front Pareto: Trade-Off Maksimasi Konversi vs Impresi", fontweight="bold")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8.5)
    fig_pareto.tight_layout()

    # Plot 4: Sensitivitas Anggaran (-30% s.d. +30% dari B_total aktif)
    b_grid = np.linspace(0.70 * b_total, 1.30 * b_total, 61)
    z_curve, sp_curve = [], []
    for bv in b_grid:
        vm = (v_min_pct / 100.0) * float(V_BASE @ np.full(N_CH, bv / N_CH))
        Ab, bb, _, _ = build_lp_matrices(r_vec, V_BASE, bv, l_bound, u_bound, vm)
        rb = linprog(c=-r_vec, A_ub=Ab, b_ub=bb, bounds=(0, None), method="highs")
        z_curve.append(float(-rb.fun) if rb.success else np.nan)
        sp_curve.append(float(-rb.ineqlin.marginals[0]) * 1000.0 if rb.success else np.nan)

    fig_sens, ax1 = plt.subplots(figsize=(9.5, 4.4))
    ax1.plot(b_grid / 1000, z_curve, color="#1D4ED8", linewidth=2.3, label="Z* Optimal")
    ax1.scatter([b_total / 1000], [z_opt], color="#DC2626", s=80, zorder=5, label="Anggaran Aktif")
    ax1.set_xlabel("Total Anggaran (Ribu USD, ±30%)")
    ax1.set_ylabel("Konversi Optimal Z*", color="#1D4ED8")
    ax1.grid(alpha=0.3)
    ax2 = ax1.twinx()
    ax2.step(b_grid / 1000, sp_curve, where="post", color="#7C3AED", linestyle="-.", linewidth=1.8, label="Shadow Price (/$1k)")
    ax2.set_ylabel("Shadow Price (Konversi / $1,000)", color="#6D28D9")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="lower right", fontsize=8.5)
    ax1.set_title("Kurva Sensitivitas Total Anggaran & Pergeseran Shadow Price", fontweight="bold")
    fig_sens.tight_layout()

    # Tabel Sensitivitas Koefisien Objektif r_i
    tol = 1e-9
    nonbasic = [q for q in range(tab_opt.shape[1] - 1) if q not in basis_opt]
    obj_rows = []
    for j in range(N_CH):
        if j in basis_opt:
            row_k = basis_opt.index(j)
            dec_c = [obj_opt[q] / tab_opt[row_k, q] for q in nonbasic if tab_opt[row_k, q] > tol]
            inc_c = [-obj_opt[q] / tab_opt[row_k, q] for q in nonbasic if tab_opt[row_k, q] < -tol]
            a_dec = min(dec_c) if dec_c else np.inf
            a_inc = min(inc_c) if inc_c else np.inf
        else:
            a_dec, a_inc = np.inf, float(obj_opt[j])
        obj_rows.append({
            "Kanal": CHANNELS[j],
            "r_i_Aktif": round(float(r_vec[j]), 6),
            "Toleransi_Turun (%)": round((a_dec / r_vec[j]) * 100, 3) if np.isfinite(a_dec) else np.inf,
            "Toleransi_Naik (%)": round((a_inc / r_vec[j]) * 100, 3) if np.isfinite(a_inc) else np.inf,
        })
    obj_sens_df = pd.DataFrame(obj_rows)

    return summary_md, fig_alloc, primal_df, dual_df, fig_conv, hist_df, fig_pareto, fig_sens, obj_sens_df


def build_app():
    with gr.Blocks(title="Dasbor Optimasi Anggaran Pemasaran Digital") as demo:
        gr.Markdown(
            "# Dasbor Interaktif Optimasi Anggaran Pemasaran Digital\n"
            "Simulasi *live* **Two-Phase Simplex**, **Dualitas (*Shadow Price*)**, **Front Pareto**, dan **Analisis Sensitivitas**."
        )
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### Parameter Model")
                s_budget = gr.Slider(60_000, 150_000, value=100_000, step=5_000, label="Total Anggaran B_total (USD)")
                s_lower = gr.Slider(0, 15_000, value=5_000, step=1_000, label="Batas Bawah per Kanal L_i (USD)")
                s_upper = gr.Slider(20_000, 60_000, value=35_000, step=5_000, label="Batas Atas per Kanal U_i (USD)")
                s_vmin = gr.Slider(80.0, 100.2, value=95.0, step=0.5, label="Target Impresi Minimal (% Baseline)")
                s_fb = gr.Slider(-1.0, 1.0, value=0.0, step=0.05, label="Simulasi Perubahan r_i Facebook (%)")
                btn_reset = gr.Button("Reset ke Kondisi Default")

            with gr.Column(scale=3):
                out_summary = gr.Markdown()
                with gr.Tabs():
                    with gr.Tab("1. Alokasi & Shadow Price"):
                        out_alloc = gr.Plot(label="Komparasi Alokasi")
                        out_primal = gr.Dataframe(label="Tabel Solusi Primal", interactive=False)
                        out_dual = gr.Dataframe(label="Tabel Dual & Shadow Price", interactive=False)
                    with gr.Tab("2. Konvergensi Simpleks"):
                        out_conv = gr.Plot(label="Konvergensi Two-Phase Simplex")
                        out_hist = gr.Dataframe(label="Riwayat Iterasi", interactive=False)
                    with gr.Tab("3. Front Pareto"):
                        out_pareto = gr.Plot(label="Front Pareto (Konversi vs Impresi)")
                    with gr.Tab("4. Sensitivitas Live"):
                        out_sens = gr.Plot(label="Sensitivitas Total Anggaran")
                        out_obj_sens = gr.Dataframe(label="Toleransi Perubahan Koefisien r_i", interactive=False)

        inputs = [s_budget, s_lower, s_upper, s_vmin, s_fb]
        outputs = [out_summary, out_alloc, out_primal, out_dual, out_conv, out_hist, out_pareto, out_sens, out_obj_sens]

        for comp in inputs:
            comp.change(run_dashboard, inputs=inputs, outputs=outputs)

        btn_reset.click(lambda: (100_000, 5_000, 35_000, 95.0, 0.0), outputs=inputs)
        demo.load(run_dashboard, inputs=inputs, outputs=outputs)
    return demo


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--share", action="store_true", help="Buat tautan publik Gradio (cocok di Colab)")
    args = parser.parse_args()
    build_app().launch(share=args.share, theme=gr.themes.Soft())
