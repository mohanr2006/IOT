from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),
    path('api/telemetry/', views.TelemetryCreateView.as_view(), name='telemetry_create'),
    path('api/dashboard/', views.DashboardDataView.as_view(), name='dashboard_data'),
    path('api/alerts/', views.AlertListView.as_view(), name='alert_list'),
    path('api/export/', views.ExportCSVView.as_view(), name='export_csv'),
]
