from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Progress, Wage
from django.db.models import Sum, F

@receiver(post_save, sender=Progress)
def calc_wage(sender, instance, **kwargs):
    month = instance.date.strftime("%Y-%m")
    wage, _ = Wage.objects.get_or_create(
        worker=instance.worker,
        month=month
    )

    total = Progress.objects.filter(
        worker=instance.worker,
        date__year=instance.date.year,
        date__month=instance.date.month
    ).annotate(
        amount=F("qualified_qty") * F("order_process__price")
    ).aggregate(t=Sum("amount"))["t"] or 0

    wage.piece_wage = total
    wage.save()