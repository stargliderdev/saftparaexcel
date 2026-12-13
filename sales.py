import datetime
import uuid
import openpyxl
from openpyxl.styles import Font
from openpyxl.styles import PatternFill
from openpyxl.comments import Comment
from openpyxl.styles.borders import Border, Side

import lib_sqlite
import parameters as gl
import saft
import sqlite_crud
import scripts
import stdio


def get_sales_invoice(file_pointers):
    """
        insere facturas na base de dados
    """
    n = file_pointers['sales_invoices'][0]
    flag = False
    ini = 0
    invoice_count = 0
    while n <= file_pointers['sales_invoices'][1]:
        line = gl.SAFT_FILE_DATA[n]
        line = line.strip()
        """ get header """
        if line.find('<InvoiceNo>') > -1:
            ini = n
            flag = True
        if flag:
            if line.find('</Invoice>') > -1:
                process_invoice(ini, n)
                invoice_count += 1
                flag = False
        n += 1
    # print('{:>14}'.format('VENDAS:'), '{:>6}'.format(invoice_count))
    stdio.write_field(invoice_count, '', '04')
    gl.GLOBAL_DICT['invoices'] = invoice_count

    return invoice_count

def process_invoice(start, end):
    """
        integra facturas
        testa gl.GLOBAL_DICT['products'] se for 0 então não tem artigos no saft e cria
        os artigos apartir da linha
    """
    header_dic = {}
    flag = False

    """ header """
    gl.INVOICE_HASH = str(uuid.uuid4())
    for n in gl.SAFT_FILE_DATA[start:end]:
        line = n
        if line.find('<InvoiceNo>') > -1:
            flag = True
            line = saft.invoice_no_to_dict(n)
        else:
            line = saft.tag_to_dict(n)
        if n.find('<Line>') > -1:
            break

        header_dic.update(line)
    try:
        a = header_dic['customer_id']
    except KeyError:
        header_dic['customer_id'] = 'N/D'
    insert_sales_header(header_dic)
    flag = False

    """ Lines """
    line_dict = {}
    sales_lines_list = []
    pointer = start
    while pointer <= end:
        n = gl.SAFT_FILE_DATA[pointer]
        if n.find('<Line>') > -1:
            line_dict = {'customer_id': header_dic ['customer_id'], 'originating_on': '', 'tax_entity': gl.GLOBAL_DICT ['tax_entity']}
        else:
            if n.find('</Line>') > -1:
                #  não é o fim, grava a linha e segue para a seguinte
                sales_lines_list.append(sales_line_to_tuple(line_dict))
            else:
                if n.find('<OrderReferences>') > -1:  #
                    org_doc = saft.tag_to_value(gl.SAFT_FILE_DATA[pointer + 1])  #
                    org_date = saft.tag_to_value(gl.SAFT_FILE_DATA[pointer + 2])  #
                    line_dict.update({'originating_on': line_dict['originating_on'] + org_doc + '|' + org_date + ';'})  #
                    pointer += 2  #
                else:
                    line_dict.update(saft.tag_to_dict(n))
            if n.find('<DocumentTotals>') > -1:
                start = pointer
                break
        pointer +=1
    sql = '''INSERT INTO sales_lines ( line_number, product_code, product_description,
                                unit_of_measure, unit_price, tax_point_date, description, 
                                amount,credit_amount,debit_amount, quantity, tax_type,
                                tax_country_region, tax_code, tax_percentage, settlement_amount,
                                tax_exemption_reason, tax_exemption_code,originating_on,order_date,
                                customer_id, invoice_hash, tax_entity,tax_registration_number )
               VALUES (?, ?, ?, ?, 
               ?,?,?,?, 
               ?,?,?,?, 
               ?,?,?,?, 
               ?,?,?,?,
               ?,?,?,?)'''
    scripts.many(sql, sales_lines_list)
    flag = False
    """ footer """
    footer_dic = {}
    for pointer in range(start, end):
        n = gl.SAFT_FILE_DATA [pointer]
        if n.find('<TaxPayable>') > -1:
            flag = True
            footer_dic.update(saft.tag_to_dict(n))
        if flag:
            footer_dic.update(saft.tag_to_dict(n))
        if n.find('<SettlementDate>') > -1:
            break
    insert_sales_footer(footer_dic)


def insert_sales_header(header_dic):
    sql = '''INSERT INTO sales_header ( invoice_no, atcud, invoice_status, invoice_status_date,
                                 doc_status_source_id, source_billing, period, invoice_date,
                                 invoice_type, self_billing_indicator,source_id, 
                                 system_entry_date, customer_id, serie, number,
                                 invoice_hash)
            VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);'''
    data = (header_dic['invoice_no'],)
    try:
        data += (header_dic['at_cud'],)
    except KeyError:  # não tem atcud é muito antigo
        data += ('SEM ATCUD',)
    data += (header_dic['invoice_status'],)
    try:
        data += (stdio.remove_miliseconds(header_dic['invoice_status_date']),)
    except KeyError:
        data += ('0000-00-00T00:00:00',)
    try:
        data += (header_dic['source_id'],)
    except KeyError:
        data += ('N/D',)
    try:
        data += (header_dic['source_billing'],)
    except KeyError:
        data += ('P',)
    try:
        data += (header_dic['period'],)
    except KeyError:
        data += (0,)
    data += (header_dic['invoice_date'],)
    data += (header_dic['invoice_type'],)
    data += (header_dic['self_billing_indicator'],)
    try:
        data += (header_dic['source_id'],)
    except KeyError:
        data += ('N/D',)
    data += (stdio.remove_miliseconds(header_dic['system_entry_date']),)
    try:
        data += (header_dic['customer_id'],)
    except KeyError:
        data += ('N/D',)
    serie, number = saft.get_invoice_serie(header_dic['invoice_no'])
    data += (serie, number)
    data += (gl.INVOICE_HASH,)
    sqlite_crud.execute_query(sql, data)


def sales_line_to_tuple( line_dic):
    """ cria um tuple a partir do dicionario que posteriormente será adicionado a uma lista
    """
    data = (line_dic['line_number'],)
    try:
        data += (line_dic['product_code'],)
    except KeyError:
        data += ('Erro no codigo',)
    try:
        data += (line_dic['product_description'],)
    except KeyError:
        data += ('Erro na descrição',)
    data += (line_dic['unit_of_measure'],)
    data += (line_dic['unit_price'],)
    data += (line_dic['tax_point_date'],)
    try:
        data += (line_dic['description'],)
    except KeyError:
        data += ('Erro na descrição',)
    try:
        data += (line_dic['credit_amount'],)
        data += (line_dic['credit_amount'],)
        data += (0.0,)
        data += (line_dic['quantity'],)
    except KeyError:
        pass
    try:
        data += (float(line_dic['debit_amount']) * -1,)  # o campo amount tem um valor positivo ou negativo
        data += (0.0,)
        data += (float(line_dic['debit_amount']) * -1,)
        data += (float(line_dic['quantity']) * -1,)
    except KeyError:
        pass
    data += (line_dic['tax_type'],)
    data += (line_dic['tax_country_region'],)
    data += (line_dic['tax_code'],)
    try:
        data += (line_dic['tax_percentage'],)
    except KeyError:
        data += ('ND',)

    try:
        data += (line_dic['settlement_amount'],)
    except KeyError:
        data += (0.0,)
    try:
        data += (line_dic['tax_exemption_reason'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['tax_exemption_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['originating_on'],)
    except KeyError:
        data += (None,)
    try:
        data += (line_dic['order_date'],)
    except KeyError:
        data += (None,)
    data += (line_dic ['customer_id'],)
    data += (gl.INVOICE_HASH,)
    data += (gl.GLOBAL_DICT ['tax_entity'],)
    data += (gl.GLOBAL_DICT ['tax_registration_number'],)
       

    return data


def insert_sales_footer(footer_dic):
    sql = '''INSERT INTO sales_Footer ( tax_payable, net_total, gross_total, 
                                 settlement_date, payment_mechanism,payment_amount,payment_date,invoice_hash)
             VALUES (  ?, ?, ?, ?, ?,?,?,?);'''
    data = (footer_dic['tax_payable'],)
    data += (footer_dic['net_total'],)
    data += (footer_dic['gross_total'],)
    try:
        data += (footer_dic['settlement_date'],)
    except KeyError:
        data += ('1970-01-01',)
    try:
        data += (footer_dic['payment_mechanism'],)
    except KeyError:
        data += ('OU',)
    try:
        data += (footer_dic['payment_amount'],)
    except KeyError:
        data += (0.0,)
    try:
        data += (footer_dic['payment_date'],)
    except KeyError:
        data += ('1970-01-01',)
    data += (gl.INVOICE_HASH,)
    sqlite_crud.execute_query(sql, data)



def create_excel():
    """ insere as vendas no excel
        utiliza uma lista em memória
        no input
    """
    def cell():
        """
        cria a celula do excel, a partir da coluna da linha
        é comum em todas as rotinas de criação de folhas
        """
        return col + str(line)
    gl.CUSTOMER_TOTALS_DIC = {'credit': 0.0, 'debit': 0.0, 'invoices': 0, 'credit_notes': 0, 'balance': 0.0}
    sheet = gl.workbook.create_sheet('Documentos de Venda')
    wb_color = 'e3edfa'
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
                  ('K', 'Und.', 10),
                  ('L', 'P. Un.', 10),
                  ('M', 'Total s/', 10),
                  ('N', 'IVA', 10),
                  ('O', 'Total c/', 10),
                  ('P', 'Taxa IVA', 8),
                  ('Q', 'Data/Hora', 20, 'Data com hora ao segundo para criar mapas de horas'),
                  ('R', 'Cod. Isenção', 10, 'Código M dos motivos de isenção'),
                  ('S', 'Motivo Isenção', 35, 'Se isento'),
                  ('T', 'AT-CUD', 10, 'Se 0-0 é pré AT-CUD'),
                  ('U', 'Descrição Suplementar', 30, 'Pode ser igual ao nome do artigo'),
                  ('V', 'Documentos de Origem', 30, 'Documento(s) interno(s) que deu/deram origem a esta linha'),
                  ('W', 'M. Pagamento', 20, '''Metodos de Pagamento'''),
                  ('X', 'Familia', 20),
                  ('Y', 'Op. Fecho', 20, 'Operador de Fecho'),
                  ('Z', 'Pais', 20, 'Pais do Cliente'),
                  ('AA', 'Série', 20, 'Série do Documento'),
                  ('AB', 'Documento', 20, 'Numero do Documento dentro da Série'),
                  ('AC', 'Estado', 20, 'Estado do Documento A: Anulado, N: Normal'),
                  ('AD', 'Estabelecimento', 30, 'Estabelecimento'),
                  ('AE', 'NIF de Origem', 30, 'NIF que originou a linha')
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
    sql = ''' select invoice_no,sales_header.invoice_date,company_name,address_detail,city,postal_code,customer_tax_id,
                sales_lines.product_code, sales_lines.product_description, quantity, unit_of_measure, unit_price,
                  amount  ,
                  amount * (100 + tax_percentage )/100 - amount ,
                amount + (amount * (100 + tax_percentage )/100 - amount),
                tax_percentage,system_entry_date,tax_exemption_code, tax_exemption_reason, atcud,sales_lines.description,originating_on
                , payment_description, product_group, source_id, countrys.name, serie, number, sales_header.invoice_status, 
                sales_lines.tax_entity, sales_lines.tax_registration_number
            from sales_header
            inner join  sales_lines ON sales_lines.invoice_hash = sales_header.invoice_hash
            inner join sales_footer on sales_footer.invoice_hash = sales_header.invoice_hash
            inner join customers on sales_header.customer_id = customers.customer_id
            inner join products on sales_lines.product_code = products.product_code           
            inner join  countrys on customers.country=countrys.alpha_2
            left outer join  payments_mt on payments_mt.payment_name = sales_footer.payment_mechanism            
            order by system_entry_date asc; '''
    header_rows = lib_sqlite.query_output(sql)  # cabeçalhos
    header_rows.append('-')
    line += 1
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
        if ld[28] == 'A':  # é uma anulação
            sheet[cell()] = ld[9] * -1  # Quantidade negativa
        else:
            sheet[cell()] = ld[9]  # Quantidade
        sheet[cell()].number_format = qtd_format
        col = 'K'
        sheet[cell()] = ld[10]
        sheet[cell()].alignment = right_align
        col = 'L'
        if ld[28] == 'A':
            sheet[cell()] = ld[11] * -1
        else:
            sheet[cell()] = ld[11]
        sheet[cell()].number_format = money_format
        col = 'M'
        if ld[28] == 'A':
            sheet[cell()] = ld[12] * -1
        else:
            sheet[cell()] = ld[12]
        sheet[cell()].number_format = money_format
        col = 'N'
        if ld[28] == 'A':
            sheet[cell()] = ld[13] * -1
        else:
            sheet[cell()] = ld[13]
        sheet[cell()].number_format = money_format
        col = 'O'
        if ld[28] == 'A':
            sheet[cell()] = ld[14] * -1  # total com iva
        else:
            sheet[cell()] = ld[14]
        sheet[cell()].number_format = money_format
        col = 'P'
        if ld[28] == 'A':
            sheet[cell()] = ld[15] * -1
        else:
            sheet[cell()] = ld[15]
        sheet[cell()].number_format = money_format
        col = 'Q'
        sheet[cell()] = datetime.datetime.strptime(ld[16], '%Y-%m-%dT%H:%M:%S')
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
        col = 'AD'
        sheet[cell()] = ld[29]
        col = 'AE'
        sheet[cell()] = ld[30]
        
        line += 1
        
    cell_stack = ''
    cell_flag = True
    even = PatternFill(start_color=wb_color, end_color=wb_color, fill_type = "solid")
    odd = PatternFill(start_color='ffffff', end_color='ffffff', fill_type = "solid")
    for rows in sheet.iter_rows(min_row=2, max_row=line-1, min_col=1, max_col= sheet.max_column):
        a = rows[0].value
        if cell_stack == a:  # cell.value:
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


