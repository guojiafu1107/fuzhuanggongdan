from django.shortcuts import render, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, F, DecimalField
from django.http import HttpResponse, JsonResponse
from .models import Order, Worker, Progress, Wage, OrderProcess
from utils.excel_import import export_wage_excel
from datetime import date
import qrcode
from io import BytesIO
import base64
import socket
import subprocess
import re


def get_local_ip():
    """获取本机IP地址 - 改进版本，更好地支持局域网访问"""
    try:
        # 尝试多种方式获取局域网IP
        # 方式1：通过socket连接获取
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            # 如果获取到的是公有IP或非局域网IP，则继续尝试其他方式
            if not ip.startswith('192.168.') and not ip.startswith('10.') and not ip.startswith('172.'):
                raise Exception("Not a local IP")
            return ip
        except:
            pass
        
        # 方式2：通过ipconfig命令获取局域网IP
        try:
            result = subprocess.run(['ipconfig'], capture_output=True, text=True, shell=True)
            lines = result.stdout.split('\n')
            for i, line in enumerate(lines):
                if 'IPv4' in line and ':' in line:
                    ip = line.split(':')[-1].strip()
                    if ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.'):
                        # 验证是否为本机IP
                        if is_local_ip(ip):
                            return ip
        except:
            pass
        
        # 方式3：通过hostname获取
        hostname = socket.gethostname()
        ip_list = socket.gethostbyname_ex(hostname)[2]
        for ip in ip_list:
            if not ip.startswith("127.") and (ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.')):
                return ip

        # 如果以上方式都失败，返回默认IP
        return '192.168.10.8'  # 使用用户提供的IP作为默认值
    except Exception:
        return '127.0.0.1'


def is_local_ip(ip):
    """检查IP是否为本机IP地址"""
    try:
        hostname = socket.gethostname()
        local_ips = socket.gethostbyname_ex(hostname)[2]
        return ip in local_ips
    except:
        return False


@staff_member_required
def dashboard(request):
    today = date.today()

    # 1. 基础统计
    orders = Order.objects.all()
    total_workers = Worker.objects.count()

    # 2. 今日产量
    today_progress = Progress.objects.filter(
        date=today
    ).aggregate(
        qty=Sum("qualified_qty")
    )["qty"] or 0

    # 3. 本月工资
    wage_month = today.strftime("%Y-%m")
    wage_total = Wage.objects.filter(
        month=wage_month
    ).aggregate(
        t=Sum("piece_wage")
    )["t"] or 0

    # 4. 图表数据（✅ 终极修复版）
    # 直接从 Progress 表统计，不通过 Order 反向关联
    chart_data = (
        Progress.objects
        .values("order_process__order__order_no")
        .annotate(done=Sum("qualified_qty"))
        .order_by("order_process__order__order_no")
    )

    order_names = []
    progress_values = []

    for item in chart_data:
        if item["order_process__order__order_no"]:
            order_names.append(item["order_process__order__order_no"])
            progress_values.append(item["done"] or 0)

    context = {
        "orders": orders,
        "total_orders": orders.count(),
        "total_workers": total_workers,
        "today_progress": today_progress,
        "wage_total": wage_total,
        "order_names": order_names,
        "progress_values": progress_values,
    }

    return render(request, "production/dashboard.html", context)


@staff_member_required
def export_wage_excel_view(request, month=None):
    """工资表导出视图"""
    # 如果URL中有月份参数，则使用该参数；否则导出所有工资
    month_from_url = request.resolver_match.kwargs.get('month') if hasattr(request, 'resolver_match') and request.resolver_match else None
    if month_from_url:
        response = export_wage_excel(month_from_url)
    else:
        response = export_wage_excel()
    return response


def generate_qr_code(request):
    """生成报工二维码"""
    # 获取本机IP地址
    local_ip = get_local_ip()
    
    # 构建报工页面的URL，使用本机IP而非127.0.0.1
    report_url = f"http://{local_ip}:8000/production/report-progress/"
    
    # 生成二维码
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(report_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 将图片转换为base64编码
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return render(request, 'production/qrcode.html', {
        'qr_img': img_str,
        'report_url': report_url
    })


def report_progress_page(request):
    """报工页面"""
    workers = Worker.objects.all()
    orders = Order.objects.all()
    
    return render(request, 'production/report_progress.html', {
        'workers': workers,
        'orders': orders
    })


def submit_report_progress(request):
    """提交报工信息"""
    if request.method == 'POST':
        worker_id = request.POST.get('worker')
        order_id = request.POST.get('order')
        process_id = request.POST.get('process')
        qualified_qty = request.POST.get('qualified_qty')
        defect_qty = request.POST.get('defect_qty', 0)
        
        try:
            # 获取相关对象
            worker = Worker.objects.get(id=worker_id)
            order_process = OrderProcess.objects.get(order_id=order_id, process_id=process_id)
            
            # 创建进度记录
            progress = Progress.objects.create(
                order_process=order_process,
                worker=worker,
                qualified_qty=int(qualified_qty),
                defect_qty=int(defect_qty)
            )
            
            # 计算并更新工人当月工资
            calculate_worker_monthly_wage(worker)
            
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})


def calculate_worker_monthly_wage(worker):
    """计算工人当月工资"""
    # 获取当前月份
    current_month = date.today().strftime('%Y-%m')
    
    # 使用数据库聚合来计算总工资
    from django.db.models import ExpressionWrapper
    monthly_wage_data = Progress.objects.filter(
        worker=worker,
        date__year=date.today().year,
        date__month=date.today().month
    ).select_related('order_process').aggregate(
        total_piece_wage=Sum(
            ExpressionWrapper(
                F('qualified_qty') * F('order_process__price'),
                output_field=DecimalField()
            )
        )
    )
    
    total_piece_wage = monthly_wage_data['total_piece_wage'] or 0
    
    # 更新或创建工资记录
    wage, created = Wage.objects.get_or_create(
        worker=worker,
        month=current_month,
        defaults={'piece_wage': total_piece_wage, 'bonus': 0, 'fine': 0}
    )
    
    wage.piece_wage = total_piece_wage
    wage.save()


def get_processes_for_order(request):
    """获取订单对应的工序"""
    order_id = request.GET.get('order_id')
    if order_id:
        order_processes = OrderProcess.objects.filter(order_id=order_id).select_related('process')
        processes = [{'id': op.process.id, 'name': op.process.name} for op in order_processes]
        return JsonResponse({'processes': processes})
    return JsonResponse({'processes': []})