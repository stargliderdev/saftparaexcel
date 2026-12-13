import uuid

import saft
import sqlite_crud
import scripts
import datetime
import openpyxl
from openpyxl.styles import Font
from openpyxl.styles.borders import Border, Side
from openpyxl.styles import PatternFill, numbers
import lib_sqlite
import parameters as gl
import stdio


def get_payments(file_pointers):
    """
        insere pagamentos na base de dados
    """
    n = file_pointers['payments'][0]
    flag = False
    ini = 0
    payment_count = 0
    while n <= file_pointers['payments'][1]:
        line = gl.SAFT_FILE_DATA[n]
        line = line.strip()
        """ get header """
        if line.find('<Payment>') > -1:
            ini = n
            flag = True
        if flag:
            if line.find('</Payment>') > -1:
                process_payment(ini, n)
                payment_count += 1
                flag = False
        n += 1
    # print('{:>14}'.format('PAGAMENTOS:'), '{:>6}'.format(payment_count))
    stdio.write_field(payment_count, '','05')
    gl.GLOBAL_DICT['payments'] = payment_count
    return payment_count

def process_payment(start, end):
    """
        integra pagamentos
    """
    global line_dic
    header_dic = {}
    flag = False
    """ header """
    for n in range(start, end):  #
        line = gl.SAFT_FILE_DATA[n]
        if line.find('<PaymentRefNo>') > -1:
            flag = True
            line = payment_no_to_dict(gl.SAFT_FILE_DATA[n])
        else:
            line = saft.tag_to_dict(gl.SAFT_FILE_DATA[n])
        if gl.SAFT_FILE_DATA[n].find('<Line>') > -1:
            line_start = n
            break
        header_dic.update(line)
    header_dic['payment_hash'] = str(uuid.uuid4())
    header_dic = insert_payment_header(header_dic)
    flag = False
    """ Lines """
    pay_line_list = []
    line_dic = {}
    # ZsRest 11-09-2025
    try:
        dum = line_start
        for n in range(line_start, end):  # loop pelas linhas
            if gl.SAFT_FILE_DATA[n].find('<Line>') > -1:
                line_dic = {'payment_hash': header_dic['payment_hash'],
                            'payment_ref_no': header_dic['payment_ref_no'], 'customer_id': header_dic['customer_id']}
            else:
                if gl.SAFT_FILE_DATA[n].find('</Line>') > -1:
                    flag = False
                    pay_line_list.append(payments_line_to_tuple(line_dic))
                else:  # footer
                    if gl.SAFT_FILE_DATA[n].find('<OriginatingON>') > -1:
                        line_dic.update(payment_no_to_dict(gl.SAFT_FILE_DATA[n]))
                    else:
                        line_dic.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n]))
                if gl.SAFT_FILE_DATA[n].find('<DocumentTotals>') > -1:
                    break
    except UnboundLocalError:
        # preenche a lista com zeros
        line_dic = {'payment_hash': header_dic['payment_hash'],
                            'payment_ref_no': header_dic['payment_ref_no'], 'customer_id': header_dic['customer_id'],
                    'line_number': 0, 'invoice_date': '1970-01-01', 'originating_on': 0}
        pay_line_list.append(payments_line_to_tuple(line_dic))
    # escreve as linhas
    sql = '''INSERT INTO payment_lines ( line_number, originating_on, invoice_date,description,
                            settlement_amount, debit_amount, credit_amount,
                            tax_code,tax_percentage,tax_amount, 
                            tax_exemption_reason, tax_exemption_code, currency_code,
                              withholding_tax_type, withholding_tax_description, 
                             withholding_tax_amount,customer_id,
                             payment_hash,payment_ref_no, tax_entity, tax_registration_number)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?,?, ?, ?,?,?,?,?,?,?,?,
           ?,?)'''
    scripts.many(sql, pay_line_list)

    """ footer """
    tax_payable = 0
    net_total = 0
    gross_total = 0
    for n in range(start, end):  # gl.SAFT_FILE_DATA[start:end]:
        if gl.SAFT_FILE_DATA[n].find('<TaxPayable>') > -1:
            tax_payable = saft.tag_to_string(gl.SAFT_FILE_DATA[n])
            net_total = saft.tag_to_string(gl.SAFT_FILE_DATA[n + 1])
            gross_total = saft.tag_to_string(gl.SAFT_FILE_DATA[n + 2])
            break
    insert_payment_footer(header_dic['customer_id'], tax_payable, net_total, gross_total, header_dic['payment_hash'])


def insert_payment_header(header_dic):
    """
       adiciona o cabeçalho do recibo
       antes vá à procura do cliente
    """

    sql = '''INSERT INTO payment_header (payment_ref_no, atcud, period, transaction_id,
                                 transaction_date, payment_type,description,system_id,
                                 payment_status, payment_status_date,source_id,
                                 source_payment, system_entry_date, customer_id,
                                 reason,payment_mechanism,payment_amount,payment_date,
                                 serie, number,
                                 payment_hash)
            VALUES ( ?, ?, ?, ?, 
                     ?, ?, ?, ?, 
                     ?, ?, ?,
                     ?, ?, ?, 
                     ?, ?, ?, ?,
                     ?, ?,
                     ?);'''
    data = (header_dic['payment_ref_no'],)
    try:
        serie, number = saft.get_invoice_serie(header_dic['payment_ref_no'])
        data += (saft.get_atcud(header_dic ['atcud']),)
    except KeyError:  # não tem atcud é muito antigo
        data += ('0-0',)
        # serie = None
        # number = None
    try:
        data += (header_dic['period'],)
    except KeyError:
        data += (0,)
    try:
        data += (header_dic['transaction_id'],)
    except KeyError:
        data += (None,)
    data += (header_dic['transaction_date'],)
    data += (header_dic['payment_type'],)
    try:
        data += (header_dic['description'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['system_id'],)
    except KeyError:
        data += (None,)
    data += (header_dic['payment_status'],)
    data += (header_dic['payment_status_date'],)
    data += (header_dic['source_id'],)
    data += (header_dic['source_payment'],)
    data += (header_dic['system_entry_date'],)

    data += (header_dic['customer_id'],)
    try:
        data += (header_dic['reason'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['payment_mechanism'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['payment_amount'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['payment_date'],)
    except KeyError:
        data += (None,)
    data += (serie, number)  # serie e numero separados
    data += (header_dic['payment_hash'],)

    sqlite_crud.execute_query(sql, data)

    """ actualiza da tabel do cliente"""

    return header_dic


def payments_line_to_tuple(lines_dict):
    """
        convert o dicionario para um tuple
    """
    data = (lines_dict['line_number'],)
    try:
        data += (lines_dict['originating_on'],)
    except KeyError:
        data += (None,)
    data += (lines_dict['invoice_date'],)
    try:
        data += (lines_dict['description'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['settlement_amount'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['debit_amount'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['credit_amount'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['tax_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['tax_percentage'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['tax_amount'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['tax_exemption_reason'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['tax_exemption_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['currency_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['withholding_tax_type'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['withholding_tax_description'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['withholding_tax_amount'],)
    except KeyError:
        data += (None,)
    data += (lines_dict ['customer_id'],)
    data += (lines_dict['payment_hash'],)
    data += (lines_dict['payment_ref_no'],)
    data += (gl.GLOBAL_DICT['tax_entity'],)
    data += (gl.GLOBAL_DICT['tax_registration_number'],)
    return data


def insert_payment_footer(customer_id, tax, net, gross, payment_hash):
    sql = '''INSERT INTO payment_footer (customer_id, tax_payable, net_total, gross_total, payment_hash)
             VALUES ( ?, ?, ?, ?, ?);'''
    data = (customer_id, tax, net, gross)
    data += (payment_hash,)
    sqlite_crud.execute_query(sql, data)

def payment_no_to_dict(n):
    line = n.replace('<', '|')
    line = line.replace('/PaymentRefNo', 'PaymentRefNo')
    line = line.replace('>', '|')
    a = line.split('|')
    sp = a[2].find(' ')  # retira prefixo que geralmente é igual ao inicio da serie
    if sp > -1:
        a[2] = a[2][sp + 1:]
    return {saft.camel_to_snake(a[1]): a[2]}

def payments_excel():
    """ v 1.0
        insere os pagamentos no excel
        utiliza uma lista em memória
        no input
    """
    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        'e comum em todas as rotinas de criação de folhas
        """
        return gl.column_ref[col] + str(line)

    if gl.SALES:
        """é de venda não faz nada"""
        pass
    else:
        """é de contabilidade não cria a folha de documentos de pagamentos"""
        return
    sheet = gl.workbook.create_sheet('Pagamentos')
    wb_color = 'e6fff2'
    # sheet.sheet_properties.tabColor = wb_color
    # -------- styles --------
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### #0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0.00;[RED]-### ##0.00'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')
    dotted_border = Border(left=Side(style='dotted'),
                     right=Side(style='dotted'),
                     top=Side(style='dotted'),
                     bottom=Side(style='dotted'))
    # ------------------------
    line = 1
    col = 0  # 0=A
    colum_data = [('No do Recibo', 15), ('Data', 10),('Contribuinte', 15),  ('Nome', 40), ('Valor', 15),
                  ('Metodo de Pagamento', 10),('Factura de Origem', 20),
                   ('Data da Factura', 10),
                   ('Pais', 10), ('Estabelecimento',10), ('NIF de Origem',10)]
    # cria a linha de cabeçalho
    for cc in colum_data:
        sheet.column_dimensions[gl.column_ref[col]].width = colum_data[col][1]  # width
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = colum_data[col][0]
        col += 1
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    sql = '''select payment_header.payment_ref_no, transaction_date, customer_tax_id,company_name,
       credit_amount,
       payment_description,
            originating_on,invoice_date, countrys.name,
            payment_lines.tax_entity, payment_lines.tax_registration_number
            from payment_header
            inner join payment_lines on  payment_lines.payment_hash=payment_header.payment_hash
            inner join customers on customers.customer_id = payment_header.customer_id
            inner join  countrys on country=countrys.alpha_2
            left outer join  payments_mt on payments_mt.payment_name = payment_header.payment_mechanism
            order by payment_header.transaction_date;'''
    header_rows = lib_sqlite.query_output(sql)  # cabeçalhos
    header_rows.append('-')
    line += 1
    # ------ insere as linhas do recibo --------
    for n in range(0, len(header_rows)-1):  # o loop é nos cabeçalhos
        ld = header_rows[n]
        col = 0
        sheet['A' + str(line)] = ld[0]
        col += 1
        sheet['B' + str(line)] = datetime.datetime.strptime(ld[1], '%Y-%m-%d')
        sheet['B' + str(line)].number_format = 'yyyy-mm-dd;@'
        col += 1
        sheet['C' + str(line)] = ld[2]
        col += 1
        sheet['D' + str(line)] = ld[3]    # nome do cliente
        col += 1
        sheet['E' + str(line)] = ld[4]     # valor
        sheet['E' + str(line)].number_format = money_format
        col += 1
        sheet['F' + str(line)] = ld[5]
        col += 1
        sheet['G' + str(line)] = ld[6]
        col += 1
        sheet['H' + str(line)] = datetime.datetime.strptime(ld[7], '%Y-%m-%d')
        sheet['H' + str(line)].number_format = 'yyyy-mm-dd;@'
        col += 1
        sheet['I' + str(line)] = ld[8]
        col +=1
        sheet['J' + str(line)] = ld[9]
        col +=1
        sheet['K' + str(line)] = ld[10]

        line += 1
    cell_stack = ''
    cell_flag = True
    even = PatternFill(start_color=wb_color, end_color=wb_color, fill_type = "solid")
    odd = PatternFill(start_color='ffffff', end_color='ffffff', fill_type = "solid")
    for rows in sheet.iter_rows(min_row=2, max_row=line-1, min_col=1, max_col= sheet.max_column):
        a = rows[0].value
        if cell_stack == a:
            pass
        else:
            cell_flag = not cell_flag
            cell_stack = a
        if cell_flag:
            fill_patern = even
        else:
            fill_patern = odd
        for cell in rows:
            cell.fill = fill_patern
            cell.border = dotted_border
    return True


