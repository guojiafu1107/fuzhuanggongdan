from django.urls import path
from . import views

app_name = 'production'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('export-wage-excel/<str:month>/', views.export_wage_excel_view, name='export_wage_excel'),
    path('export-wage-excel/', views.export_wage_excel_view, name='export_all_wages_excel'),  # 导出所有工资
    path('generate-qrcode/', views.generate_qr_code, name='generate_qr_code'),  # 生成报工二维码
    path('report-progress/', views.report_progress_page, name='report_progress_page'),  # 报工页面
    path('submit-report-progress/', views.submit_report_progress, name='submit_report_progress'),  # 提交报工信息
    path('get-processes-for-order/', views.get_processes_for_order, name='get_processes_for_order'),  # 获取订单工序
]