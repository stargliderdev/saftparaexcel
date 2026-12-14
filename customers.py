import os

import openpyxl
from openpyxl.styles import Font
from openpyxl.styles import PatternFill
from openpyxl.styles import Font
from openpyxl.comments import Comment
from openpyxl.styles.borders import Border, Side
from openpyxl.styles import PatternFill

import crud
import master
import parameters as gl
import saft
import sqlite_crud
from stdio import write_field


def create_customers():
    """
    cria folha de clientes já com os saldos
    """

    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        'e comum em todas as rotinas de criação de folhas
        """
        return col + str(line)

    # print('Create customers ...')
    sheet = gl.workbook.create_sheet('Clientes')
    wb_color = 'ffffcc'
    # sheet.sheet_properties.tabColor = wb_color
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    dotted_border = Border(left=Side(style='dotted'),
                     right=Side(style='dotted'),
                     top=Side(style='dotted'),
                     bottom=Side(style='dotted'))
    # get data
    line = 1
    col = 0  # 0=A
    colum_data = [('A', 'NIF', 12),
                  ('B', 'Nome', 40),
                  ('C', 'Morada', 40),
                  ('D', 'Localidade', 10),
                  ('E', 'Codigo Postal', 10),
                  ('F', 'Credito', 10),
                  ('G', 'Débito', 10),
                  ('H', 'Facturas', 10),
                  ('I', 'N. Crédito', 10),
                  ('J', 'Saldo', 10),
                  ('K', 'Pais', 10)]
    # cria as colunas
    for cc in colum_data:
        col = cc[0]
        sheet.column_dimensions[col].width = cc[2]  # width
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = cc[1]
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    sql = '''select customer_tax_id, company_name,address_detail,
    city, postal_code, credit, debit, invoices, credit_notes, balance,  countrys.name
            from customers
            innner join  countrys on country=countrys.alpha_2
            order by customer_id '''
    customers = sqlite_crud.query_many(sql)
    line += 1
    col = 0
    for l in customers:  # lines_detail:
        col = 'A'  # A
        sheet[cell()] = l[0]  # customer_tax_id
        col = 'B'
        sheet[cell()] = l[1]  # company_name
        col = 'C'
        sheet[cell()] = l[2]  # address_detail
        col = 'D'
        sheet[cell()] = l[3]  # city
        col = 'E'
        sheet[cell()] = l[4]  # postal_code
        col = 'F'
        sheet[cell()] = l[5]  # credit
        sheet[cell()].number_format = money_format
        col = 'G'
        sheet[cell()] = l[6]  # debit
        sheet[cell()].number_format = money_format
        col = 'H'
        sheet[cell()] = l[7]  # invoices
        sheet[cell()].number_format = qtd_format
        col = 'I'
        sheet[cell()] = l[8]  # credit_notes
        sheet[cell()].number_format = qtd_format
        col = 'J'
        sheet[cell()] = l[9]  # balance
        sheet[cell()].number_format = money_format
        col = 'K'
        sheet[cell()] = l[10]  # pais
        line += 1
    #  faz zebra https://www.blog.pythonlibrary.org/2021/08/11/styling-excel-cells-with-openpyxl-and-python/
    for rows in sheet.iter_rows(min_row=2, max_row=line-1, min_col=1, max_col=sheet.max_column):
        for cell in rows:
            if cell.row % 2:
                cell.fill = PatternFill(start_color=wb_color, end_color=wb_color, fill_type = "solid")
                cell.border = dotted_border


def get_customers(file_pointers):
    # if file_pointers['master_files'][0]== 0: # não tem clientes por isso é um ficheiro resumido.
    #     print('Cria cliente generico')
    flag = False
    dum_xml = ''
    customers_list = []
    customer_dict = {}
    for p_line in range(file_pointers['master_files'][0], file_pointers['master_files'][1]):
        a = ''
        n = gl.SAFT_FILE_DATA[p_line]
        if n.find('<CustomerID>') > -1:
            # if n.find('<Customer') > -1:  # alterado para angola
            customer_dict.update(saft.tag_to_dict(n))
            flag = True
        else:
            if flag:
                customer_dict.update(saft.tag_to_dict(n))
            if n.find('</Customer>') > -1:
                flag = False
                customers_list.append(customer_dict)
                customer_dict = {}
            if n.find('<TaxTable>') > -1:
                break
    write_field(len(customers_list), '', '01')
    for n in customers_list:
        crud.insert_customers(n)
    return len(customers_list)

def update_costumer(header_dic, line_dic):
    """ v2
     variavel global e onde as linhas são carregadas e depois despejar na ficha do cliente
    """
    credit = 0.0
    debit = 0.0
    invoices = 0
    credit_notes = 0
    balance = 0.0
    if line_dic['credit_amount'] > 0.0:
        balance = line_dic['credit_amount']
    else:
        balance = line_dic['debit_amount'] * -1
    sql = 'update customers set credit= credit + ?, debit= debit + ?, balance= balance + ?  where customer_id=?'
    sqlite_crud.execute_query(sql,
                              (line_dic['credit_amount'], line_dic['debit_amount'], balance, header_dic['customer_id']))
    return None

if __name__ == '__main__':
    pass
