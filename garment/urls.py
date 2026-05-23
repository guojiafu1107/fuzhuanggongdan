from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.http import HttpResponse

# 新增：根路径重定向到仪表盘（老板看板）
def home(request):
    return redirect('production:dashboard')

urlpatterns = [
    path('', home),  # 根路径重定向到仪表盘
    path('admin/', admin.site.urls),
    path('production/', include('production.urls')),  # 添加 production 前缀
]