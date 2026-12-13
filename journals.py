import html
import uuid

import openpyxl
from openpyxl.styles import Font
from openpyxl.styles import PatternFill
from openpyxl.comments import Comment
from openpyxl.styles.borders import Border, Side
import parameters as gl
import saft
import sqlite_crud


def insert_jornals(file_pointers):
    """
        insere os diarios, as transações e as linhas
    """
    gl.JOURNAL_COUNT = 0
    gl.TRANSACTIONS_COUNTS = 0
    gl.TR_LINES_COUNT = 0
    pointer_line = file_pointers['general_ledger_entries'][0]
    while pointer_line <= file_pointers['general_ledger_entries'][1]:
        """ subsitiui"""
        # for pointer_line in range(file_pointers['general_ledger_entries'][0], file_pointers['general_ledger_entries'][1]):
        n = gl.SAFT_FILE_DATA[pointer_line]
        flag = False
        if n.find('<Journal>') > -1:
            journal_start = pointer_line
            #  grava o diario
            pointer_line += 1
            journal_id = saft.tag_to_string(gl.SAFT_FILE_DATA[pointer_line])
            pointer_line += 1
            desc = saft.tag_to_string(gl.SAFT_FILE_DATA[pointer_line])
            sql = '''INSERT INTO journals (journal_id,description) VALUES (?, ?)'''
            sqlite_crud.execute_query(sql, (journal_id, desc))
            gl.JOURNAL_COUNT += 1
        if n.find('</Journal>') > -1:  # apanhou o fim do diario
            journal_end = pointer_line
            #  insere as transaoes e linhas
            transaction_insert(journal_start, journal_end, journal_id)

            #
        pointer_line += 1

    print('{:>14}'.format('DIARIOS:'), '{:>11}'.format(gl.JOURNAL_COUNT))
    print('{:>14}'.format('TRANSAÇÕES:'), '{:>11}'.format(gl.TRANSACTIONS_COUNTS))
    print('{:>14}'.format('LINHAS:'), '{:>11}'.format(gl.TR_LINES_COUNT))
    gl.GLOBAL_DICT['journals'] = gl.JOURNAL_COUNT
    gl.GLOBAL_DICT['transactions'] = gl.TRANSACTIONS_COUNTS
    gl.GLOBAL_DICT['tr_lines'] = gl.TR_LINES_COUNT

    return gl.JOURNAL_COUNT, gl.TRANSACTIONS_COUNTS, gl.TR_LINES_COUNT

def transaction_insert(start, end, journal_id):
    """insere transações e linhas"""
    flag = False
    in_transaction = False
    for n in range(start, end):
        the_line = gl.SAFT_FILE_DATA[n]
        if the_line.find('<Transaction>') > -1:
            in_transaction = True
            d = {}
            d.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n + 1]))
            d.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n + 2]))
            d.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n + 3]))
            d.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n + 4]))
            d.update(saft.ledger_tag_to_dict(gl.SAFT_FILE_DATA[n + 5]))
            d.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n + 6]))
            d.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n + 7]))
            d.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n + 8]))
            d.update(saft.tag_to_dict(gl.SAFT_FILE_DATA[n + 9]))
            # d['journal_id'] = journal_id
            # d['transaction_hash'] = str(str(uuid.uuid4()))
            gl.TRANSACTIONS_COUNTS += 1
            sql = '''insert into transactions (transaction_id,
                  period, transaction_date, source_id, description, doc_archival_number, transaction_type,
                  gl_posting_date, customer_id, supplier_id, journal_id
                  ) values (?,?,?,?,
                            ?,?,?,?,
                            ?,?,?)'''
            data = (d['transaction_id'],)
            data += (d['period'],)
            data += (d['transaction_date'],)
            try:
                data += (d['source_id'],)
            except KeyError:
                data += ('ERRO: source_id missing',)
            try:
                data += (d['description'],)
            except KeyError:
                print ('Erro em journals.py #97 sem descrição')
                print(d)
                exit (99)
            data += (d['doc_archival_number'],)
            data += (d['transaction_type'],)
            try:
                data += (d['gl_posting_date'],)
            except KeyError:
                data += (d['transaction_date'],)
            try:
                data += (d['customer_id'],)
            except KeyError:
                data += (0,)
            try:
                data += (d['supplier_id'],)
            except KeyError:
                data += (0,)
            data += (journal_id,)
            # data += (d['transaction_hash'],)
            sqlite_crud.execute_query(sql, data)
            line_pointer = [0, 0]

        if in_transaction:
            if the_line.find('<Lines>') > -1:
                line_pointer[0] = n
            if the_line.find('</Lines>') > -1:
                line_pointer[1] = n
                in_transaction = False

            if line_pointer[1] > 0:
                process_lines(line_pointer, d['transaction_id'])


def process_lines(lines_pointer, transaction_id):
    credit_pt = 0
    debit_pt = 0

    for n in range(lines_pointer[0], lines_pointer[1]):
        a = gl.SAFT_FILE_DATA[n]
        if a.find('<CreditLine>') > -1:
            credit_pt = n + 1
        if a.find('</CreditLine>') > -1:
            d = extract_line(credit_pt, n)
            insert_line(d, transaction_id)
            gl.TR_LINES_COUNT += 1
            credit_pt = 0
        if a.find('<DebitLine>') > -1:
            debit_pt = n + 1
        if a.find('</DebitLine') > -1:
            d = extract_line(debit_pt, n)
            insert_line(d, transaction_id)
            gl.TR_LINES_COUNT += 1
            debit_pt = 0


def extract_line(start, end):
    d = {}
    for n in range(start, end):
        a = gl.SAFT_FILE_DATA[n]
        d.update(saft.tag_to_dict(a))
    return d


def insert_line(d, transaction_id):
    sql = '''INSERT INTO transaction_lines (record_id, account_id,
    source_document_id, 
                system_entry_date,
                description, credit_amount, 
                debit_amount,
                transaction_id)
            VALUES (?,?,?,?,
                    ?,?,?,?);'''
    data = (d['record_id'],)
    data += (d['account_id'],)
    try:  # só existe nos clientes
        data += (d['source_document_id'],)
    except KeyError:
        data += (None,)
    data += (d['system_entry_date'],)
    data += (d['description'],)
    try:
        a = d['credit_amount']
        # try:
        #     data += (d['source_document_id'],)
        # except KeyError:
        #     data += (None,)
        data += (d['credit_amount'], None)
        data += (transaction_id,)
    except KeyError:
        # data = ( None, None, None, None, None)
        # data += (d['account_id'],)
        # try:
        #     data += (d['source_document_id'],)
        # except KeyError:
        #     data += (None,)
        data += (None, d['debit_amount'])
        data += (transaction_id,)

    sqlite_crud.execute_query(sql, data)


def jornal_dict_to_tuple(lines_dict):
    """
        convert o dicionario para um tuple
    """
    data = (lines_dict['journal_id'],)
    data += (lines_dict['description'],)
    data += (str(uuid.uuid4()),)

    return data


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

    def create_row_headers():
        """cria os cabeçalhos da folha"""
        title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
        title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
        center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
        colum_data = [('A', 'Identificador do diário', 15, 'Identificador do diário'),
                      ('B', 'Descrição do Diário', 10, 'Descrição do Diário'),
                      ('C', 'Chave única', 15, 'Chave única do movimento contabilístico'),
                      ('D', 'Periodo', 10, 'Periodo'),
                      ('E', 'Data do documento', 10, 'Data do documento'),
                      ('F', 'Utilizador', 8, 'Código do utilizador que registou o movimento'),
                      ('G', 'Descrição do Movimento', 19, 'Descrição do Movimento'),
                      ('H', 'Número de arquivo do documento', 10, 'Número de arquivo do documento'),
                      ('I', 'Tipificação', 8, 'Tipificação do movimento contabilístico'),
                      ('J', 'Data do movimento', 10, 'Data do movimento contabilístico'),
                      ('K', 'Linha', 10, 'Identificador do registo de linha'),
                      ('L', 'Código da conta', 15, 'Código da conta'),
                      ('M', 'Chave única', 15, 'Chave única da tabela de movimentos contabilísticos'),
                      ('N', 'Data do registo', 10, 'Data do registo do documento contabilístico'),
                      ('O', 'Descrição da linha', 25, 'Descrição da linha de documento'),
                      ('P', 'Crédito', 15, 'Valor a crédito'),
                      ('Q', 'Débito', 15, 'Valor a débito'),
                      ('R', 'Cliente', 47, 'Nome da empresa'),
                      ('S', 'Fornecedor', 47, 'Nome da empresa'),
                      ('T', 'Descrição da conta', 47, 'Descrição da conta'),
                      ('U', 'Categoria e tipo de conta', 10, 'Categoria e tipo de conta'),
                      ('V', 'Hierarquia da conta', 10, 'Hierarquia da conta'),
                      ('W', 'Código da conta', 8, 'Código de classificação da conta')]

        for cc in colum_data:
            col = cc[0]
            ccell = cc[0] + str(1)
            sheet[ccell].font = title_font
            sheet.column_dimensions[col].width = cc[2]  # width
            sheet[ccell].alignment = center_align
            sheet[ccell].fill = title_background
            sheet[ccell].comment = Comment(cc[3], 'SAF-t para Excel')
            sheet[ccell] = cc[1]
        """vai ao tuple da coluna"""
        sheet.freeze_panes = 'A2'  # primeira linha+1 fixa

    def make_zebra():
        """ coloriza em zebra """
        wb_color = 'e3edfa'
        cell_stack = ''
        cell_flag = True
        even = PatternFill(start_color=wb_color, end_color=wb_color, fill_type="solid")
        odd = PatternFill(start_color='ffffff', end_color='ffffff', fill_type="solid")
        try:
            for rows in sheet.iter_rows(min_row=2, max_row=line - 1, min_col=1, max_col=sheet.max_column):
                a = rows[2].value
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
        except NameError:
            gl.GLOBAL_DICT['mail_subject'] = 'Erro grave no ficheiro ao gerar o EXCEL' + gl.GLOBAL_DICT['working_dir']
            gl.GLOBAL_DICT['body_mail'] = 'make zebra' + html.saft_footer()
            if gl.NO_MAIL:
                print(gl.GLOBAL_DICT['mail_subject'])
                print(gl.GLOBAL_DICT['body_mail'])
            else:
                send_fallback_mail()
    if gl.LEDGER:
        """é de contabilidade  continua"""
        pass
    else:
        """é só de vendas não cria a folha"""
        sheet = gl.workbook.create_sheet('Diários')
        return

    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')
    dotted_border = Border(left=Side(style='dotted'),
                           right=Side(style='dotted'),
                           top=Side(style='dotted'),
                           bottom=Side(style='dotted'))
    # get data
    line = 1
    col = 0  # 0=A

    # cria as colunas
    sql = make_sql()

    journals = sqlite_crud.query_many(sql)
    line += 1
    MAX_LINES = 1000000
    SHEET_COUNT = -1
    SHEET_NEW = True
    # loop principal
    for ld in journals:  # lines_detail
        if SHEET_NEW:
            if SHEET_COUNT == -1:
                sheet = gl.workbook.create_sheet('Diários')
            else:
                sheet = gl.workbook.create_sheet('Diários ' + str(SHEET_COUNT))
                gl.MESSAGES_TO_EXCEL += 'O numero de linhas excede o maximo suportado pelo Excel de 1 048 576, foi criada outra folha.\n'
            SHEET_COUNT += 1
            create_row_headers()
            SHEET_NEW = False
        cnt = 0
        #  Identificador do diário
        col = 'A'
        sheet[cell()] = ld[0]
        #  Descrição do Diário
        col = 'B'
        sheet[cell()] = ld[1]
        #  Chave única do movimento contabilístico
        col = 'C'
        sheet[cell()] = ld[2]
        #  Periodo
        col = 'D'
        sheet[cell()].alignment = right_align
        sheet[cell()] = ld[3]
        #  Data do documento
        col = 'E'
        sheet[cell()] = ld[4]
        sheet[cell()].number_format = 'yyyy-mm-dd;@'
        #  Código do utilizador que registou o movimento
        col = 'F'
        sheet[cell()] = ld[5]
        #  Descrição do Movimento
        col = 'G'
        sheet[cell()] = ld[6]
        #  Número de arquivo do documento
        col = 'H'
        sheet[cell()] = ld[7]
        #  Tipificação do movimento contabilístico
        col = 'I'
        sheet[cell()] = ld[8]
        #  Data do movimento contabilístico
        col = 'J'
        sheet[cell()] = ld[9]
        sheet[cell()].number_format = 'yyyy-mm-dd;@'
        #  Identificador do registo de linha
        col = 'K'
        sheet[cell()] = ld[10]
        #  Código da conta
        col = 'L'
        sheet[cell()] = ld[11]
        #  Chave única da tabela de movimentos contabilísticos
        col = 'M'
        sheet[cell()] = ld[12]
        #  Data do registo do documento contabilístico
        col = 'N'
        sheet[cell()] = ld[13]
        #  Descrição da linha de documento
        col = 'O'
        sheet[cell()] = ld[14]
        #  Valor a crédito
        col = 'P'
        sheet[cell()].alignment = right_align
        sheet[cell()] = ld[15]
        sheet[cell()].number_format = money_format
        #  Valor a débito
        col = 'Q'
        sheet[cell()] = ld[16]
        sheet[cell()].number_format = money_format
        #  Nome da empresa
        col = 'R'
        sheet[cell()] = ld[17]
        #  Nome da empresa
        col = 'S'
        sheet[cell()] = ld[18]
        #  Descrição da conta
        col = 'T'
        sheet[cell()] = ld[19]
        #  Categoria e tipo de conta
        col = 'U'
        sheet[cell()] = ld[20]
        #  Hierarquia da conta
        col = 'V'
        sheet[cell()] = ld[21]
        #  Código de classificação da conta
        col = 'W'
        sheet[cell()].alignment = right_align
        sheet[cell()] = ld[22]

        line += 1
        if line > MAX_LINES:
            make_zebra()
            SHEET_NEW = True
            line = 2
    make_zebra()


def make_sql():
    """se não houver contas na contabilidade é o SQL proprio
    isto foi encontrado numa contabilidade e do SAP
    """
    if sqlite_crud.query_one('select count(account_id) from accounts')[0] > 0:
        sql = '''select
                   journals.journal_id as "Identificador do diário",
                   journals.description as "Descrição do Diário",
                   transactions.transaction_id as "Chave única do movimento contabilístico",
                   transactions.period as "Periodo",
                   transactions.transaction_date as "Data do documento",
                   transactions.source_id as "Código do utilizador que registou o movimento",
                   transactions.description as "Descrição do Movimento",
                   transactions.doc_archival_number "Número de arquivo do documento",
                   transaction_types.tr_type_name as "Tipificação do movimento contabilístico",
                   transactions.gl_posting_date as "Data do movimento contabilístico",
                    transaction_lines.record_id as "Identificador do registo de linha",
                   transaction_lines.account_id as "Código da conta",
                   transaction_lines.source_document_id as "Chave única da tabela de movimentos contabilísticos",
                   transaction_lines.system_entry_date as "Data do registo do documento contabilístico",
                   transaction_lines.description as "Descrição da linha de documento",
                   transaction_lines.credit_amount as "Valor a crédito",
                   transaction_lines.debit_amount as "Valor a débito",
                    customers.company_name as "Nome da empresa",
                   suppliers.company_name as "Nome da empresa",
                    accounts.account_description as "Descrição da conta",
                    grouping_category.gr_cat_name as "Categoria e tipo de conta",
                    accounts.grouping_code as "Hierarquia da conta",
                    accounts.taxonomy_code as "Código de classificação da conta"

                 from transactions
                inner join journals on journals.journal_id= transactions.journal_id
                inner join transaction_lines on transaction_lines.transaction_id=transactions.transaction_id
                inner join accounts on transaction_lines.account_id=accounts.account_id
                inner join transaction_types on transactions.transaction_type=transaction_types.tr_type_id
                inner join grouping_category on accounts.grouping_category= grouping_category.gr_cat_id
                     left outer join  customers on transactions.customer_id= customers.customer_id
                left outer join suppliers on transactions.supplier_id= suppliers.supplier_id
                    order by journals.journal_id, transactions.transaction_id,transaction_lines.record_id;'''

    else:
        sql = '''select
            journals.journal_id as "Identificador do diário",
            journals.description as "Descrição do Diário",
            transactions.transaction_id as "Chave única do movimento contabilístico",
            transactions.period as "Periodo",
            transactions.transaction_date as "Data do documento",
            transactions.source_id as "Código do utilizador que registou o movimento",
            transactions.description as "Descrição do Movimento",
            transactions.doc_archival_number "Número de arquivo do documento",
            transaction_types.tr_type_name as "Tipificação do movimento contabilístico",
            transactions.gl_posting_date as "Data do movimento contabilístico",
             transaction_lines.record_id as "Identificador do registo de linha",
            transaction_lines.account_id as "Código da conta",
            transaction_lines.source_document_id as "Chave única da tabela de movimentos contabilísticos",
            transaction_lines.system_entry_date as "Data do registo do documento contabilístico",
            transaction_lines.description as "Descrição da linha de documento",
            transaction_lines.credit_amount as "Valor a crédito",
            transaction_lines.debit_amount as "Valor a débito",
             customers.company_name as "Nome da empresa",
            suppliers.company_name as "Nome da empresa",
             'n/d' as "Descrição da conta",
             'n/d'  as "Categoria e tipo de conta",
             'n/d'  as "Hierarquia da conta",
             'n/d'  as "Código de classificação da conta"
        
                 from transactions
                 inner join journals on journals.journal_id= transactions.journal_id
                 inner join transaction_lines on transaction_lines.transaction_id=transactions.transaction_id
             --     inner join accounts on transaction_lines.account_id=accounts.account_id
                 inner join transaction_types on transactions.transaction_type=transaction_types.tr_type_id
             --     inner join grouping_category on accounts.grouping_category= grouping_category.gr_cat_id
                 left outer join  customers on transactions.customer_id= customers.customer_id
                 left outer join suppliers on transactions.supplier_id= suppliers.supplier_id
                     order by journals.journal_id, transactions.transaction_id,transaction_lines.record_id;'''
        gl.MESSAGES_TO_EXCEL += 'Não existem contas no ficheiro SAF-t'
    return sql


if __name__ == '__main__':
    pass
