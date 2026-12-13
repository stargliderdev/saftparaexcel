from openpyxl.styles import Font
import openpyxl
from openpyxl.styles.borders import Border, Side
from openpyxl.styles import PatternFill
import parameters as gl
import sqlite_crud

def create_excel():
    """
    cria folha de contas já com os saldos
    """

    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        'e comum em todas as rotinas de criação de folhas
        """
        return col + str(line)
    sheet = gl.workbook.create_sheet('Transações')
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0'
    wb_color = 'ffffcc'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')
    dotted_border = Border(left=Side(style='dotted'),
                     right=Side(style='dotted'),
                     top=Side(style='dotted'),
                     bottom=Side(style='dotted'))
    # get data
    line = 1
    col = 0  # 0=A
    colum_data = [('A', 'Transação', 32),
                  ('B', 'Mês', 8),
                  ('C', 'Data', 10),
                  ('D', 'Operador', 8),
                  ('E', 'Descrição', 47),
                  ('F', 'Documento', 10),
                  ('G', 'Tipo', 5),
                  ('H', 'Data de Entrada', 8),
                  ('I', 'Conta Cliente', 18),
                  ('J', 'Conta Fornecedor', 18)
                  ]

    # cria as colunas
    for cc in colum_data:
        col = cc[0]
        sheet.column_dimensions[col].width = cc[2]  # width
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = cc[1]
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    sql = '''select *
            from transactions
            order by transaction_id'''
    customers = sqlite_crud.query_many(sql)
    line += 1
    col = 0
    for l in customers:  # lines_detail:
        col = 'A'  # A
        sheet[cell()] = l[0]
        col = 'B'
        sheet[cell()] = l[1]
        col = 'C'
        sheet[cell()] = l[2]
        col = 'D'
        sheet[cell()] = l[3]
        col = 'E'
        sheet[cell()] = l[4]
        col = 'F'
        sheet[cell()] = l[5]
        col = 'G'
        sheet[cell()] = l[6]
        col = 'H'
        sheet[cell()] = l[7]
        col = 'I'
        sheet[cell()] = l[8]
        col = 'J'
        sheet[cell()] = l[9]
        line += 1

    for rows in sheet.iter_rows(min_row=2, max_row=line-1, min_col=1, max_col=sheet.max_column):
        for cell in rows:
            if cell.row % 2:
                cell.fill = PatternFill(start_color=wb_color, end_color=wb_color, fill_type = "solid")
                cell.border = dotted_border


if __name__ == '__main__':
    pass
