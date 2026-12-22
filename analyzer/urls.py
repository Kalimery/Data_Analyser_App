
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views as v


urlpatterns = [
    path("admin-dashboard/", v.admin_dashboard, name="admin_dashboard"),
    path("admin-dashboard/users/<int:pk>/toggle/", v.admin_toggle_user, name="admin_toggle_user"),
    path("", v.home, name="home"),

    path("api/quick/", v.quick_analyze, name="quick_analyze"),
    path("laboratoire/statistique/", v.statistics_lab, name="statistics_lab"),
    path("laboratoire/algebre-lineaire/", v.linear_algebra_lab, name="linear_algebra_lab"),

    path("combinatoire/", v.combinatoire, name="combinatoire"),
    path("combinatoire/pdf/<int:pk>/", v.combinatoire_pdf, name="combinatoire_pdf"),

    path("tendance/", v.tendance, name="tendance"),
    path("tendance/export/<int:pk>/<str:fmt>/", v.tendance_export, name="tendance_export"),

    path("pandas/", v.pandas_view, name="pandas"),
    path("seaborn/", v.seaborn_view, name="seaborn"),

    path("datasets/upload/", v.dataset_upload, name="dataset_upload"),
    path("datasets/<int:pk>/supprimer/", v.dataset_delete, name="dataset_delete"),

    path("historique/", v.history, name="history"),
    path("historique/<int:pk>/", v.analysis_detail, name="analysis_detail"),
    path("historique/<int:pk>/supprimer/", v.analysis_delete, name="analysis_delete"),

    path("profil/", v.profile, name="profile"),
    path("a-propos/", v.about, name="about"),
    path("inscription/", v.register, name="register"),

    # Login
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            redirect_authenticated_user=True
        ),
        name="login"
    ),

    # Logout
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    # Password reset
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="registration/password_reset_form.html",
            email_template_name="registration/password_reset_email.html",
            subject_template_name="registration/password_reset_subject.txt",
            success_url="/password-reset/done/"
        ),
        name="password_reset"
    ),

    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="registration/password_reset_done.html"
        ),
        name="password_reset_done"
    ),

    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="registration/password_reset_confirm.html"
        ),
        name="password_reset_confirm"
    ),

    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="registration/password_reset_complete.html"
        ),
        name="password_reset_complete"
    ),
]
