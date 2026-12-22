import io
from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import utils
from .forms import ProfileForm, PwdForm, RegisterForm
from .models import Analysis, Dataset
from django.contrib.auth import get_user_model


# ---------- Helpers ----------
def save_dataset(user, f):
    utils.validate_upload(f)
    ds = Dataset.objects.create(user=user, name=f.name, file=f)
    try:
        df = utils.read_df(ds.file.path)
        if df.shape[0] == 0 or df.shape[1] == 0:
            raise ValueError
    except Exception:
        ds.file.delete(save=False)
        ds.delete()
        raise ValueError("Impossible de lire ce fichier : vérifiez son contenu et son format.")
    ds.n_rows, ds.n_cols = df.shape
    ds.save()
    return ds


def log(user, name, kind, params, result, dataset=None):
    return Analysis.objects.create(user=user, name=name[:250], kind=kind, params=params, result=result, dataset=dataset)


def get_kpis(user):
    qs = Analysis.objects.filter(user=user)
    last = qs.first()
    return {"total": qs.count(), "datasets": Dataset.objects.filter(user=user).count(),
            "today": qs.filter(created_at__date=timezone.localdate()).count(), "last": last.name if last else "—"}


def selected_dataset(request):
    pk = request.POST.get("dataset") or request.GET.get("dataset")
    if pk and str(pk).isdigit():
        return Dataset.objects.filter(pk=pk, user=request.user).first()
    return None


def load_df(ds, ctx):
    try:
        return utils.read_df(ds.file.path)
    except Exception:
        ctx["error"] = "Le fichier sélectionné est illisible."
        return None


def safe_next(request, default):
    nxt = request.POST.get("next", "")
    return nxt if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}) else reverse(default)


# ---------- Authentification / profil ----------
def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "registration/register.html", {"form": form})


@login_required
def profile(request):
    pform, wform = ProfileForm(instance=request.user), PwdForm(request.user)
    if request.method == "POST":
        if "save_profile" in request.POST:
            pform = ProfileForm(request.POST, instance=request.user)
            if pform.is_valid():
                pform.save(); messages.success(request, "Profil mis à jour."); return redirect("profile")
        else:
            wform = PwdForm(request.user, request.POST)
            if wform.is_valid():
                update_session_auth_hash(request, wform.save())
                messages.success(request, "Mot de passe modifié."); return redirect("profile")
    return render(request, "profile.html", {"pform": pform, "wform": wform, "kpis": get_kpis(request.user)})


@login_required
def about(request):
    return render(request, "about.html")


# ---------- Accueil ----------
@login_required
def home(request):
    if request.user.is_staff:
        return redirect("admin_dashboard")
    qs = Analysis.objects.filter(user=request.user)
    trend = next((a for a in qs[:30] if a.result.get("trend")), None)
    return render(request, "home.html", {
        "kpis": get_kpis(request.user), "recent": qs[:5], "latest": qs.first(),
        "latest_trend": trend.result["trend"] if trend else None})


@login_required
@require_POST
def quick_analyze(request):
    n_raw, f = request.POST.get("n", "").strip(), request.FILES.get("file")
    if not n_raw and not f:
        return JsonResponse({"error": "Saisissez un nombre ou choisissez un fichier Excel / CSV."}, status=400)
    lines, result, params, parts, ds = [], {}, {}, [], None
    try:
        if n_raw:
            n = utils.parse_int(n_raw, "Le nombre")
            fa = utils.combinatoire("factorielle", n)
            lines += ["# Analyse combinatoire", f"Factorielle ({n}!) : {fa['result_display']}"]
            if n >= 2:
                a, c = utils.combinatoire("arrangement", n, 2), utils.combinatoire("combinaison", n, 2)
                lines += [f"Nombre de permutations / arrangements (n={n}, r=2) : {a['result_display']}",
                          f"Nombre de combinaisons (n={n}, r=2) : {c['result_display']}"]
            params["n"] = n; parts.append(f"n={n}")
        if f:
            ds = save_dataset(request.user, f)
            df = utils.read_df(ds.file.path)
            if lines:
                lines.append("")
            lines.append(f"# Fichier : {ds.name} ({ds.n_rows} lignes × {ds.n_cols} colonnes)")
            nums = list(df.select_dtypes("number").columns)
            if nums:
                res = utils.run_trend(df, None, nums[0], 3, "lineaire")
                lines += [f"Colonne analysée : {nums[0]}", f"Tendance détectée : {res['trend_label']}",
                          f"Prévision (extrapolation) : {res['rows'][0]['value']}"]
                result["trend"], result["chart"] = res, utils.fig_b64(utils.trend_figure(res))
            else:
                lines.append("Aucune colonne numérique : tendance non calculée.")
            result["table"] = utils.html_table(df.head(10))
            params["fichier"] = ds.name; parts.append(ds.name)
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)
    result["output"] = "\n".join(lines)
    a = log(request.user, "Analyse rapide : " + " + ".join(parts), "rapide", params, result, ds)
    return JsonResponse({
        "output": result["output"], "chart": result.get("chart"), "table": result.get("table"),
        "trend": result.get("trend"), "kpis": get_kpis(request.user),
        "row": {"name": a.name, "kind": a.get_kind_display(), "status": a.status,
                "date": timezone.localtime(a.created_at).strftime("%d/%m/%Y %H:%M"),
                "url": reverse("analysis_detail", args=[a.pk])}})


# ---------- Datasets ----------
@login_required
@require_POST
def dataset_upload(request):
    nxt = safe_next(request, "pandas")
    try:
        f = request.FILES.get("file")
        if not f:
            raise ValueError("Choisissez un fichier à importer.")
        ds = save_dataset(request.user, f)
        messages.success(request, f"« {ds.name} » importé ({ds.n_rows} lignes × {ds.n_cols} colonnes).")
        return redirect(f"{nxt.split('?')[0]}?dataset={ds.pk}")
    except ValueError as e:
        messages.error(request, str(e))
        return redirect(nxt)


@login_required
@require_POST
def dataset_delete(request, pk):
    ds = get_object_or_404(Dataset, pk=pk, user=request.user)
    ds.file.delete(save=False); ds.delete()
    messages.success(request, "Fichier supprimé.")
    return redirect(safe_next(request, "pandas"))


# ---------- Analyse combinatoire ----------
@login_required
def combinatoire(request):
    ctx = {"kinds": utils.KINDS, "explain": utils.EXPLAIN, "form": {"kind": "combinaison", "n": "", "r": ""}}
    if request.method == "POST":
        form = {k: request.POST.get(k, "").strip() for k in ("kind", "n", "r")}
        ctx["form"] = form
        try:
            res = utils.combinatoire(form["kind"], form["n"], form["r"])
            out = utils.comb_text(res)
            ctx["res"] = res
            ctx["analysis"] = log(request.user, res["short"], "combinatoire", {k: v for k, v in form.items() if v},
                                  {"output": out, "data": res})
        except ValueError as e:
            ctx["error"] = str(e)
    ctx["recent"] = Analysis.objects.filter(user=request.user, kind="combinatoire")[:6]
    return render(request, "combinatoire.html", ctx)


@login_required
def combinatoire_pdf(request, pk):
    a = get_object_or_404(Analysis, pk=pk, user=request.user, kind="combinatoire")
    pdf = utils.pdf_bytes("AI Data Analyzer – Analyse combinatoire", a.result["output"].split("\n"))
    r = HttpResponse(pdf, content_type="application/pdf")
    r["Content-Disposition"] = 'attachment; filename="analyse_combinatoire.pdf"'
    return r


# ---------- Tendance & extrapolation ----------
@login_required
def tendance(request):
    ds = selected_dataset(request)
    ctx = {"datasets": Dataset.objects.filter(user=request.user), "ds": ds,
           "form": {"xcol": "", "ycol": "", "horizon": "5", "method": "lineaire"}}
    if ds:
        df = load_df(ds, ctx)
        if df is not None:
            ctx.update(columns=list(df.columns), numeric=list(df.select_dtypes("number").columns),
                       preview=utils.html_table(df.head(8)))
            if request.method == "POST" and request.POST.get("action") == "run":
                form = {k: request.POST.get(k, "").strip() for k in ("xcol", "ycol", "horizon", "method")}
                ctx["form"] = form
                try:
                    res = utils.run_trend(df, form["xcol"], form["ycol"], form["horizon"], form["method"])
                    ctx["res"] = res
                    ctx["analysis"] = log(request.user, f"Tendance de {form['ycol']} ({ds.name})", "tendance",
                                          form, {"output": res["output"], "trend": res}, ds)
                except ValueError as e:
                    ctx["error"] = str(e)
    return render(request, "tendance.html", ctx)


@login_required
def tendance_export(request, pk, fmt):
    a = get_object_or_404(Analysis, pk=pk, user=request.user)
    res = a.result.get("trend")
    if not res:
        return HttpResponse(status=404)
    if fmt == "csv":
        r = HttpResponse(utils.trend_frame(res).to_csv(index=False).encode("utf-8-sig"), content_type="text/csv")
    elif fmt == "xlsx":
        buf = io.BytesIO(); utils.trend_frame(res).to_excel(buf, index=False)
        r = HttpResponse(buf.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    elif fmt == "png":
        r = HttpResponse(utils.fig_png(utils.trend_figure(res)), content_type="image/png")
    elif fmt == "pdf":
        lines = ["Paramètres", *[f"- {k} : {v}" for k, v in a.params.items()], "", "Résultats", *res["output"].split("\n"),
                 "", res["explanation"], "", "Statistiques", *[f"- {k} : {v}" for k, v in res["stats"].items()],
                 "", "Évaluation", *[f"- {k} : {v}" for k, v in res["metrics"].items()],
                 "", "Valeurs prédites", *[f"- {x['label']} : {x['value']}" for x in res["rows"]]]
        r = HttpResponse(utils.pdf_bytes("AI Data Analyzer – Rapport de tendance", lines, [utils.trend_figure(res)]),
                         content_type="application/pdf")
    else:
        return HttpResponse(status=404)
    r["Content-Disposition"] = f'attachment; filename="tendance_{pk}.{fmt}"'
    return r


# ---------- Pandas ----------
OPS = {"head": "head() – premières lignes", "tail": "tail() – dernières lignes", "shape": "shape – dimensions",
       "columns": "columns – noms des colonnes", "dtypes": "dtypes – types", "info": "info()",
       "describe": "describe() – statistiques", "nulls": "Valeurs manquantes", "duplicates": "Doublons",
       "clean": "Nettoyage (dropna + drop_duplicates)", "sort": "Tri (sort_values)"}


def pandas_op(df, op, n, col, asc):
    h = utils.html_table
    if op == "head": return None, h(df.head(n))
    if op == "tail": return None, h(df.tail(n))
    if op == "shape": return f"shape : {df.shape}\nLignes : {df.shape[0]}\nColonnes : {df.shape[1]}", None
    if op == "columns": return "columns :\n" + "\n".join(f"- {c}" for c in df.columns), None
    if op == "dtypes": return None, h(df.dtypes.astype(str).to_frame("dtype"))
    if op == "info":
        buf = io.StringIO(); df.info(buf=buf); return buf.getvalue(), None
    if op == "describe": return None, h(df.describe(include="all").T.round(3))
    if op == "nulls": return None, h(df.isna().sum().to_frame("valeurs manquantes"))
    if op == "duplicates":
        d = df[df.duplicated(keep=False)]
        return f"Lignes en double : {int(df.duplicated().sum())}", (h(d.head(100)) if len(d) else None)
    if op == "clean":
        c = df.drop_duplicates().dropna()
        return (f"Avant : {df.shape[0]} lignes × {df.shape[1]} colonnes\n"
                f"Après dropna() + drop_duplicates() : {c.shape[0]} lignes × {c.shape[1]} colonnes"), h(c.head(n))
    if op == "sort":
        if col not in df.columns:
            raise ValueError("Choisissez la colonne à trier.")
        return None, h(df.sort_values(col, ascending=asc).head(n))
    raise ValueError("Choisissez une opération.")


@login_required
def pandas_view(request):
    ds = selected_dataset(request)
    ctx = {"datasets": Dataset.objects.filter(user=request.user), "ds": ds, "ops": OPS,
           "form": {"op": "head", "n": "5", "col": "", "asc": "1"}}
    if ds:
        df = load_df(ds, ctx)
        if df is not None:
            ctx["columns"] = list(df.columns)
            if request.method == "POST" and request.POST.get("action") == "run":
                form = {k: request.POST.get(k, "").strip() for k in ("op", "n", "col", "asc")}
                ctx["form"] = form
                try:
                    n = utils.parse_int(form["n"] or 5, "Le nombre de lignes")
                    if not 1 <= n <= 500:
                        raise ValueError("Le nombre de lignes doit être compris entre 1 et 500.")
                    text, table = pandas_op(df, form["op"], n, form["col"], form["asc"] == "1")
                    ctx.update(text=text, table=table)
                    log(request.user, f"Pandas {form['op']} – {ds.name}", "pandas", form,
                        {"output": text or "", "table": table}, ds)
                except ValueError as e:
                    ctx["error"] = str(e)
    return render(request, "pandas.html", ctx)


# ---------- Seaborn ----------
@login_required
def seaborn_view(request):
    ds = selected_dataset(request)
    ctx = {"datasets": Dataset.objects.filter(user=request.user), "ds": ds, "kinds": utils.SNS_KINDS,
           "form": {"kind": "hist", "x": "", "y": "", "hue": ""}}
    if ds:
        df = load_df(ds, ctx)
        if df is not None:
            ctx["columns"] = list(df.columns)
            if request.method == "POST" and request.POST.get("action") == "run":
                form = {k: request.POST.get(k, "").strip() for k in ("kind", "x", "y", "hue")}
                ctx["form"] = form
                try:
                    img = utils.seaborn_plot(df, form["kind"], form["x"], form["y"], form["hue"])
                    ctx["chart"] = img
                    log(request.user, f"Seaborn {utils.SNS_KINDS[form['kind']]} – {ds.name}", "seaborn", form,
                        {"output": f"Graphique : {utils.SNS_KINDS[form['kind']]}", "chart": img}, ds)
                except ValueError as e:
                    ctx["error"] = str(e)
                except Exception as e:
                    ctx["error"] = f"Ce graphique est impossible avec ces colonnes ({type(e).__name__})."
    return render(request, "seaborn.html", ctx)


# ---------- Historique ----------
@login_required
def history(request):
    qs = Analysis.objects.filter(user=request.user)
    kind = request.GET.get("kind", "")
    if kind in dict(Analysis.KINDS):
        qs = qs.filter(kind=kind)
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    return render(request, "history.html", {"page": page, "kind": kind, "kinds": Analysis.KINDS})


@login_required
def analysis_detail(request, pk):
    a = get_object_or_404(Analysis, pk=pk, user=request.user)
    return render(request, "analysis_detail.html", {"a": a, "res": a.result.get("trend"), "analysis": a})


@login_required
@require_POST
def analysis_delete(request, pk):
    get_object_or_404(Analysis, pk=pk, user=request.user).delete()
    messages.success(request, "Analyse supprimée.")
    return redirect("history")

# ---------- Laboratoires académiques ----------
@login_required
def statistics_lab(request):
    from .academic import hypothesis_test
    ctx = {"form": {"kind":"t", "values":"", "mu0":"0", "alpha":"0.05", "sigma":""}}
    if request.method == "POST":
        ctx["form"] = {k: request.POST.get(k, "").strip() for k in ("kind", "values", "mu0", "alpha", "sigma")}
        try:
            values = [float(v.strip()) for v in ctx["form"]["values"].replace(";", ",").replace("\n", ",").split(",") if v.strip()]
            from .academic import confidence_interval
            res = hypothesis_test(ctx["form"]["kind"], values, ctx["form"]["mu0"] or 0, ctx["form"]["alpha"] or .05, ctx["form"]["sigma"] or None)
            res["interval"] = confidence_interval(values, ctx["form"]["alpha"] or .05, ctx["form"]["sigma"] or None)
            ctx["res"] = res
            log(request.user, res["test"], "statistique", ctx["form"], {"output":res["decision"], "statistics":res})
        except (ValueError, OverflowError) as e: ctx["error"] = str(e)
    return render(request, "statistics_lab.html", ctx)


@login_required
def linear_algebra_lab(request):
    from .academic import matrix_operation
    ctx = {"form":{"matrix":"1, 2; 3, 4", "operation":"det", "vector":""}}
    if request.method == "POST":
        ctx["form"] = {k:request.POST.get(k, "").strip() for k in ("matrix", "operation", "vector")}
        try:
            rows = [[float(v.strip()) for v in line.split(",")] for line in ctx["form"]["matrix"].split(";") if line.strip()]
            if not rows or any(len(r)!=len(rows[0]) for r in rows): raise ValueError("Les lignes de la matrice doivent avoir la même longueur.")
            vector = [float(v.strip()) for v in ctx["form"]["vector"].split(",")] if ctx["form"]["vector"] else None
            res = matrix_operation(rows, ctx["form"]["operation"], vector)
            ctx["res"] = res
            log(request.user, res["label"], "algebre", ctx["form"], {"output":res["label"], "algebra":res})
        except (ValueError, OverflowError) as e: ctx["error"] = str(e)
    return render(request, "linear_algebra_lab.html", ctx)


# ---------- Tableau de bord administrateur (rôle Admin uniquement) ----------
def is_admin_user(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_admin_user, login_url="login")
def admin_dashboard(request):
    User = get_user_model()
    users = User.objects.order_by("-date_joined")
    datasets = Dataset.objects.select_related("user").order_by("-created_at")[:10]
    recent_analyses = Analysis.objects.select_related("user").order_by("-created_at")[:10]
    context = {
        "users": users[:12],
        "user_count": User.objects.count(),
        "active_user_count": User.objects.filter(is_active=True).count(),
        "dataset_count": Dataset.objects.count(),
        "analysis_count": Analysis.objects.count(),
        "datasets": datasets,
        "recent_analyses": recent_analyses,
    }
    return render(request, "admin/dashboard.html", context)


@user_passes_test(is_admin_user, login_url="login")
@require_POST
def admin_toggle_user(request, pk):
    User = get_user_model()
    target = get_object_or_404(User, pk=pk)
    if target.pk == request.user.pk or target.is_superuser:
        messages.error(request, "Cette action n'est pas autorisée pour ce compte.")
    else:
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        messages.success(request, "Compte utilisateur activé." if target.is_active else "Compte utilisateur désactivé.")
    return redirect("admin_dashboard")
