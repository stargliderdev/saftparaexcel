from datetime import datetime, date
import re
import subprocess
import time
import header
import stdio
import os
import openpyxl
from openpyxl.styles import Font
from openpyxl.styles import PatternFill
from openpyxl.styles.borders import Border, Side
import crud
import parameters as gl
import sqlite_crud


def stock_to_database(file_name):
    """
     esta é a rotina principal , daqui é tudo integrado na base de dados
    """
    total_execution_time = 0
    start_time = time.time()
    flag, a = get_file_pointers()
    gl.FILE_POINTERS = a
    if get_header(a, file_name):  # não deu erro no header
        # print('Ficheiro de Inventário')
        # print('{:>14}'.format('WORKING_DIR:'), '{:>6}'.format(gl.WORKING_DIR))
        insert_stock_count(a)
    else:
        return False

    end_time = time.time()
    total_execution_time = total_execution_time + end_time - start_time
    # print('{:>14}'.format('TIME:'), format('{:>10}'.format(stdio.seconds_to_hours(total_execution_time).rjust(8))))
    gl.GLOBAL_DICT['to_db_time'] = stdio.seconds_to_hours(total_execution_time)
    # log_crud.log_update(gl.GLOBAL_DICT)
    return True


def insert_stock_count(file_pointers):
    dum_dict = {}
    for p_line in range(file_pointers['stock'][0], file_pointers['stock'][1]):
        a = ''
        n = gl.SAFT_FILE_DATA[p_line]
        if n.find('<Stock') > -1:
            flag = True
        else:
            if n.find('</Stock>') > -1:
                crud.insert_stock_count(dum_dict)
                flag = False
                dum_dict = {}
            else:
                if flag:
                    dum_dict.update(tag_to_dict(n))


def stock_build_excel():
    """
    cria folha de artigos já com os saldos
    """

    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        'e comum em todas as rotinas de criação de folhas
        """
        return gl.column_ref[col] + str(line)

    sheet = gl.workbook.create_sheet('Inventário')
    wb_color = 'e6e6ff'
    # sheet.sheet_properties.tabColor = wb_color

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
    colum_data = [ ('Referencia', 32), ('Descrição', 50), ('Unidade', 12),
                   ('Quantidade', 12),
                   ('Valor', 12),('Código', 20),('Categoria', 12)]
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
    sql = '''select   product_code, product_description,unit_of_measure,
                 closing_stock_quantity, closing_stock_value,product_number_code, product_category
            from stock_lines
            order by product_description '''
    stock_count = sqlite_crud.query_many(sql)
    for l in stock_count:  # lines_detail:
        sheet[cell()] = l[0]  #
        col += 1
        sheet[cell()] = l[1]  #
        col += 1
        sheet[cell()] = l[2]  #
        col += 1
        sheet[cell()] = l[3]  #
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

        line += 1
        col = 0
    for rows in sheet.iter_rows(min_row=2, max_row=line - 1, min_col=1, max_col=sheet.max_column):
        for cell in rows:
            if cell.row % 2:
                cell.fill = PatternFill(start_color=wb_color, end_color=wb_color, fill_type="solid")
                cell.border = dotted_border


def read_file(file_name):
    """lê o ficheiro de inventario em XML"""

    if gl.GLOBAL_DICT['linting']:
        # não limpa por omissão
        linting = lint_file(file_name)
    else:
        # print('* Linting:', '{:<6}'.format('FALSE'))
        linting = 0
    remove_ns(file_name)
    if linting > 0:  # falhou o liting
        # print('Falhou o linting')
        return False
    file_size = os.path.getsize(file_name)
    try:
        # a prioridade é para o utf-8
        with open(file_name, encoding="utf-8") as f:
            gl.SAFT_FILE_RAW = f.readlines()
            gl.SAFT_FILE_DATA = []
    except UnicodeDecodeError:
        try:
            with open(file_name, encoding="windows-1252") as f:
                gl.SAFT_FILE_RAW = f.readlines()
                gl.SAFT_FILE_DATA = []
        except UnicodeDecodeError:
            # print('Not a txt/unicode utf-8 file :')
            # with open(file_name, encoding="utf-8") as f:
            stdio.write_error_to_file()
            # log_crud.write_error('READ FILE ERROR: not utf-8')
            return False
    gl.SAFT_FILE_DATA = gl.SAFT_FILE_RAW
    return True


def get_file_pointers():
    n = 0
    leng = len(gl.SAFT_FILE_DATA)
    header = [0, 0]
    stock = [0, 0]
    while n < leng:
        line = gl.SAFT_FILE_DATA[n]
        line = line.strip()
        if line.find('<StockHeader') > -1:
            header[0] = n + 1
        elif line.find('</StockHeader>') > -1:
            header[1] = n
            stock[0] = n + 1
            stock[1] = leng
            break
        n += 1
    d = {
        'header': header,
        'stock': stock
    }
    return True, d


def get_header(file_pointers, file_name):
    """
        o dicionario tem devir corregido com todos os erros
        sem espinhas
    """
    header_dict = {}
    # calcula o hash
    for p_line in range(file_pointers['header'][0], file_pointers['header'][1]):
        n = gl.SAFT_FILE_DATA[p_line]
        header_dict.update(tag_to_dict(n))
    header_dict['website'] = 'N/D'
    header_dict['company_name'] = 'N/D'
    header_dict['business_name'] = 'N/D'
    header_dict['audit_file_version'] = 'N/D'
    header_dict['company_id'] = 'N/D'
    header_dict['tax_accounting_basis'] = 'N/D'
    header_dict['company_name'] = 'N/D'
    header_dict['address_detail'] = 'Sem Morada'
    header_dict['city'] = 'N/D'
    header_dict['postal_code'] = '0000-000'
    header_dict['country'] = 'PT'
    header_dict['start_date'] = date.today()
    header_dict['end_date'] = date.today()
    header_dict['currency_code'] = 'EUR'
    header_dict['date_created'] = date.today()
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
    header_dict['rec_date'] = date.today()
    header_dict['working_dir'] = gl.WORKING_DIR

    if crud.insert_header(header_dict):
        pass
    else:
        return False
    header.write_header_to_file(header_dict)
    gl.GLOBAL_DICT.update(header_dict)
    return True

def tag_to_dict(n, prefix=''):
    """ uma das sub rotinas principais
        o prefixo é para as subtabelas com nas GT os prefixo sh_
        procura xsi - alguns ficheiros tem xsi a seguir á tag
        coloca o > no lugar do xsi         o resto é igual
        cf. https://stackoverflow.com/questions/41035128/what-is-the-difference-between-xsd-and-xsi
    """
    # TODO parse o xsi
    xsi = n.find(' xsi')
    if xsi >= 0:
        dum = n.find('>', xsi)
        n = n[0:xsi] + n[dum:]
    line = n.translate(str.maketrans({'<': '|', '>': '|'}))
    line = line.replace('&amp;', '&')
    line = re.sub('</' + '(?!.*' + '</' + ')', '|', line, flags=re.DOTALL)
    a = line.split('|')
    try:
        dum = {prefix + camel_to_snake(a[1]): a[2]}
    except IndexError:
        """ tem de devolver sempre um dicionário"""
        dum = {'error': str(n)}
    return dum


def camel_to_snake(s):
    s = s.replace('VAT', 'Vat')  # v2
    s = s.replace('ID', 'Id')
    s = s.replace('AT', 'At')  # v2
    s = s.replace('CUD', 'Cud')  # v2
    s = s.replace('EACCode', 'eac_code')  # v1
    s = s.replace('EAC', 'Eac')  # v2
    s = s.replace('GLP', 'GlP')
    s = s.replace('OriginatingON', 'originating_on')
    s = ''.join(['_' + i.lower() if i.isupper() else i for i in s])
    if s[0] == '_':
        s = s[1:]
    return s


def lint_file(file_name):
    """
        format o ficheiro em XML como deve ser
        file_name contem o path
    """
    os.rename(file_name, file_name + '.bak')  # backup file
    return_code = subprocess.call("xmllint " + file_name + '.bak' + " --pretty 1 > " + file_name, shell=True)
    return return_code

def remove_ns(file_name):
    return_code = subprocess.call(["sed -i -e 's/ns://g' " + file_name], shell=True)
    return return_code

def tag_to_string(n):
    """
        converte a tag para um string
        procura xsi - alguns ficheiros tem xsi a seguir á tag
        coloca o > no lugar do xsi
        o resto é igual
        cf. https://stackoverflow.com/questions/41035128/what-is-the-difference-between-xsd-and-xsi
    """
    # TODO parse o xsi
    xsi = n.find(' xsi')
    if xsi >= 0:
        dum = n.find('>', xsi)
        n = n[0:xsi] + n[dum:]
    line = n.replace('<', '|')
    line = line.replace('/', '')
    line = line.replace('>', '|')
    a = line.split('|')
    try:
        dum = a[2]
    except IndexError:
        dum = 'ERROR'
    return dum


def tag_to_value(n):
    """
        converte a tag para um string
        procura xsi - alguns ficheiros tem xsi a seguir á tag
        coloca o > no lugar do xsi
        versão alterada da tag_to_string()
        permite manter a /
    """
    # TODO parse o xsi
    xsi = n.find(' xsi')
    if xsi >= 0:
        dum = n.find('>', xsi)
        n = n[0:xsi] + n[dum:]
    line = n.replace('<', '|')
    # line = line.replace('/', '')
    line = line.replace('>', '|')
    a = line.split('|')
    try:
        dum = a[2]
    except IndexError:
        dum = 'ERROR'
    return dum


if __name__ == '__main__':
    pass
