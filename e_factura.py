import datetime

import openpyxl
from openpyxl.styles import Font
from openpyxl.styles import PatternFill

import crud
import lib_sqlite
import sql_lite_init
import sqlite_crud
import parameters as gl


def read_file(filename):
    # opening the file in read mode
    with open(filename, encoding='utf-8', errors='replace') as datasource:
        data = datasource.readlines()
    return data


def get_atcud(at_cud):
    """ revista ever esta rotina para ATCUD = 0"""
    if len(at_cud) < 3:
        return '0-0'
    s = at_cud.replace('ATCUD:', '')
    s = s.strip()
    b = s.split('-')
    return b[0] + '-' + b[1]


def efactura_check_database(lines):
    """
     esta é a rotina principal para o e-fatura de verificação, daqui é integrado na base de dados
    """
    get_header()
    for n in range(1, len(lines)-1):
        a = lines[n].replace('\"', '').split(';')
        data = (a[0],)
        data += (split_company(a[1]) [0],)
        data += (split_company(a[1]) [1],)
        at = get_atcud(a [2])
        data += (at[0],)
        data += (at[1],)
        data += (a[3],)
        data += (a[4],)
        data += (amount_clean(a[5], a[3]),)
        data += (amount_clean(a[6], a[3]),)
        data += (amount_clean(a[7], a[3]),)
        data += (a[8],)
        try:
            data += (to_bool(a[9]),)
        except IndexError:
            data += (None,)
        try:
            data += (to_bool(a[10]),)
        except IndexError:
            data += (None,)
        sqlite_crud.execute_query(''' insert into e_factura (sector,
        tax_number,
        company,
        invoice_no,  
        atcud ,
        type ,
        system_date,
        total ,
        vat,
        gross,
        status,
        sendby_company ,
        sendby_me) values (?,?,?,?,
        ?,?,?,?,
        ?,?,?,?,?) ''', data)
        sql = '''delete from e_factura where rowid not in
                    (select min(rowid) from books
                    group by title);'''
    return True


def get_header():
    """
        o dicionario tem devir corregido com todos os erros
        sem espinhas
    """
    header_dict = {}
    header_dict['tax_registration_number'] = 99999999
    header_dict['fiscal_year'] = 0
    header_dict['company_name'] = ''
    header_dict['business_name'] = ''
    header_dict['audit_file_version'] = ''
    header_dict['company_id'] = ''
    header_dict['tax_accounting_basis'] = ''
    header_dict['company_name'] = ''
    header_dict['address_detail'] = 'Sem Morada'
    header_dict['city'] = ''
    header_dict['postal_code'] = '0000-000'
    header_dict['country'] = 'PT'
    header_dict['start_date'] = datetime.date.today()
    header_dict['end_date'] = datetime.date.today()
    header_dict['currency_code'] = 'EUR'
    header_dict['date_created'] = datetime.date.today()
    header_dict['tax_entity'] = 'N/D'
    header_dict['product_company_tax_id'] = 'N/D'
    header_dict['software_certificate_number'] = 'NO CERTIFICATE NUMBER'
    header_dict['product_id'] = 'N/D'
    header_dict['product_version'] = 'N/D'
    header_dict['telephone'] = 'N/D'
    header_dict['email'] = 'N/D'
    header_dict['website'] = 'N/D'
    header_dict['file_hash'] = 'N/D'
    header_dict['file_name'] = 'N/D'
    header_dict['message'] = 'N/D'
    header_dict['rec_file'] = 'N/D'
    header_dict['rec_name'] = 'N/D'
    header_dict['msg_id'] = 'N/D'
    header_dict['excel'] = True
    header_dict['pais'] = 'PT'
    header_dict['file_size'] = '0'
    header_dict['rec_date'] = datetime.date.today()
    header_dict['working_dir'] = gl.WORKING_DIR

    if crud.insert_header(header_dict):
        pass
    else:
        return False
    gl.GLOBAL_DICT.update(header_dict)
    # log_crud.log_update(gl.GLOBAL_DICT)
    return True


def split_company(company):
    a = company.find('-')
    nif = company[:a]
    name = company[a:].replace('- ', '')
    return nif, name


def amount_clean(euros, doc_type):
    """converte str para float já com o sinal
        entra 1.234,99 € e sai 1234.99
    """
    a = euros.replace('.', '')
    a = a.replace(' ', '')
    a = a.replace('€', '')
    a = a.replace(',', '.')
    if doc_type == 'Nota de crédito':
        return float(a) * -1
    return a


def to_bool(t):
    try:
        a = ord(t)
    except TypeError:
        a = 0
    if a == 10:
        return 0
    else:
        return 1

def get_atcud(t):
    a = t.split(' / ')
    invoice_no  = a [0]
    try:
        atcud = a [1]
    except IndexError:
        atcud = 'SEM ATCUD'
    return invoice_no, atcud


def check_to_excel():
    """ v 2.0
        insere as vendas no excel
        utiliza uma lista em memória
        no input
    """
    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        'e comum em todas as rotinas de criação de folhas
        """
        return gl.column_ref[col] + str(line)

    sheet = gl.workbook.create_sheet('e-factura')
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0.00;[RED]-### ##0.00'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')

    line = 1
    col = 0  # 0=A
    colum_data = [('Sector', 25),('Data', 12), ('NIF', 15), ('Emitente', 40),('S/IVA', 10), ('IVA', 10), ('Total', 10),
                  ('Série', 30), ('AT-CUD', 15),
                  ('Tipo', 25),
                    ('Situação', 15), ('Comunicação Emitente', 2),
                  ('Comunicação Adquiriente', 2)]
    # cria a linha de cabeçalho
    for cc in colum_data:
        sheet.column_dimensions[gl.column_ref[col]].width = colum_data[col][1]  # width
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = colum_data[col][0]
        col += 1
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    sql = ''' select distinct sector, system_date, tax_number, company, gross,vat, total,invoice_no, atcud,type,status, sendby_company, sendby_me 
        from e_factura
            order by system_date asc; '''
    header_rows = lib_sqlite.query_output(sql)  # cabeçalhos
    header_rows.append('-')
    line += 1
    for n in range(0,len(header_rows)-1):  # o loop é nos cabeçalhos
        ld = header_rows [n]
        col = 0
        sheet[cell()] = ld[col]
        col += 1
        try:
            sheet[cell()] = datetime.datetime.strptime(ld[col], '%Y-%m-%d')
        except ValueError:
            sheet[cell()] = datetime.datetime.strptime(ld[col], '%d/%m/%Y')
        sheet[cell()].number_format = 'yyyy-mm-dd;@'
        col += 1
        sheet[cell()] = ld[col]    # nif
        col += 1
        sheet[cell()] = ld[col]   #  emitente
        col += 1
        sheet[cell()] = ld[col]
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = ld[col]
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = ld[col]
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = ld[col]
        col += 1
        sheet[cell()] = ld[col]
        col += 1
        sheet[cell()] = ld[col]
        col += 1
        sheet[cell()] = ld[col]
        sheet[cell()].alignment = right_align
        col += 1
        sheet[cell()] = ld[col]
        sheet[cell()].number_format = money_format
        col += 1
        sheet[gl.column_ref[col] + str(line)] = ld [col]
        sheet[cell()].number_format = money_format
        line += 1
    return True

def efactura_irs_database(lines):
    """
     esta é a rotina principal para o e-fatura de irs, daqui é integrado na base de dados
    """
    get_header()
    for n in range(1, len(lines)-1):
        a = lines[n].replace('\"', '').split(';')
        data = (a[0],)
        data += (split_company(a[1])[0],)
        data += (split_company(a[1])[1],)
        data += (a[2],)
        data += (a[3],)
        data += (a[4],)
        data += (a[5],)
        data += (amount_clean(a[6], 'F'),)
        data += (amount_clean(a[7], 'F'),)
        data += (amount_clean(a[8], 'F'),)
        sqlite_crud.execute_query(''' insert into e_factura (
        sector,
        tax_number,
        company,
        type ,
        status,
        invoice_no,  
        system_date,
        vat,
        total ,
        gross
        ) values (?,?,?,
        ?,?,?,?,
        ?,?,?) ''', data)


    return True

def irs_to_excel():
    """ v 2.0
        insere as vendas no excel
        utiliza uma lista em memória
        no input
    """
    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        'e comum em todas as rotinas de criação de folhas
        """
        return gl.column_ref[col] + str(line)

    sheet = gl.workbook.create_sheet('e-factura')
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0.00;[RED]-### ##0.00'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')

    line = 1
    col = 0  # 0=A
    colum_data = [('Sector', 25),('Data', 12), ('NIF', 15), ('Emitente', 40), ('IVA', 10), ('Total', 10),('Dedução', 10),
                  ('Tipo', 25),
                    ('Situação', 15)]
    # cria a linha de cabeçalho
    for cc in colum_data:
        sheet.column_dimensions[gl.column_ref[col]].width = colum_data[col][1]  # width
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = colum_data[col][0]
        col += 1
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    sql = ''' select distinct sector, system_date, tax_number, company, vat, total,gross,invoice_no, type,status 
        from e_factura
            order by system_date asc; '''
    header_rows = lib_sqlite.query_output(sql)  # cabeçalhos
    header_rows.append('-')
    line += 1
    for n in range(0,len(header_rows)-1):  # o loop é nos cabeçalhos
        ld = header_rows [n]
        col = 0
        sheet[cell()] = ld[col]
        col += 1
        try:
            sheet[cell()] = datetime.datetime.strptime(ld[col], '%Y-%m-%d')
        except ValueError:
            sheet[cell()] = datetime.datetime.strptime(ld[col], '%d/%m/%Y')
        sheet[cell()].number_format = 'yyyy-mm-dd;@'
        col += 1
        sheet[cell()] = ld[col]    # nif
        col += 1
        sheet[cell()] = ld[col]   #  emitente
        col += 1
        sheet[cell()] = ld[col]
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = ld[col]
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = ld[col]
        sheet[cell()].number_format = money_format
        col += 1
        sheet[cell()] = ld[col]
        col += 1
        sheet[cell()] = ld[col]
        col += 1
        sheet[cell()] = ld[col]

        line += 1
    return True


def efatura_parser(file_to_process):
    """
        define qual o tipo csv  e dá erro de fallback se não for nenhum
    """
    file_type = ''
    file_in_memory = read_file(file_to_process)
    first_line = file_in_memory[0]
    flag = False
    a = first_line.find('Benefício Provisório')
    if a>-1:
        """ CVS Dedutiveis"""
        # print('DETUTIVE')
        file_type = 'IRS'
        efactura_irs_database(file_in_memory)
        flag = True
    a = first_line.find('Forncecedor')
    if a >-1 :
        """ CVS Actividade"""
        # print('PROFISSIONAL')
        flag = True
    a = first_line.find('Comunicação')
    if a >-1 :
        """ CVS Verificação"""
        file_type = 'CHECK'
        flag = True
        efactura_check_database(file_in_memory)
    if flag:
        pass
    else:
        file_type = 'ERROR'
    return file_type


if __name__ == '__main__':
    pass