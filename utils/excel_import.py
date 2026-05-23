# utils/excel_import.py
import pandas as pd
from production.models import Worker, Wage
from io import BytesIO
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side


def import_workers(path):
    df = pd.read_excel(path)
    for _, r in df.iterrows():
        Worker.objects.create(
            name=r["姓名"],
            job_type=r["工种"],
            phone=str(r.get("电话", ""))
        )


def export_wage_excel(month=None):
    """
    导出工资表Excel
    :param month: 月份，格式为 'YYYY-MM'，如果不传则导出所有工资记录
    :return: HttpResponse对象
    """
    # 查询工资数据
    wages = Wage.objects.select_related('worker').all()
    
    if month:
        wages = wages.filter(month=month)
    
    wages = wages.order_by('worker__name')
    
    # 创建工作簿
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = f'工资表_{month}' if month else '工资表'
    
    # 定义表头
    headers = ['序号', '姓名', '工种', '月份', '计件工资', '奖金', '罚款', '总计']
    
    # 设置表头
    for col_num, header in enumerate(headers, 1):
        cell = worksheet.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center', vertical='center')
        
    # 填充数据
    for row_num, wage in enumerate(wages, 2):  # 从第2行开始
        row_data = [
            row_num - 1,  # 序号
            wage.worker.name,
            wage.worker.job_type,
            wage.month,
            float(wage.piece_wage),
            float(wage.bonus),
            float(wage.fine),
            float(wage.total)
        ]
        
        for col_num, value in enumerate(row_data, 1):
            cell = worksheet.cell(row=row_num, column=col_num, value=value)
            cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # 自动调整列宽
    for column in worksheet.columns:
        max_length = 0
        column_letter = column[0].column_letter
        
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        
        adjusted_width = min(max_length + 2, 50)  # 最大宽度限制为50
        worksheet.column_dimensions[column_letter].width = adjusted_width
    
    # 保存到内存中
    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    
    # 创建HttpResponse对象
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=工资表_{month}.xlsx' if month else 'attachment; filename=工资表.xlsx'
    
    return response