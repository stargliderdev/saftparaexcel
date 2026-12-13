import datetime
import os
import uuid
import openpyxl
from openpyxl.styles import Font
from openpyxl.styles import PatternFill
from openpyxl.styles.borders import Border, Side
from openpyxl.comments import Comment
import lib_sqlite

import parameters as gl
import saft
import sqlite_crud
import stdio


def get_work_documents(file_pointers):
    """
        insere facturas na base de dados
    """
    n = file_pointers['working_documents'][0]
    flag = False
    ini = 0
    work_doc_count = 0
    while n <= file_pointers['working_documents'][1]:
        line = gl.SAFT_FILE_DATA[n]
        line = line.strip()
        """ get header """
        if line.find('<WorkDocument>') > -1:
            ini = n + 1
            flag = True
        if flag:
            if line.find('</WorkDocument>') > -1:
                process_work_documents(ini, n)
                work_doc_count += 1
                flag = False
        n += 1
    # print('{:>14}'.format('WORK DOCS:'), '{:>6}'.format(work_doc_count))
    stdio.write_field(work_doc_count, '','07')
    gl.GLOBAL_DICT['work_docs'] = work_doc_count
    return work_doc_count


def process_work_documents(start, end):
    """
        integra movimentos de stock
        testa gl.GLOBAL_DICT['products'] se for 0 então não tem artigos no saft e cria
        os artigos apartir da linha
    """
    header_dic = {}
    """ header """
    # gl.INVOICE_HASH = str(uuid.uuid4())
    for n in range(start, end):  #
        line = gl.SAFT_FILE_DATA[n]
        if line.find('<DocumentNumber>') > -1:
            header_dic.update(saft.document_no_to_dict(line))  # saft.invoice_no_to_dict(n)
        else:
            try:  # apanha um erro no ATCUD que fica em 3 linhas
                header_dic.update(saft.tag_to_dict(line))
            except ValueError:
                print('ERRO em stock_mov.py', 'VAR: line', repr(line))
                exit(1)
        if line.find('<Line>') > -1:
            break
    header_dic['document_hash'] = str(uuid.uuid4())
    insert_work_doc_header(header_dic)
    flag = False

    """ Lines """
    line_dict = {}

    for pointer in range(start, end):  # loop pelas linhas
        n = gl.SAFT_FILE_DATA[pointer]
        if n.find('<Line>') > -1:
            line_dict = {}
            line_dict['credit_amount'] = 0.0
            line_dict['debit_amount'] = 0.0
        else:
            if n.find('</Line>') > -1:
                #  grava a linha e segue para a seguinte
                insert_work_doc_lines(header_dic, line_dict)
            else:
                line_dict.update(saft.tag_to_dict(n))
            if n.find('<DocumentTotals>') > -1:
                start = pointer
                break

    flag = False
    """ footer """
    footer_dic = {}
    for pointer in range(start, end):
        n = gl.SAFT_FILE_DATA[pointer]
        if n.find('<TaxPayable>') > -1:
            flag = True
            footer_dic.update(saft.tag_to_dict(n))
        if flag:
            footer_dic.update(saft.tag_to_dict(n))
        if n.find('<SettlementDate>') > -1:
            break

    insert_work_doc_footer(footer_dic, header_dic)
    sql = 'update customers set working_doc = working_doc + ? where customer_id=?'
    sqlite_crud.execute_query(sql, (1, header_dic['customer_id']))


def insert_work_doc_header(header_dic):
    sql = '''insert into working_header (document_number, atcud, work_status, work_status_date, reason, source_id,         
                source_billing,  period, work_date, work_type, creator_source_id, 
                eacc_code, customer_id,
                system_entry_date, serie, number, working_doc  )
                values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?);'''
    data = (header_dic['document_number'],)
    try:
        data += (header_dic['at_cud'],)
    except KeyError:
        data += (None,)
    data += (header_dic['work_status'],)
    data += (header_dic['work_status_date'],)
    try:
        data += (header_dic['reason'],)
    except KeyError:
        data += (None,)
    data += (header_dic['source_id'],)
    data += (header_dic['source_billing'],)
    try:
        data += (header_dic['period'],)
    except KeyError:
        data += (None,)
    data += (header_dic['work_date'],)
    data += (header_dic['work_type'],)
    data += (header_dic['source_id'],)
    try:
        data += (header_dic['eacc_code'],)
    except KeyError:
        data += (None,)
    data += (header_dic['customer_id'],)
    data += (header_dic['system_entry_date'],)
    serie, number = saft.get_invoice_serie(header_dic['document_number'])
    data += (serie,number)
    data += (header_dic ['document_hash'],)
    sqlite_crud.execute_query(sql,data)


def insert_work_doc_lines(head_dic, line_dic):
    """ ao inserir a linha actualiza:
        o artigo
        o cliente
    """
    sql = '''INSERT INTO working_lines (line_number,         
                originating_on, order_date, product_code, product_description, quantity,            
                unit_of_measure, unit_price, tax_base, tax_point_date, reference, reason,              
                description, serial_number, amount,credit_amount, debit_amount, tax_type, tax_country_region,  
                tax_code, tax_percentage, tax_amount, tax_exemption_reason, tax_exemption_code, settlement_amount,   
                arc_no, iec_amount,          
                working_doc, tax_entity, tax_registration_number)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,
               ?,?)'''
    data = (line_dic['line_number'],)
    try:
        data += (line_dic['origination_on'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['order_date'],)
    except KeyError:
        data += (None,)
    data += (line_dic['product_code'],)
    data += (line_dic['product_description'],)
    data += (line_dic['quantity'],)
    data += (line_dic['unit_of_measure'],)
    data += (line_dic['unit_price'],)
    try:
        data += (line_dic['tax_base'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['tax_point_date'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['reference'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['reason'],)
    except KeyError:
        data += (None,)
    data += (line_dic['description'],)
    try:
        data += (line_dic['serial_number'],)
    except KeyError:
        data += (None,)

    if float(line_dic['credit_amount']) > 0:
        data += (float(line_dic['credit_amount']),)  # o campo amount tem um valor positivo ou negativo
        data += (float(line_dic['credit_amount']),)
        data += (0.0,)
    else:
        data += (float(line_dic['debit_amount']) * -1,)  # o campo amount tem um valor positivo ou negativo
        data += (0.0,)
        data += (float(line_dic['debit_amount']) * -1,)

    #  v1
    """try:
        data += (float(line_dic['debit_amount']) * -1,)  # o campo amount tem um valor positivo ou negativo
        data += (0.0,)
        data += (float(line_dic['debit_amount']) * -1,)
        print('- D', line_dic['debit_amount'])
    except KeyError:
        print('+ C', float(line_dic['credit_amount']))
        data += (float(line_dic['credit_amount']),)  # o campo amount tem um valor positivo ou negativo
        data += (float(line_dic['credit_amount']),)
        data += (0.0,)"""

    try:
        data += (line_dic['tax_type'],)
    except KeyError:
        data += ('IVA',)
    try:
        data += (line_dic['tax_country_region'],)
    except KeyError:
        data += ('PT',)
    try:
        data += (line_dic['tax_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['tax_percentage'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['tax_amount'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['tax_exemption_reason'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['tax_exemption_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['settlement_amount'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['arc_no'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['iec_amount'],)
    except KeyError:
        data += (None,)
    data += (head_dic ['document_hash'],)
    data += (gl.GLOBAL_DICT ['tax_entity'], gl.GLOBAL_DICT ['tax_registration_number'])
    sqlite_crud.execute_query(sql, data)

def insert_work_doc_footer(footer_dic, header_dic):
    sql = '''INSERT INTO working_footer ( tax_payable, net_total, gross_total, 
                                 working_hash)
             VALUES (  ?, ?, ?, ?);'''
    data = (footer_dic['tax_payable'],)
    data += (footer_dic['net_total'],)
    data += (footer_dic['gross_total'],)
    data += (header_dic['document_hash'],)
    sqlite_crud.execute_query(sql, data)


def create_excel():
    """ insere os working docs no excel
        utiliza uma lista em memória
        no input
    """

    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        é comum em todas as rotinas de criação de folhas
        """
        return col + str(line)

    # if master.read_field('invoices') > 50000:
    if gl.GLOBAL_DICT['invoices'] > 50000:
        print('mais de 50000 facturas')
        return False
    if gl.SALES:
        """é de venda não faz nada"""
        pass
    else:
        """é de contabilidade não cria a folha de documentos de trabalho"""
        return False
    gl.CUSTOMER_TOTALS_DIC = {'credit': 0.0, 'debit': 0.0, 'invoices': 0, 'credit_notes': 0, 'balance': 0.0}
    sheet = gl.workbook.create_sheet('Documentos de Trabalho')
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0.00;[RED]-### ##0.00'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')
    dotted_border = Border(left=Side(style='dotted'),
                     right=Side(style='dotted'),
                     top=Side(style='dotted'),
                     bottom=Side(style='dotted'))
    # cria as colunas
    line = 1
    col = 0
    # estrutura (texto da coluna, largura, comentário)
    # TODO inserir empregado de fecho
    colum_data = [('A', 'Numero', 15, 'Numero do Documento'),
                  ('B', 'Data', 15),
                  ('C', 'Cliente', 40),
                  ('D', 'Morada', 40),
                  ('E', 'Localidade', 15),
                  ('F', 'Codigo Postal', 10),
                  ('G', 'NIF', 10),
                  ('H', 'Código', 30),
                  ('I', 'Artigo', 35, 'A vermelho porque é negativo'),
                  ('J', 'Qtd.', 10, 'A vermelho porque é negativo'),
                  ('K', 'Und.', 5),
                  ('L', 'P. Un.', 10),
                  ('M', 'Total s/', 10),
                  ('N', 'IVA', 10),
                  ('O', 'Total c/', 10),
                  ('P', 'Taxa IVA', 8),
                  ('Q', 'Data/Hora', 20, 'Data com hora ao segundo para criar mapas de horas'),
                  ('R', 'Cod. Isenção', 10, 'Código M dos motivos de isenção'),
                  ('S', 'Motivo Isenção', 35, 'Se isento'),
                  ('T', 'AT-CUD', 10, 'Se 0-0 é pré AT-CUD'),
                  ('U', 'Descrição Suplementar', 30, 'Geralmente é igual ao nome do artigo'),
                  ('V', 'Doc. Origem', 30, 'Documento interno que deu origem e esta linha'),
                  ('W', 'Familia', 20),
                  ('X', 'Op. Fecho', 20, 'Operador de Fecho'),
                  ('Y', 'Pais', 20, 'Pais do Cliente'),
                  ('Z', 'Série', 20, 'Série do Documento'),
                  ('AA', 'Documento', 20, 'Numero do Documento dentro da Série'),
                ('AB', 'Estabelecimento', 30, 'Estabelecimento'),
                ('AC', 'NIF de Origem', 30, 'NIF que originou a linha')
                  ]
    # cria a linha de cabeçalho
    for cc in colum_data:
        col = cc[0]
        sheet.column_dimensions[col].width = cc[2]  # width
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = cc[1]
        #  adiciona comentário á celula
        try:
            sheet[cell()].comment = Comment(cc[3], 'SAF-t para Excel')  # comentario e utilizador
        except IndexError:
            pass
        # col += 1
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    sql = ''' select document_number,working_header.work_date,company_name,address_detail,city,postal_code,customer_tax_id,
                working_lines.product_code, working_lines.product_description, quantity, unit_of_measure, unit_price,
                  amount  ,
                  amount * (100 + tax_percentage )/100 - amount ,
                                  amount + (amount * (100 + tax_percentage )/100 - amount),
                tax_percentage,system_entry_date,tax_exemption_code, tax_exemption_reason, atcud,working_lines.description,originating_on
                ,  product_group, source_id, countrys.name, serie, number, working_lines.tax_entity, working_lines.tax_registration_number
            from working_header
            inner join  working_lines ON working_lines.working_doc = working_header.working_doc
            inner join working_footer on working_footer.working_hash = working_header.working_doc
            inner join customers on working_header.customer_id = customers.customer_id
            inner join products on working_lines.product_code = products.product_code
            inner join  countrys on country=countrys.alpha_2
            order by system_entry_date asc; '''
    header_rows = lib_sqlite.query_output(sql)  # cabeçalhos
    header_rows.append('-')
    line += 1
    # ------ insere as linhas da factura --------
    c_count = 0
    for n in range(0, len(header_rows) - 1):  # o loop é nos cabeçalhos
        ld = header_rows[n]
        col = 'A'
        sheet[cell()] = ld[0]
        col = 'B'
        sheet[cell()] = datetime.datetime.strptime(ld[1], '%Y-%m-%d')
        sheet[cell()].number_format = 'yyyy-mm-dd;@'
        col = 'C'
        sheet[cell()] = ld[2]
        col = 'D'
        sheet[cell()] = ld[3]
        col = 'E'
        sheet[cell()] = ld[4]
        col = 'F'
        sheet[cell()] = ld[5]
        col = 'G'
        sheet[cell()] = ld[6]
        col = 'H'
        sheet[cell()] = ld[7]
        col = 'I'
        sheet[cell()] = ld[8]
        col = 'J'
        sheet[cell()] = ld[9]
        sheet[cell()].number_format = qtd_format
        col = 'K'
        sheet[cell()] = ld[10]
        sheet[cell()].alignment = right_align
        col = 'L'
        sheet[cell()] = ld[11]
        sheet[cell()].number_format = money_format
        col = 'M'
        sheet[cell()] = ld[12]
        sheet[cell()].number_format = money_format
        col = 'N'
        sheet[cell()] = ld[13]
        sheet[cell()].number_format = money_format
        col = 'O'

        sheet[cell()] = ld[14]  # total com iva
        sheet[cell()].number_format = money_format
        col = 'P'
        sheet[cell()] = ld[15]
        sheet[cell()].number_format = money_format
        col = 'Q'
        # bug no ficheiro data com milisegundos ref:E2855C
        sheet[cell()] = datetime.datetime.strptime(ld[16][:18], '%Y-%m-%dT%H:%M:%S')
        col = 'R'
        sheet[cell()] = ld[17]
        col = 'S'
        sheet[cell()] = ld[18]
        col = 'T'
        sheet[cell()] = ld[19]
        col = 'U'
        sheet[cell()] = ld[20]
        col = 'V'
        sheet[cell()] = ld[21]
        col = 'W'
        sheet[cell()] = ld[22]
        col = 'X'
        sheet[cell()] = ld[23]
        col = 'Y'
        sheet[cell()] = ld[24]
        col = 'Z'
        sheet[cell()] = ld[25]
        col = 'AA'
        sheet[cell()] = ld[26]
        col = 'AB'
        sheet[cell()] = ld[27]
        col = 'AC'
        sheet[cell()] = ld[28]

        line += 1
    cell_stack = ''
    cell_flag = True
    even = PatternFill(start_color='e6ffff', end_color='e6ffff', fill_type = "solid")
    odd = PatternFill(start_color='ffffff', end_color='ffffff', fill_type = "solid")
    for rows in sheet.iter_rows(min_row=2, max_row=line-1, min_col=1, max_col= sheet.max_column):
        a = rows[0].value
        if cell_stack == a : #cell.value:
            pass
        else:
            cell_flag = not cell_flag
            cell_stack = a  # cell.value
        if cell_flag:
            fill_patern = even
        else:
            fill_patern = odd
        for cell in rows:
            cell.fill = fill_patern
            cell.border = dotted_border
    return True
