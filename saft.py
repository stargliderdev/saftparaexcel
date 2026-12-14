from datetime import datetime, date
import re
import subprocess
import time
import accounts
import customers
import header
import journals
import parse_file
import products
import payments
import sales
import sqlite_crud
import stdio
import crud
import parameters as gl
import movements
import suppliers
import work_documents

def read_file(file_name):
    # v3 13-12-2026: lê bytes e escolhe o encoding que funciona.
    # Muitos SAF-T dizem windows-1252 no cabeçalho mas estão em UTF-8,
    # por isso tenta UTF-8 primeiro e só depois o encoding declarado.
    parse_file.find_file_type(file_name)
    with open(file_name, 'rb') as file:
        raw = file.read()
    declared = gl.GLOBAL_DICT.get('encoding') or 'utf-8'
    data = None
    for enc in ('utf-8-sig', declared, 'cp1252', 'latin-1'):
        try:
            data = raw.decode(enc)
            gl.GLOBAL_DICT['encoding'] = enc
            break
        except (UnicodeDecodeError, LookupError):
            continue
    if data is None:
        print('erro muito grave de carregamento do ficheiro #54')
        return False
    data = data.replace('\r\n', '\n').replace('\r', '\n')
    if '\n' not in data[1000: 2000]:
        # ficheiro numa só linha: parte por tags
        data = data.replace('><', '>\n<')
    lines = data.split('\n')
    with open(gl.WORKING_DIR + '00001.xml', 'w', encoding='utf-8') as f:
        for line in lines:
            f.write(f"{line}\n")
    gl.SAFT_FILE_DATA = lines
    return True

def read_file_old(file_name):
    print ('* Linting:', '{:<6}'.format('FALSE'))
    linting = 0
    # remove_ns(file_name)
    if linting > 0:  # falhou o liting
        print ('READ FILE ERROR: error on linting file: ' + str(linting))
        return False
    try:
        with open(file_name, encoding=gl.GLOBAL_DICT['encoding']) as f:
            gl.SAFT_FILE_RAW = f.readlines()
            gl.SAFT_FILE_DATA = []
    except (UnicodeDecodeError, LookupError):
        # print('Há um erro no encoding vou forçar UTF-8 ' )
        try:
            with open(file_name, encoding="utf-8") as f:
                gl.SAFT_FILE_RAW = f.readlines()
                gl.SAFT_FILE_DATA = []
        except UnicodeDecodeError:
            # print('erro muito grave de carregamento do ficheiro')
            stdio.write_error_to_file()
            # log_crud.write_error('erro muito grave de carregamento do ficheiro')
            return False
    gl.SAFT_FILE_DATA = gl.SAFT_FILE_RAW
    return True

def get_file_pointers():
    n = 0
    leng = len(gl.SAFT_FILE_DATA)
    header = [0, 0]
    master_files = [0, 0]
    # customers = [0, 0]
    # products = [0, 0]
    sales_invoices = [0, 0]
    working_documents = [0, 0]
    movement_of_goods = [0, 0]
    accounts = [0, 0]
    payments = [0, 0]
    general_ledger_entries = [0, 0]
    while n < leng:
        line = gl.SAFT_FILE_DATA[n]
        line = line.strip()
        if line.find('<Header') > -1:
            if line.find('<HeaderComment') > -1:  # saft antigos tem esta entrada
                pass
            else:
                header[0] = n + 1
        elif line.find('</Header>') > -1:
            header[1] = n
        if line.find('<MasterFiles') > -1:
            master_files[0] = n + 1
        elif line.find('</MasterFiles>') > -1:
            master_files[1] = n - 1
        if line.find('<SalesInvoices') > -1:
            sales_invoices[0] = n + 1
        elif line.find('</SalesInvoices>') > -1:
            sales_invoices[1] = n - 1
        if line.find('<WorkingDocuments') > -1:
            working_documents[0] = n + 1
        elif line.find('</WorkingDocuments>') > -1:
            working_documents[1] = n - 1
        if line.find('<MovementOfGoods') > -1:
            movement_of_goods[0] = n + 1
        elif line.find('</MovementOfGoods>') > -1:
            movement_of_goods[1] = n - 1
        elif line.find('<Payments') > -1:
            payments[0] = n + 1
        elif line.find('</Payments>') > -1:
            payments[1] = n - 1
        elif line.find('<WorkingDocuments') > -1:
            working_documents[0] = n + 1
        elif line.find('</WorkingDocuments>') > -1:
            working_documents[1] = n - 1
        elif line.find('<GeneralLedgerAccounts') > -1:
            accounts[0] = n + 1
        elif line.find('</GeneralLedgerAccounts>') > -1:
            accounts[1] = n - 1
        elif line.find('<GeneralLedgerEntries') > -1:
            general_ledger_entries[0] = n + 1
        elif line.find('</GeneralLedgerEntries>') > -1:
            general_ledger_entries[1] = n - 1
        n += 1
    d = {
        'header': header,
        'master_files': master_files,
        'sales_invoices': sales_invoices,
        'working_documents': working_documents,
        'movement_of_goods': movement_of_goods,
        'payments': payments,
        'accounts': accounts,
        'general_ledger_entries': general_ledger_entries
        }
    """aqui é definido se é de vendas, de contabilidade ou de ambos"""
    if (d['sales_invoices'] != [0,0] or d['payments'] != [0,0] or d['movement_of_goods'] != [0,0]
            or d['movement_of_goods'] != [0,0] or d['working_documents'] != [0,0]):
        """é SAF-t de vendas 
        passa a ser um SAF-t de vendas se tiver docs de trabalho ou docs de transport  2025-11-19
        """
        gl.SALES = True
    else:
        gl.SALES = False
    if d['general_ledger_entries'] != [0, 0]:
        """é SAF-t da contabilidade """
        gl.LEDGER = True
    else:
        gl.LEDGER = False
    if d['master_files'] != [0,0]:
        gl.MULTIDOCS = True
    gl.GLOBAL_DICT['sales'] = gl.SALES
    gl.GLOBAL_DICT['ledger'] = gl.LEDGER
    gl.GLOBAL_DICT['pointers'] = d
    return True, d

def get_header(file_pointers, file_name):
    """
        o dicionario tem de vir corregido com todos os erros
        sem espinhas
    """
    header_dict = {'file_hash':'0', 'file_name':file_name}
    for p_line in range(file_pointers['header'][0], file_pointers['header'][1]):
        n = gl.SAFT_FILE_DATA[p_line]
        header_dict.update(tag_to_dict(n))
    try:
        a = header_dict['website']
    except KeyError:
        header_dict['website'] = ''

    # limpa & amp;
    try:
        header_dict['company_name'] = header_dict['company_name'].replace('amp;', 'E')
    except Exception as e:
        # não tem company name, portanto não é um saft
        # print('Erro ', str(e),' #197')
        # import pprint
        # pprint.pprint(header_dict)
        # print('------------------')
        exit(205)
    try:
        header_dict['business_name'] = header_dict['business_name'].replace('amp;', 'E')
    except KeyError:
        header_dict['business_name'] = ''
    if crud.insert_header(header_dict):
        pass
    else:
        print('ERROR in SAF-t Field', __file__)
        return False

    gl.GLOBAL_DICT.update(header_dict)

    return True


def tag_to_dict(n, prefix=''):
    """
        uma das sub rotinas principais
        o prefixo é para as subtabelas com nas GT os prefixo sh_
        procura xsi - alguns ficheiros tem xsi a seguir á tag
        coloca o > no lugar do xsi o resto é igual
        cf. https://stackoverflow.com/questions/41035128/what-is-the-difference-between-xsd-and-xsi
    """
    # TODO parse o xsi
    xsi = n.find(' xsi')
    if xsi >= 0:
        dum = n.find('>', xsi)
        n = n[0:xsi] + n[dum:]
    """ cf. https://blog.finxter.com/replace-last-substring-occurrence-in-python-string/ """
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

def tag_to_dict_v1(n, prefix=''):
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
    # print('-----------')
    return dum


def ledger_tag_to_dict(n, prefix=''):

    xsi = n.find(' xsi')
    if xsi >= 0:
        dum = n.find('>', xsi)
        n = n[0:xsi] + n[dum:]
    line = n.translate(str.maketrans({'<': ':', '>': ':'}))
    line = line.replace('&amp;', '&')
    line = re.sub('</' + '(?!.*' + '</' + ')', ':', line, flags=re.DOTALL)
    # line = line.replace('>', '|')
    a = line.split(':')
    try:
        dum = {prefix + camel_to_snake(a[1]): a[2]}
    except IndexError:
        """ tem de devolver sempre um dicionário"""
        dum = {'error': str(n)}
    return dum



def invoice_no_to_dict(n):
    line = n.replace('<', '|')
    line = line.replace('/Invoice', 'Invoice')
    line = line.replace('>', '|')
    a = line.split('|')
    return {camel_to_snake(a[1]): a[2]}


def document_no_to_dict(n):
    line = n.replace('<', '|')
    line = line.replace('/DocumentNumber', 'DocumentNumber')
    line = line.replace('>', '|')
    a = line.split('|')
    return {camel_to_snake(a[1]): a[2]}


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
    return_code = subprocess.call("xmllint " + file_name + '.bak' + " --pretty 1 > " + file_name, shell=True)
    return return_code

def remove_ns(file_name):
    return_code = subprocess.call(["sed -i -e 's/ns://g' " + file_name], shell=True)
    return return_code


def get_atcud(at_cud):
    """ devolve o ATCUD se menos de tres 0-0, depois se não houver ATCUD ao gravar
    apanha a excepção e põe 0-0"""
    if len(at_cud) < 3:
        return '0-0'
    s = at_cud.replace('ATCUD:', '')
    s = s.strip()
    b = s.split('-')
    return b[0] + '-' + b[1]


def get_invoice_serie(s):
    """ convert o numero da factura para serie e numero retirando o prefixo"""
    dum = s.split(' ')
    try:
        dum = dum[1].split('/')
    except IndexError:
        dum = dum[0].split('/')

    return dum[0], int(dum[1])


def tag_to_string(n):
    """
        converte a tag para um string
        procura xsi - alguns ficheiros tem xsi a seguir á tag
        coloca o > no lugar do xsi
        o resto é igual
        cf. https://stackoverflow.com/questions/41035128/what-is-the-difference-between-xsd-and-xsi
    """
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


def saft_to_database(file_name):
    """
     esta é a rotina principal , daqui é tudo integrado na base de dados
    """
    if gl.NO_DATABASE:
         return True
    total_execution_time = 0
    start_time = time.time()
    flag, a = get_file_pointers()
    gl.FILE_POINTERS = a
    if get_header(a, file_name):  # não deu erro no header
        customers.get_customers(a)
        suppliers.get_suppliers(a)
        products.get_products(a)
        sales.get_sales_invoice(a)  # documentos de venda
        payments.get_payments(a)  # documentos de pagamentos
        movements.get_movements(a)
        work_documents.get_work_documents(a)
        """ contabilidade """
        if gl.LEDGER:
            """é  da contabilidade """
            print('SAFT DE CONTABILIDADE')
            accounts.get_account(a)
            journals.insert_jornals(a)

    else:
        return False

    end_time = time.time()
    total_execution_time = total_execution_time + end_time - start_time
    gl.GLOBAL_DICT['to_db_time'] = stdio.seconds_to_hours(total_execution_time)
    return True


def fill_header(file_pointers, file_name):
    """ é um multidocs por isso o header é gerado a zeros como no inventário"""
    header_dict = {}
    # calcula o hash
    h = stdio.calculate_hash(file_name)
    chk = sqlite_crud.query_one('select file_name from header where file_hash= ?', (h,))
    # compara o hash com o que está na base de dados
    if chk is None:
        header_dict['file_hash'] = h
        header_dict['file_name'] = file_name
    else:
        # se for o mesmo ficheiro retorna falso para seguir para outro/continuar
        return False

    for p_line in range(file_pointers['header'][0], file_pointers['header'][1]):
        n = gl.SAFT_FILE_DATA[p_line]
        header_dict.update(tag_to_dict(n))
    header_dict['company_name'] = 'Multidocumento'
    header_dict['business_name'] = 'Multidocumento'
    header_dict['website'] = 'N/D'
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
    header_dict['product_id'] = 'N/D'
    header_dict['product_version'] = 'N/D'
    header_dict['telephone'] = 'N/D'
    header_dict['email'] = 'N/D'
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
    header.write_header_to_file(header_dict)
    gl.GLOBAL_DICT.update(header_dict)
    return True

if __name__ == '__main__':
    print(tag_to_dict('</CompanyAddress>'))
