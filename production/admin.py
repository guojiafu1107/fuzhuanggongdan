from django.contrib import admin
from .models import Worker, Order, Process, OrderProcess, Progress, Wage

@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = ["name"]  # 显示字段
    search_fields = ["name"]  # 支持搜索
    verbose_name = "工人"
    verbose_name_plural = "工人"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_no", "style", "quantity", "delivery_date", "progress_percent")


@admin.register(Process)
class ProcessAdmin(admin.ModelAdmin):
    list_display = ("code", "name")


@admin.register(OrderProcess)
class OrderProcessAdmin(admin.ModelAdmin):
    list_display = ("order", "process", "price")


@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):
    list_display = ("order_process", "worker", "qualified_qty", "defect_qty", "date")


@admin.register(Wage)
class WageAdmin(admin.ModelAdmin):
    list_display = ("worker", "month", "piece_wage", "bonus", "fine", "total")