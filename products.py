import os

import openpyxl
from openpyxl.styles import Font
from openpyxl.styles import PatternFill
from openpyxl.styles.borders import Border, Side
import crud
import parameters as gl
import saft
import sqlite_crud
import stdio

def create_excel():
    """
    cria folha de artigos já com os saldos
    """

    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        'e comum em todas as rotinas de criação de folhas
        """
        return gl.column_ref[col] + str(line)
    sheet = gl.workbook.create_sheet('Artigos')
    wb_color = 'e6e6ff'
    # -------- styles --------
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0.00;[RED]-### ##0.00'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    dotted_border = Border(left=Side(style='dotted'),
                     right=Side(style='dotted'),
                     top=Side(style='dotted'),
                     bottom=Side(style='dotted'))
    line = 1
    col = 0  # 0=A
    colum_data = [('Código', 32), ('Nome', 50), ('Familia', 20),
                  ('Quantidade', 12), ('Devoluções', 12),
                  ('Stock', 12), ('Credito', 12), ('Debito', 12), ('Saldo', 12),
                  ('Credito c/', 12), ('Débito c/', 12), ('Saldo c/', 12),
                  ('Tipo de Artigo', 12)]
    # cria as colunas
    for cc in colum_data:
        sheet.column_dimensions[gl.column_ref[col]].width = colum_data[col][1]
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = colum_data[col][0]
        col += 1
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    line += 1
    col = 0
    sql = '''select   product_code, product_description, product_group, 
             stock_sale, stock_return, stock_real,
            credit, debit, balance,credit_inc, debit_inc, balance_inc, ptype_name
            from products
            inner join product_types on products.product_type = product_types.ptype_id
            order by product_description '''
    products = sqlite_crud.query_many(sql)
    for l in products:  # lines_detail:
        sheet[cell()] = l[0]  # product_code
        col += 1
        sheet[cell()] = l[1]  # product_description
        col += 1
        sheet[cell()] = l[2]  # product_group
        col += 1
        sheet[cell()] = l[3]  # stock_sale
        sheet[cell()].number_format = qtd_format
        col += 1
        sheet[cell()] = l[4]  # stock_return
        sheet[cell()].number_format = qtd_format
        col += 1
        sheet[cell()] = l[5]  # stock_real
        sheet[cell()].number_format = qtd_format
        col += 1
        sheet[cell()] = l[6]  # credit
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[7]  # debit
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[8]  # balanc
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[9]  # credit_inc
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[10]  # debit_inc
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[11]  # balanc_inc
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[12]  # product_type
        line += 1
        col = 0
    for rows in sheet.iter_rows(min_row=2, max_row=line-1, min_col=1, max_col=sheet.max_column):
        for cell in rows:
            if cell.row % 2:
                cell.fill = PatternFill(start_color=wb_color, end_color=wb_color, fill_type = "solid")
                cell.border = dotted_border


def get_products(file_pointers):
    flag = False
    product_list = []
    dum_dict = {}
    for p_line in range(file_pointers['master_files'][0], file_pointers['master_files'][1]):  #gl.SAFT_FILE_DATA:
        a = ''
        n = gl.SAFT_FILE_DATA[p_line]
        if n.find('<ProductType>') > -1:
            dum_dict.update(saft.tag_to_dict(n))
            flag = True
        else:
            if n.find('</Product>') > -1:
                flag = False
                product_list.append(dum_dict)
                dum_dict = {}
            else:
                if flag:
                    dum_dict.update(saft.tag_to_dict(n))
            if n.find('<TaxTable>') > -1:
                break
    gl.GLOBAL_DICT ["products"] = len(product_list)
    stdio.write_field(len(product_list), '', '03')
    for n in product_list:
        crud.insert_product(n)
    return len(product_list)


def check_product(line_dict):
    """ se os artigos não forem criados - não existirem no SAF-t têm de ser criados apartir da linha de venda"""
    sql = '''SELECT product_code from products where product_code = ? '''
    product_exist = sqlite_crud.query_one(sql, (line_dict['product_code'],))
    if product_exist is None:
        sql = '''INSERT INTO products ( product_code, product_description,
                                     product_group, product_number_code, product_type)
                      VALUES (?, ?, 'ND',?, 'P');'''
        sqlite_crud.execute_query(sql, (line_dict ['product_code'], line_dict ['product_description'],
                                        line_dict ['product_code']))
def insert_product(product_dict):
    sql = '''INSERT INTO products ( product_type, product_code, product_company_tax_id, product_description,
                             product_group, product_id, product_number_code, product_version)
              VALUES (?, ?, ?, ?, ?, ?, ?, ?);'''
    try:
        data = (product_dict['product_type'],)
    except KeyError:
        data = ('P',)

    data += (product_dict['product_code'],)
    data += (None,)
    data += (product_dict['product_description'],)
    try:
        data += (product_dict['product_group'],)
    except KeyError:
        data += ('ND',)

    data += (None,)
    try:
        data += (product_dict['product_number_code'],)
    except KeyError:
        data += (product_dict['product_code'],)

    data += (None,)
    sqlite_crud.execute_query(sql,data)


def update_product(pt):
    """
        um dicionario
    """
    try:
        pt['credit_amount'] = float(pt['credit_amount'])
        pt['debit_amount'] = 0
    except KeyError:
        pt['debit_amount'] = float(pt['debit_amount'])
        pt ['credit_amount'] = 0

    sql = 'select * from products where product_code=' + '\'' + pt['product_code'] + '\''
    product_dic = sqlite_crud.record_to_dict(sql)

    if product_dic['price_min'] == 0 or product_dic['price_min'] > float(pt['unit_price']):
        price_min = pt['unit_price']
    else:
        price_min = product_dic['price_min']
    if product_dic['price_max'] < float(pt['unit_price']):
        price_max = float(pt['unit_price'])
    else:
        price_max = product_dic['price_max']

    if product_dic['price_first'] == 0:
        price_first = pt['unit_price']
    else:
        price_first = product_dic['price_first']
    price_last = pt['unit_price']
    if product_dic['price_first_sale'] is None:
        price_first_sale = pt['tax_point_date']
    else:
        price_first_sale = product_dic['price_first_sale']
    price_last_sale = pt['tax_point_date']
    if(pt['debit_amount']) > 0:
        # nota de crédito
        stock_sale = product_dic['stock_sale']
        stock_return = product_dic['stock_return'] + float(pt['quantity'])
        stock_real = product_dic['stock_real'] - float(pt['quantity'])
        credit = product_dic['credit']
        debit = product_dic['debit'] + float(pt['debit_amount'])
        balance = product_dic['balance'] - float(pt['debit_amount'])
        gl.CUSTOMER_TOTALS_DIC['debit'] += float(pt['debit_amount'])
        gl.CUSTOMER_TOTALS_DIC['credit_notes'] += 1
        gl.CUSTOMER_TOTALS_DIC['balance'] -= float(pt['debit_amount'])

    else:
        # factura
        stock_sale = product_dic['stock_sale'] + float(pt['quantity'])
        stock_return = product_dic['stock_return']
        stock_real = product_dic['stock_real'] + float(pt['quantity'])
        credit = product_dic['credit'] + pt['credit_amount']
        debit = product_dic['debit']
        balance = product_dic['balance'] + pt['credit_amount']
        gl.CUSTOMER_TOTALS_DIC['credit'] += pt['credit_amount']
        gl.CUSTOMER_TOTALS_DIC['invoices'] += 1
        gl.CUSTOMER_TOTALS_DIC['balance'] += pt['credit_amount']

    sql = '''update products set price_min=?, price_max=?, price_first=?, price_last=?,
    stock_sale = ?, price_first_sale=?, price_last_sale=?,
    stock_sale=?, stock_return=?, stock_real=?,
    credit=?,debit=?,balance=? where product_code = ?'''
    #scripts
    sqlite_crud.execute_query(sql, (price_min, price_max, price_first, price_last, stock_sale, price_first_sale,
                                    price_last_sale, stock_sale, stock_return, stock_real, credit, debit, balance,
                                    pt['product_code']))


if __name__ == '__main__':
    pass
