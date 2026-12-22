"""Calculs pédagogiques de statistique inférentielle et d'algèbre linéaire."""
import math
import numpy as np


def _finite(x, label):
    try: v = float(x)
    except (TypeError, ValueError): raise ValueError(f"{label} doit être un nombre.")
    if not math.isfinite(v): raise ValueError(f"{label} doit être fini.")
    return v


def hypothesis_test(kind, values, mu0=0, alpha=.05, sigma=None):
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or len(x) < 2 or not np.isfinite(x).all():
        raise ValueError("Fournissez au moins deux observations numériques valides.")
    alpha = _finite(alpha, "Le seuil alpha")
    if not 0 < alpha < 1: raise ValueError("Le seuil alpha doit être compris entre 0 et 1.")
    mu0 = _finite(mu0, "La moyenne de référence")
    n, mean, sd = len(x), float(x.mean()), float(x.std(ddof=1))
    if sd == 0: raise ValueError("L'écart-type est nul : le test n'est pas défini.")
    if kind == 'z':
        if sigma is None: raise ValueError("Le test z nécessite l'écart-type de population sigma.")
        s = _finite(sigma, "Sigma")
        if s <= 0: raise ValueError("Sigma doit être positif.")
        stat = (mean-mu0)/(s/math.sqrt(n)); p = math.erfc(abs(stat)/math.sqrt(2)); crit = 1.959963984540054 if alpha == .05 else _normal_quantile(1-alpha/2)
        name = "Test z bilatéral"; df = None
    elif kind == 't':
        stat = (mean-mu0)/(sd/math.sqrt(n)); df=n-1
        try:
            from scipy.stats import t
            p=float(2*t.sf(abs(stat),df)); crit=float(t.ppf(1-alpha/2,df))
        except ImportError:
            crit=_normal_quantile(1-alpha/2); p=math.erfc(abs(stat)/math.sqrt(2))
        name="Test t de Student bilatéral"
    else: raise ValueError("Test inconnu : choisissez z ou t.")
    return {"test":name,"n":n,"mean":mean,"std":sd,"reference":mu0,"statistic":stat,"p_value":p,"alpha":alpha,"critical_value":crit,"df":df,"reject":p<alpha,"decision":"Rejet de H₀" if p<alpha else "On ne rejette pas H₀","hypotheses":"H₀ : μ = μ₀ ; H₁ : μ ≠ μ₀","method_note":"Test bilatéral. Le test t suppose des observations indépendantes et une population approximativement normale (surtout pour petit n). Le test z suppose sigma connu."}



def confidence_interval(values, alpha=.05, sigma=None):
    x=np.asarray(values,dtype=float)
    if x.ndim!=1 or len(x)<2 or not np.isfinite(x).all(): raise ValueError("Fournissez au moins deux observations numériques valides.")
    alpha=_finite(alpha,"Le seuil alpha")
    if not 0<alpha<1: raise ValueError("Le seuil alpha doit être compris entre 0 et 1.")
    n=len(x); mean=float(x.mean()); sd=float(x.std(ddof=1)); df=n-1
    if sigma is not None:
        s=_finite(sigma,"Sigma")
        if s<=0: raise ValueError("Sigma doit être positif.")
        try:
            from scipy.stats import norm
            critical=float(norm.ppf(1-alpha/2))
        except ImportError: critical=_normal_quantile(1-alpha/2)
        method="z (sigma connu)"; se=s/math.sqrt(n)
    else:
        try:
            from scipy.stats import t
            critical=float(t.ppf(1-alpha/2,df))
        except ImportError: critical=_normal_quantile(1-alpha/2)
        method="t de Student (sigma inconnu)"; se=sd/math.sqrt(n)
    margin=critical*se
    return {"method":method,"n":n,"mean":mean,"confidence":1-alpha,"critical_value":critical,"standard_error":se,"margin":margin,"lower":mean-margin,"upper":mean+margin,"df":df if sigma is None else None}


def chi_square_independence(observed, alpha=.05):
    try: table=np.asarray(observed,dtype=float)
    except (TypeError,ValueError): raise ValueError("Le tableau doit contenir des effectifs numériques.")
    if table.ndim!=2 or min(table.shape)<2 or not np.isfinite(table).all() or (table<0).any(): raise ValueError("Le tableau doit avoir au moins 2 lignes et 2 colonnes, avec des effectifs positifs ou nuls.")
    if (table.sum(axis=0)==0).any() or (table.sum(axis=1)==0).any(): raise ValueError("Aucune ligne ou colonne ne peut avoir un total nul.")
    alpha=_finite(alpha,"Le seuil alpha")
    if not 0<alpha<1: raise ValueError("Le seuil alpha doit être compris entre 0 et 1.")
    expected=np.outer(table.sum(axis=1),table.sum(axis=0))/table.sum()
    if (expected<5).any(): raise ValueError("Condition du cours non respectée : tous les effectifs théoriques doivent être au moins égaux à 5.")
    statistic=float(((table-expected)**2/expected).sum()); df=int((table.shape[0]-1)*(table.shape[1]-1))
    try:
        from scipy.stats import chi2
        p=float(chi2.sf(statistic,df)); critical=float(chi2.ppf(1-alpha,df))
    except ImportError: raise ValueError("SciPy est requis pour calculer la p-value et la valeur critique du test khi-deux.")
    return {"test":"Test du χ² d'indépendance","statistic":statistic,"df":df,"p_value":p,"critical_value":critical,"alpha":alpha,"expected":expected.tolist(),"reject":p<=alpha,"decision":"Rejet de H₀ : les variables sont liées" if p<=alpha else "On ne rejette pas H₀ : aucune preuve suffisante de lien","hypotheses":"H₀ : les variables sont indépendantes ; H₁ : elles sont liées","method_note":"Test du χ² d'indépendance ; condition vérifiée : tous les effectifs théoriques sont ≥ 5."}

def _normal_quantile(p):
    # Acklam approximation
    a=[-3.969683028665376e+01,2.209460984245205e+02,-2.759285104469687e+02,1.383577518672690e+02,-3.066479806614716e+01,2.506628277459239e+00]
    b=[-5.447609879822406e+01,1.615858368580409e+02,-1.556989798598866e+02,6.680131188771972e+01,-1.328068155288572e+01]
    c=[-7.784894002430293e-03,-3.223964580411365e-01,-2.400758277161838e+00,-2.549732539343734e+00,4.374664141464968e+00,2.938163982698783e+00]
    d=[7.784695709041462e-03,3.224671290700398e-01,2.445134137142996e+00,3.754408661907416e+00]
    if not 0<p<1: raise ValueError("Probabilité hors limites.")
    if p<.02425:
        q=math.sqrt(-2*math.log(p)); return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p>1-.02425: return -_normal_quantile(1-p)
    q=p-.5; r=q*q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def matrix_operation(matrix, operation, vector=None):
    try: A=np.asarray(matrix,dtype=float)
    except (TypeError,ValueError): raise ValueError("La matrice doit contenir uniquement des nombres.")
    if A.ndim!=2 or not A.size or not np.isfinite(A).all(): raise ValueError("Matrice invalide.")
    if operation in ('det','inverse','eigen') and A.shape[0]!=A.shape[1]: raise ValueError("Cette opération nécessite une matrice carrée.")
    if operation=='transpose': out=A.T; label="Transposée"
    elif operation=='det': out=np.linalg.det(A); label="Déterminant"
    elif operation=='inverse':
        if abs(np.linalg.det(A))<1e-12: raise ValueError("Matrice singulière : inverse impossible.")
        out=np.linalg.inv(A); label="Matrice inverse"
    elif operation=='eigen':
        vals, vecs=np.linalg.eig(A); out={"eigenvalues":vals.real.tolist(),"eigenvectors":vecs.real.tolist()}; label="Valeurs propres et vecteurs propres"
    elif operation=='rref':
        M=A.copy(); rows,cols=M.shape; lead=0
        for r in range(rows):
            if lead>=cols: break
            i=r
            while abs(M[i,lead])<1e-10:
                i+=1
                if i==rows: i=r; lead+=1
                if lead==cols: break
            if lead==cols: break
            M[[i,r]]=M[[r,i]]; M[r]=M[r]/M[r,lead]
            for j in range(rows):
                if j!=r: M[j]-=M[j,lead]*M[r]
            lead+=1
        out=np.round(M,10); label="Forme échelonnée réduite (Gauss-Jordan)"
    elif operation=='multiply':
        if vector is None: raise ValueError("Saisissez la deuxième matrice sous forme de vecteur de lignes séparées par ;.")
        B=np.asarray(vector,dtype=float)
        if B.ndim!=2 or A.shape[1]!=B.shape[0]: raise ValueError("Dimensions incompatibles pour le produit matriciel.")
        out=A@B; label="Produit matriciel"
    elif operation=='dot':
        if vector is None: raise ValueError("Saisissez un vecteur.")
        v=np.asarray(vector,dtype=float)
        if v.ndim!=1 or len(v)!=A.shape[1]: raise ValueError("Le vecteur doit avoir autant d'éléments que la matrice de colonnes.")
        out=A@v; label="Produit matrice-vecteur"
    else: raise ValueError("Opération non reconnue.")
    if isinstance(out,np.ndarray): out=out.tolist()
    elif isinstance(out,np.generic): out=float(out)
    return {"label":label,"result":out,"shape":list(A.shape)}
