import openpyxl
from openpyxl.styles import Font
import parameters as gl
import saft
import sqlite_crud
from openpyxl.styles import PatternFill
import stdio

def create_excel():
    """
    cria folha de clientes já com os saldos
    """

    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        'e comum em todas as rotinas de criação de folhas
        """
        return gl.column_ref[col] + str(line)

    sheet = gl.workbook.create_sheet('Fornecedores')
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')
    # get data
    line = 1
    col = 0  # 0=A
    colum_data = [('NIF', 12), ('Nome', 40), ('Morada', 40), ('Localidade', 10), ('Codigo Postal', 10),
                  ('Credito', 10), ('Débito', 10), ('Facturas', 10), ('N. Crédito', 10), ('Saldo', 10), ('Pais', 10)]
    # cria as colunas
    for cc in colum_data:
        sheet.column_dimensions[gl.column_ref[col]].width = colum_data[col][1]  # width
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = colum_data[col][0]
        col += 1
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    sql = '''select supplier_tax_id, company_name,address_detail,
    city, postal_code, credit, debit, invoices, credit_notes, balance, country
            from suppliers
            order by supplier_id '''
    suppliers = sqlite_crud.query_many(sql)
    line += 1
    col = 0
    for l in suppliers:  # lines_detail:
        col = 0
        sheet[cell()] = l[0]  # supplier_tax_id
        col += 1
        sheet[cell()] = l[1]  # company_name
        col += 1
        sheet[cell()] = l[2]  # address_detail
        col += 1
        sheet[cell()] = l[3]  # city
        col += 1
        sheet[cell()] = l[4]  # postal_code
        col += 1
        sheet[cell()] = l[5]  # credit
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[6]  # debit
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[7]  # invoices
        sheet[cell()].number_format = qtd_format
        col += 1
        sheet[cell()] = l[8]  # credit_notes
        sheet[cell()].number_format = qtd_format
        col += 1
        sheet[cell()] = l[9]  # balance
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = l[10]  # pais
        line += 1


def get_suppliers(file_pointers):
    flag = False
    dum_xml = ''
    suppliers_list = []
    supplier_dict = {}
    for p_line in range(file_pointers['master_files'][0], file_pointers['master_files'][1]):     # gl.SAFT_FILE_DATA:
        a = ''
        n = gl.SAFT_FILE_DATA[p_line]
        if n.find('<Supplier>') > -1:
            flag = True
        else:
            if flag:
                # print('', tag_to_dict(n))
                supplier_dict.update(saft.tag_to_dict(n))
            if n.find('</Supplier>') > -1:
                flag = False
                # print('--- ', tag_to_dict(n))
                suppliers_list.append(supplier_dict)
                supplier_dict = {}
            if n.find('<TaxTable>') > -1:
                break
    stdio.write_field(len(suppliers_list), '','02')
    for n in suppliers_list:
        insert_suppliers(n)
    return len(suppliers_list)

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
    sql = 'update suppliers set credit= credit + ?, debit= debit + ?, balance= balance + ?  where supplier_id=?'
    sqlite_crud.execute_query(sql, (line_dic['credit_amount'], line_dic['debit_amount'], balance , header_dic ['supplier_id'] ))
    return None

def insert_suppliers(supplier_dict):
    sql = ''' INSERT INTO suppliers (supplier_id, account_id, supplier_tax_id, company_name, address_detail, city,
                              postal_code, country, self_billing_indicator)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);'''
    data = (supplier_dict['supplier_id'],)
    data += (supplier_dict['account_id'],)
    data += (supplier_dict['supplier_tax_id'],)
    data += (supplier_dict['company_name'],)
    data += (supplier_dict['address_detail'],)
    data += (supplier_dict['city'],)
    try:
        data += (supplier_dict['postal_code'],)
    except KeyError:
        data += ('0000-000',)
    try:
        if len(supplier_dict['country']) > 2:
            data += ('PT',)
        else:
            data += (supplier_dict['country'],)
    except KeyError:
        data += ('PT',)
    data += (supplier_dict['self_billing_indicator'],)
    sqlite_crud.execute_query(sql, data)

if __name__ == '__main__':
    pass
