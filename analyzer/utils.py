import base64, io, math, os, textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages

ALLOWED_EXT = {".csv", ".xlsx", ".xls"}
MAX_UPLOAD_MB = 10
MAX_N = 1000  # 1000! ≈ 2568 chiffres : reste exact et affichable


# ---------- Fichiers ----------
def validate_upload(f):
    if os.path.splitext(f.name)[1].lower() not in ALLOWED_EXT:
        raise ValueError("Format non supporté : utilisez un fichier .csv, .xlsx ou .xls.")
    if f.size == 0:
        raise ValueError("Le fichier est vide.")
    if f.size > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"Fichier trop volumineux (maximum {MAX_UPLOAD_MB} Mo).")


def read_df(path):
    if os.path.splitext(path)[1].lower() == ".csv":
        try:
            return pd.read_csv(path, sep=None, engine="python")
        except UnicodeDecodeError:
            return pd.read_csv(path, sep=None, engine="python", encoding="latin-1")
    return pd.read_excel(path)


def html_table(df, max_rows=200):
    return df.to_html(classes="table table-sm table-striped table-hover", border=0, max_rows=max_rows)


# ---------- Analyse combinatoire ----------
KINDS = {"factorielle": "Factorielle", "permutation": "Permutation",
         "arrangement": "Arrangement", "combinaison": "Combinaison"}
EXPLAIN = {
    "factorielle": ("n!", "La factorielle de n est le produit de tous les entiers de 1 à n. Par convention 0! = 1."),
    "permutation": ("P(n) = n!", "Nombre de façons d'ordonner n éléments distincts : n choix pour la 1re place, n−1 pour la 2e, etc."),
    "arrangement": ("A(n,r) = n! / (n−r)!", "Nombre de façons de choisir r éléments parmi n en tenant compte de l'ordre."),
    "combinaison": ("C(n,r) = n! / (r!(n−r)!)", "Nombre de façons de choisir r éléments parmi n sans tenir compte de l'ordre : on divise l'arrangement par r! ."),
}


def parse_int(v, label):
    try:
        s = str(v).strip()
        if s == "":
            raise ValueError
        x = float(s)
        if x != int(x):
            raise ValueError
        n = int(x)
    except (ValueError, OverflowError):
        raise ValueError(f"{label} doit être un nombre entier.")
    if n < 0:
        raise ValueError(f"{label} doit être positif ou nul.")
    return n


def fmt_big(v):
    s = str(v)
    return s if len(s) <= 30 else f"{s[0]},{s[1:8]} × 10^{len(s) - 1} ({len(s)} chiffres)"


def _expr(n):
    if n < 2:
        return "1"
    return " × ".join(str(i) for i in range(n, 0, -1)) if n <= 10 else f"{n} × {n - 1} × … × 2 × 1"


def combinatoire(kind, n, r=None):
    if kind not in KINDS:
        raise ValueError("Choisissez un type de calcul.")
    n = parse_int(n, "n")
    if n > MAX_N:
        raise ValueError(f"n est trop grand (maximum {MAX_N} pour garantir un calcul exact).")
    fa = math.factorial
    r_val = None
    if kind == "factorielle":
        steps, res = [f"{n}! = {_expr(n)}"], fa(n)
    elif kind == "permutation":
        steps, res = [f"P({n}) = {n}!", f"P({n}) = {_expr(n)}"], fa(n)
    else:
        if r in (None, ""):
            raise ValueError("r est obligatoire pour ce type de calcul.")
        r_val = parse_int(r, "r")
        if r_val > n:
            raise ValueError(f"r doit être compris entre 0 et n (0 ≤ r ≤ {n}).")
        if kind == "arrangement":
            steps = [f"A({n},{r_val}) = {n}! / ({n}−{r_val})!",
                     f"A({n},{r_val}) = {fmt_big(fa(n))} / {fmt_big(fa(n - r_val))}"]
            res = math.perm(n, r_val)
        else:
            steps = [f"C({n},{r_val}) = {n}! / ({r_val}! × ({n}−{r_val})!)",
                     f"C({n},{r_val}) = {fmt_big(fa(n))} / ({fmt_big(fa(r_val))} × {fmt_big(fa(n - r_val))})"]
            res = math.comb(n, r_val)
    steps.append(f"Résultat = {fmt_big(res)}")
    sym = {"factorielle": f"{n}!", "permutation": f"P({n})",
           "arrangement": f"A({n},{r_val})", "combinaison": f"C({n},{r_val})"}[kind]
    return {"kind": kind, "label": KINDS[kind], "n": n, "r": r_val, "formula": EXPLAIN[kind][0],
            "steps": steps, "result": str(res), "result_display": fmt_big(res),
            "short": f"{sym} = {fmt_big(res)}"}


def comb_text(res):
    lines = [f"Type de calcul : {res['label']}", f"n = {res['n']}"]
    if res["r"] is not None:
        lines.append(f"r = {res['r']}")
    return "\n".join(lines + [f"Formule : {res['formula']}", ""] + res["steps"])


# ---------- Tendance & extrapolation ----------
def _L(a):
    return [None if (v is None or (isinstance(v, float) and math.isnan(v))) else round(float(v), 6) for v in a]


def run_trend(df, xcol, ycol, horizon, method):
    if ycol not in df.columns:
        raise ValueError("Choisissez la colonne des valeurs numériques.")
    d = pd.DataFrame({"y": pd.to_numeric(df[ycol], errors="coerce")})
    mode = "ordre"
    if xcol:
        if xcol not in df.columns:
            raise ValueError("Colonne de temps introuvable.")
        xs = df[xcol]
        if pd.api.types.is_numeric_dtype(xs):
            d["x"], mode = xs, "num"
        else:
            dt = pd.to_datetime(xs, errors="coerce")
            if dt.notna().all():
                d["x"], mode = dt, "date"
            else:
                d["x"], mode = xs.astype(str), "cat"
    d = d.dropna()
    if mode in ("num", "date"):
        d = d.sort_values("x")
    d = d.reset_index(drop=True)
    n = len(d)
    if n < 3:
        raise ValueError("Il faut au moins 3 observations numériques valides.")
    h = parse_int(horizon, "Le nombre de périodes")
    if not 1 <= h <= 50:
        raise ValueError("Le nombre de périodes à prévoir doit être compris entre 1 et 50.")
    t, y = np.arange(n, dtype=float), d["y"].to_numpy(float)
    tf = np.arange(n, n + h, dtype=float)

    if mode == "date":
        step = d["x"].diff().median()
        if pd.isna(step) or step <= pd.Timedelta(0):
            step = pd.Timedelta(days=1)
        labels = [x.strftime("%Y-%m-%d") for x in d["x"]]
        future = [(d["x"].iloc[-1] + step * (k + 1)).strftime("%Y-%m-%d") for k in range(h)]
    elif mode == "num":
        xv = d["x"].to_numpy(float)
        step = float(np.median(np.diff(xv))) or 1.0
        labels = [f"{v:g}" for v in xv]
        future = [f"{xv[-1] + step * (k + 1):g}" for k in range(h)]
    else:
        labels = d["x"].tolist() if mode == "cat" else [str(i + 1) for i in range(n)]
        future = [f"t+{k + 1}" for k in range(h)]

    if method == "lineaire":
        c = np.polyfit(t, y, 1)
        fitted, forecast, mname = np.polyval(c, t), np.polyval(c, tf), "Régression linéaire"
    elif method == "polynomiale":
        if n < 4:
            raise ValueError("La régression polynomiale (degré 2) demande au moins 4 observations.")
        c = np.polyfit(t, y, 2)
        fitted, forecast, mname = np.polyval(c, t), np.polyval(c, tf), "Régression polynomiale (degré 2)"
    elif method == "moyenne_mobile":
        w = min(3, n - 1)
        fitted = pd.Series(y).rolling(w).mean().to_numpy()
        hist, out = list(y), []
        for _ in range(h):
            out.append(float(np.mean(hist[-w:])))
            hist.append(out[-1])
        forecast, mname = np.array(out), f"Moyenne mobile (fenêtre {w})"
    else:
        raise ValueError("Choisissez une méthode d'extrapolation.")

    m = ~np.isnan(fitted)
    resid = y[m] - fitted[m]
    mse = float(np.mean(resid ** 2))
    ss_tot = float(np.sum((y[m] - y[m].mean()) ** 2))
    metrics = {"MAE": float(np.mean(np.abs(resid))), "MSE": mse, "RMSE": math.sqrt(mse),
               "R²": (1 - float(np.sum(resid ** 2)) / ss_tot) if ss_tot > 0 else None}

    c1 = np.polyfit(t, y, 1)
    slope = float(c1[0])
    trend = np.polyval(c1, np.concatenate([t, tf]))
    mean = float(np.mean(y))
    rel = slope * (n - 1) / (abs(mean) if mean else 1.0)
    label = "Augmentation" if rel > 0.05 else "Diminution" if rel < -0.05 else "Stabilité"
    corr = float(np.corrcoef(t, y)[0, 1]) if np.std(y) > 0 else None
    stats = {"Moyenne": mean, "Médiane": float(np.median(y)), "Minimum": float(y.min()),
             "Maximum": float(y.max()), "Variation absolue": float(y[-1] - y[0]),
             "Variation (%)": float((y[-1] - y[0]) / abs(y[0]) * 100) if y[0] != 0 else None,
             "Corrélation (temps/valeur)": corr, "Pente de la tendance": slope}
    expl = (f"La droite de tendance a une pente de {slope:.4g} par période. Sur {n} observations, "
            f"l'évolution estimée représente {rel * 100:.1f} % de la moyenne. Au-delà de ±5 %, "
            f"on conclut à une augmentation ou une diminution ; en deçà, à une stabilité.")
    res = {"method": mname, "x_label": xcol or "Ordre des observations", "y_label": ycol,
           "labels": labels, "future_labels": future, "values": _L(y), "fitted": _L(fitted),
           "forecast": _L(forecast), "trend": _L(trend), "stats": {k: _r(v) for k, v in stats.items()},
           "metrics": {k: _r(v) for k, v in metrics.items()}, "trend_label": label, "explanation": expl,
           "rows": [{"label": a, "value": round(float(b), 4)} for a, b in zip(future, forecast)]}
    res["output"] = "\n".join([
        f"# Tendance & extrapolation ({ycol})", f"Méthode : {mname}", f"Tendance détectée : {label}",
        f"Pente : {slope:.4g}", f"RMSE : {_r(metrics['RMSE'])} | R² : {_r(metrics['R²'])}",
        f"Prévision (période suivante) : {res['rows'][0]['value']}",
        "Les prévisions sont des estimations, pas des certitudes."])
    return res


def _r(v):
    return None if v is None else round(float(v), 4)


def trend_frame(res):
    n = len(res["values"])
    rows = [{"Période": l, "Type": "Observé", "Valeur réelle": v, "Valeur ajustée": f, "Tendance": tr}
            for l, v, f, tr in zip(res["labels"], res["values"], res["fitted"], res["trend"][:n])]
    rows += [{"Période": l, "Type": "Prévu", "Valeur réelle": None, "Valeur ajustée": v, "Tendance": tr}
             for l, v, tr in zip(res["future_labels"], res["forecast"], res["trend"][n:])]
    return pd.DataFrame(rows)


def trend_figure(res):
    n, h = len(res["values"]), len(res["forecast"])
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(range(n), res["values"], "o-", color="#2563eb", label="Valeurs réelles")
    ax.plot(range(n - 1, n + h), [res["values"][-1]] + res["forecast"], "s--", color="#f59e0b", label="Valeurs prédites")
    ax.plot(range(n + h), res["trend"], ":", color="#10b981", lw=2, label="Ligne de tendance")
    labels = res["labels"] + res["future_labels"]
    idx = list(range(0, n + h, max(1, (n + h) // 10)))
    ax.set_xticks(idx)
    ax.set_xticklabels([labels[i] for i in idx], rotation=45, ha="right")
    ax.set_title(f"Évolution de {res['y_label']}")
    ax.set_xlabel(res["x_label"]); ax.set_ylabel(res["y_label"])
    ax.grid(alpha=.3); ax.legend()
    fig.tight_layout()
    return fig


# ---------- Seaborn ----------
SNS_KINDS = {"hist": "Histogramme", "box": "Boîte à moustaches", "scatter": "Nuage de points",
             "line": "Courbe", "bar": "Barres (moyenne)", "count": "Comptage", "heatmap": "Heatmap des corrélations"}


def seaborn_plot(df, kind, x, y, hue):
    if kind not in SNS_KINDS:
        raise ValueError("Choisissez un type de graphique.")
    x, y, hue = x or None, y or None, hue or None
    for c in (x, y, hue):
        if c and c not in df.columns:
            raise ValueError(f"Colonne introuvable : {c}")
    need_x = kind in ("hist", "count", "scatter", "line", "bar")
    need_y = kind in ("scatter", "line", "bar")
    if need_x and not x:
        raise ValueError("Ce graphique nécessite la colonne X.")
    if need_y and not y:
        raise ValueError("Ce graphique nécessite la colonne Y.")
    if kind == "box" and not (x or y):
        raise ValueError("Choisissez au moins une colonne (X ou Y).")
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(8, 5))
    kw = dict(data=df, ax=ax)
    if kind == "hist":
        sns.histplot(x=x, hue=hue, kde=pd.api.types.is_numeric_dtype(df[x]), **kw)
    elif kind == "box":
        sns.boxplot(x=x, y=y, hue=hue, **kw)
    elif kind == "scatter":
        sns.scatterplot(x=x, y=y, hue=hue, **kw)
    elif kind == "line":
        sns.lineplot(x=x, y=y, hue=hue, **kw)
    elif kind == "bar":
        sns.barplot(x=x, y=y, hue=hue, **kw)
    elif kind == "count":
        sns.countplot(x=x, hue=hue, **kw)
    else:
        corr = df.select_dtypes("number").corr()
        if corr.shape[0] < 2:
            raise ValueError("Il faut au moins 2 colonnes numériques pour une heatmap.")
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="Blues", ax=ax)
    ax.set_title(SNS_KINDS[kind])
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    return fig_b64(fig)


# ---------- Sorties ----------
def fig_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def fig_png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def pdf_bytes(title, lines, figs=()):
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(0.08, 0.95, title, fontsize=16, weight="bold", va="top")
        y = 0.90
        for ln in lines:
            for part in (textwrap.wrap(ln, 95) or [""]):
                if y < 0.05:
                    pdf.savefig(fig); plt.close(fig)
                    fig = plt.figure(figsize=(8.27, 11.69)); y = 0.95
                fig.text(0.08, y, part, fontsize=9.5, va="top")
                y -= 0.022
        pdf.savefig(fig); plt.close(fig)
        for f in figs:
            pdf.savefig(f); plt.close(f)
    return buf.getvalue()
