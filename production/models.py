from django.db import models
from django.db.models import Sum, F

class Worker(models.Model):
    name = models.CharField("姓名", max_length=50)
    job_type = models.CharField("工种", max_length=50)
    phone = models.CharField("电话", max_length=20, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "工人"
        verbose_name_plural = "工人"


class Process(models.Model):
    name = models.CharField("工序名称", max_length=100)
    code = models.CharField("工序编码", max_length=20, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "流程"
        verbose_name_plural = "流程"


class Order(models.Model):
    order_no = models.CharField("订单号", max_length=50, unique=True)
    style = models.CharField("款式", max_length=100)
    quantity = models.IntegerField("数量")
    delivery_date = models.DateField("交货期")

    def progress_percent(self):
        done = self.orderprocess_set.aggregate(t=Sum("progress__qualified_qty"))["t"] or 0
        return round(done / self.quantity * 100, 1) if self.quantity else 0

    def __str__(self):
        return self.order_no

    class Meta:
        verbose_name = "订单"
        verbose_name_plural = "订单"


class OrderProcess(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name="订单")
    process = models.ForeignKey(Process, on_delete=models.CASCADE, verbose_name="工序")
    price = models.DecimalField("工价", max_digits=6, decimal_places=2)

    class Meta:
        unique_together = ("order", "process")
        verbose_name = "工序"
        verbose_name_plural = "工序"

    def __str__(self):
        return f"{self.order.order_no} - {self.process.name}"


class Progress(models.Model):
    order_process = models.ForeignKey(OrderProcess, on_delete=models.CASCADE, verbose_name="订单工序")
    worker = models.ForeignKey(Worker, on_delete=models.CASCADE, verbose_name="工人")
    qualified_qty = models.IntegerField("合格数")
    defect_qty = models.IntegerField("次品数", default=0)
    date = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = "进度"
        verbose_name_plural = "进度"

    def __str__(self):
        return f"{self.worker.name} - {self.order_process.order.order_no} - {self.order_process.process.name}"


class Wage(models.Model):
    worker = models.ForeignKey(Worker, on_delete=models.CASCADE)
    month = models.CharField("月份", max_length=7)  # YYYY-MM
    piece_wage = models.DecimalField(max_digits=10, decimal_places=2)
    bonus = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    fine = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    @property
    def total(self):
        return self.piece_wage + self.bonus - self.fine

    class Meta:
        verbose_name = "工资"
        verbose_name_plural = "工资"
