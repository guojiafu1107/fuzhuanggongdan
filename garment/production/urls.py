from django.urls import path
from . import views

urlpatterns = [
    path('report-progress/', views.report_progress, name='report_progress_page'),
    # 其他路径...
]