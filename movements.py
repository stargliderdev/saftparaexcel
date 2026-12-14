import uuid
import datetime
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


def get_movements(file_pointers):
    """
        insere movimentos de stock na base de dados
    """
    n = file_pointers['movement_of_goods'][0]
    flag = False
    ini = 0
    movements = 0
    while n <= file_pointers['movement_of_goods'][1]:
        line = gl.SAFT_FILE_DATA[n]
        line = line.strip()
        """ get header """
        if line.find('<StockMovement>') > -1:
            ini = n + 1
            flag = True
        if flag:
            if line.find('</StockMovement>') > -1:
                process_stock_mov(ini, n)
                movements += 1
                flag = False
        n += 1
    # print('{:>14}'.format('MOVEMENTS:'), '{:>6}'.format(movements))
    stdio.write_field(movements, '', '06')
    gl.GLOBAL_DICT['stock_movements'] = movements
    return movements

def process_stock_mov(start, end):
    """
        integra movimentos de stock
        testa gl.GLOBAL_DICT['products'] se for 0 então não tem artigos no saft e cria
        os artigos apartir da linha
    """
    header_dic = {}
    from_flag = False
    to_flag = False
    """ header """
    # gl.INVOICE_HASH = str(uuid.uuid4())
    for n in range(start, end):  #
        line = gl.SAFT_FILE_DATA[n]
        if line.find('<DocumentNumber>') > -1:
            header_dic.update(saft.document_no_to_dict(line))  # saft.invoice_no_to_dict(n)
        else:
            if line.find('<ShipFrom>') > -1:
                from_flag = True
            if line.find('</ShipFrom>') > -1:
                from_flag = False
            if line.find('<ShipTo>') > -1:
                to_flag = True
            if line.find('</ShipTo>') > -1:
                to_flag = False
            if from_flag == True:
                header_dic.update(saft.tag_to_dict(line, prefix='shf_'))
            elif to_flag == True:
                header_dic.update(saft.tag_to_dict(line, prefix='sht_'))
            else:
                try:  # apanha um erro no ATCUD que fica em 3 linhas
                    header_dic.update(saft.tag_to_dict(line))
                except ValueError:
                    # print('ERRO em stock_mov.py', 'VAR: line', repr(line))
                    exit(1)
        if line.find('<Line>') > -1:
            break
    header_dic['document_hash'] = str(uuid.uuid4())
    insert_stock_header(header_dic)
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
                insert_stock_lines(header_dic, line_dict)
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

    insert_stock_footer(footer_dic, header_dic)
    sql = 'update customers set stock_doc = stock_doc + ? where customer_id=?'
    try:
        sqlite_crud.execute_query(sql, (1, header_dic['customer_id']))
    except KeyError:
        pass  # é um fornecedor


def insert_stock_header(header_dic):
    sql = '''insert into movement_header (
       document_number, atcud, movement_status, movement_status_date, source_billing, period, 
    movement_date , movement_type , system_entry_date, transaction_id, customer_id ,supplier_id , source_id, eac_code, movement_comments, sht_delivery_id  ,
    sht_delivery_date, warehouse_id, location_id, sht_building_number, sht_street_name, sht_address_detail, sht_city,
    sht_postal_code , sht_region  , sht_country , shf_building_number, shf_street_name, shf_address_detail, shf_city ,
    shf_postal_code, shf_region , shf_country, movement_end__time, movement_start_time, at_doc_code_id,
    serie, number, document_hash)
                values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                        ;'''
    data = (header_dic['document_number'],)
    try:
        data += (header_dic['at_cud'],)
    except KeyError:
        data += ('n/d',)
    data += (header_dic['movement_status'],)
    data += (header_dic['movement_status_date'],)
    try:
        data += (header_dic['source_billing'],)
    except KeyError:
        data += ('n/d',)
    try:
        data += (header_dic['period'],)
    except KeyError:
        data += (0,)
    data += (header_dic['movement_date'],)
    data += (header_dic['movement_type'],)
    data += (header_dic['system_entry_date'],)
    try:
        data += (header_dic['transaction_id'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['customer_id'],)
    except KeyError:
        data += (None,)

    try:
        data += (header_dic['supplier_id'],)
    except KeyError:
        data += (None,)
    data += (header_dic['source_id'],)
    try:
        data += (header_dic['eac_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['movement_comments'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_delivery_id'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_delivery_date'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['warehouse_id'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['location_id'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_building_number'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_street_name'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_address_detail'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_city'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_postal_code '],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_region  '],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['sht_country '],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['shf_building_number'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['shf_street_name'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['shf_address_detail'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['shf_city '],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['shf_postal_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['shf_region '],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['shf_country'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['movement_end__time'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['movement_start_time'],)
    except KeyError:
        data += (None,)
    try:
        data += (header_dic['at_doc_code_id'],)
    except KeyError:
        data += (None,)
    serie, number = saft.get_invoice_serie(header_dic['document_number'])
    data += (serie, number)
    data += (header_dic ['document_hash'],)
    sqlite_crud.execute_query(sql,data)


def insert_stock_lines(head_dic, line_dic):
    """ ao inserir a linha actualiza:
        o artigo
        o cliente
    """
    sql = '''INSERT INTO movement_lines ( 
        line_number, origination_on, order_date , product_code, product_description , quantity , unit_of_measure ,
        unit_price, description , serial_number, debit_amount, credit_amount, tax_type,
        tax_country_region , tax_code, tax_percentage, tax_exemption_reason , tax_exemption_code,
        settlement_amount ,  arc_no, iec_amount,  
        document_hash,tax_entity, tax_registration_number
    )
               VALUES (?, ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)'''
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
    data += (line_dic['description'],)
    try:
        data += (line_dic['serial_number'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['debit_amount'],)
    except KeyError:
        data += (0.0,)
    try:
        data += (line_dic['credit_amount'],)
    except KeyError:
        data += (0.0,)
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
        data += (0.0,)
    try:
        data += (line_dic['arc_no'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['iec_amount'],)
    except KeyError:
        data += (None,)
    data += (head_dic ['document_hash'],)
    data += (gl.GLOBAL_DICT ['tax_entity'],)
    data += (gl.GLOBAL_DICT ['tax_registration_number'],)
    sqlite_crud.execute_query(sql, data)
    sqlite_crud.execute_query('''update products set stock_doc = stock_doc + ? where product_code = ? ''',
                              (line_dic ['quantity'], line_dic['product_code']))


def insert_stock_footer(footer_dic, header_dic):
    sql = '''INSERT INTO movement_footer ( tax_payable, net_total, gross_total, 
                                 document_hash)
             VALUES (  ?, ?, ?, ?);'''
    data = (footer_dic['tax_payable'],)
    data += (footer_dic['net_total'],)
    data += (footer_dic['gross_total'],)
    data += (header_dic['document_hash'],)
    sqlite_crud.execute_query(sql, data)


def create_excel():
    """ insere os movimentos docs no excel
        utiliza uma lista em memória
        no input
    """

    def cell():
        """
        cria a celula do excel, apartir da coluna da linha
        é comum em todas as rotinas de criação de folhas
        """
        return col + str(line)

    if gl.GLOBAL_DICT['invoices'] > 150000:
        print('mais de 150000 facturas')
        return False
    if gl.SALES:
        """é de venda não faz nada"""
        pass
    else:
        """é de contabilidade não cria a folha de documentos de trabalho"""
        return False
    gl.CUSTOMER_TOTALS_DIC = {'credit': 0.0, 'debit': 0.0, 'invoices': 0, 'credit_notes': 0, 'balance': 0.0}

    sheet = gl.workbook.create_sheet('Movimentação de Mercadorias')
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
    colum_data = [('A', 'Numero', 15, 'Numero do Documento'),
                  ('B', 'Data', 15),
                  ('C', 'Cliente', 40),
                  ('D', 'Morada', 40),
                  ('E', 'Localidade', 15),
                  ('F', 'Codigo Postal', 10),
                  ('G', 'NIF', 10),
                  ('H', 'Código', 30),
                  ('I', 'Artigo', 35, 'A vermelho porque é negativo'),
                  ('J', 'N/S', 35, 'Numero de Série'),
                  ('K', 'Qtd.', 10, 'A vermelho porque é negativo'),
                  ('L', 'Und.', 5),
                  ('M', 'P. Un.', 10),
                  ('N', 'Valor ', 10),
                  ('O', 'Taxa de IVA', 10),
                  
                  ('P', 'Data/Hora', 20, 'Data com hora ao segundo para criar mapas de horas'),
                  ('Q', 'Cod. Isenção', 10, 'Código M dos motivos de isenção'),
                  ('R', 'Motivo Isenção', 35, 'Se isento'),
                  ('S', 'AT-CUD', 10, 'Se 0-0 é pré AT-CUD'),
                  ('T', 'Descrição Suplementar', 30, 'Geralmente é igual ao nome do artigo'),
                  ('U', 'Familia', 20),
                  ('V', 'Op. Fecho', 20, 'Operador de Fecho'),
                  ('W', 'Pais', 20, 'Pais do Cliente'),
                  ('X', 'Série', 20, 'Série do Documento'),
                  ('Y', 'Documento', 20, 'Numero do Documento dentro da Série'),
                  ('Z', 'Estabelecimento', 30, 'Estabelecimento de Origem'),
                  ('AA', 'NIF de Origem', 30, 'NIF que originou a linha')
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
    sql = '''    
    select document_number,
               movement_header.movement_date,
               company_name,
               address_detail,
               city,
               postal_code,
               customer_tax_id,
               movement_lines.product_code,
               movement_lines.product_description,
               serial_number,
               quantity,
               unit_of_measure,
               unit_price,
               movement_lines.credit_amount,
               movement_lines.debit_amount,
               tax_percentage,
               system_entry_date,
               tax_exemption_code,
               tax_exemption_reason,
               atcud,
               movement_lines.description,
               product_group,
               source_id,
               countrys.name,
               serie,
               number,
               movement_lines.tax_entity,
               movement_lines.tax_registration_number
                from movement_header
                inner join  movement_lines ON movement_lines.document_hash= movement_header.document_hash
                inner join movement_footer on movement_footer.document_hash = movement_header.document_hash
                inner join customers on movement_header.customer_id = customers.customer_id
                inner join products on movement_lines.product_code = products.product_code
                inner join  countrys on country=countrys.alpha_2
                order by system_entry_date asc;'''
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
        sheet[cell()] = ld[2] # cliente
        col = 'D'
        sheet[cell()] = ld[3] # Morada
        col = 'E'
        sheet[cell()] = ld[4] # Localidade
        col = 'F'
        sheet[cell()] = ld[5] # CP
        col = 'G'
        sheet[cell()] = ld[6] # NIF
        col = 'H'
        sheet[cell()] = ld[7] # ar código
        col = 'I'
        sheet[cell()] = ld[8] # Art Desc
        col = 'J'
        sheet[cell()] = ld[9] # Quantidade
        sheet[cell()].number_format = qtd_format
        col = 'K'
        sheet[cell()] = ld[10] # unidade
        sheet[cell()].alignment = right_align
        col = 'L'
        sheet[cell()] = ld[11] # Total
        sheet[cell()].number_format = money_format
        col = 'M'

        sheet[cell()] = ld[12]
        sheet[cell()].number_format = money_format
        col = 'N'
        if ld[13] <= 0:
            sheet[cell()] = ld[14] * -1
        else:
            sheet[cell()] = ld[13]
        sheet[cell()].number_format = money_format
        col = 'O'
        sheet[cell()] = ld[15]  # total com iva
        sheet[cell()].number_format = money_format
        col = 'P'
        sheet[cell()] = ld[16]
        sheet[cell()].number_format = money_format
        col = 'Q'
        # bug no ficheiro data com milisegundos ref:E2855C
        sheet[cell()] = ld [17] #datetime.datetime.strptime(ld[16][:18], '%Y-%m-%dT%H:%M:%S')
        col = 'R'
        sheet[cell()] = ld [18]
        col = 'S'
        sheet[cell()] = ld[19]
        col = 'T'
        sheet[cell()] = ld[20]
        col = 'U'
        sheet[cell()] = ld[21]
        col = 'V'
        sheet[cell()] = ld[22]
        col = 'W'
        sheet[cell()] = ld[23]
        col = 'X'
        sheet[cell()] = ld[24]
        col = 'Y'
        sheet[cell()] = ld[25]
        col = 'Z'
        sheet[cell()] = ld[26]
        col = 'AA'
        sheet[cell()] = ld[27]

        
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

