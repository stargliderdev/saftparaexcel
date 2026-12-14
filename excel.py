import os
import time

import openpyxl
from openpyxl.styles import Font

import accounts
import customers
import intro_sheet
import journals
import parameters as gl
import payments
import products

import e_factura
import sales
import stdio
import stock
import transactions
import work_documents
import movements
import suppliers


def create_workbook():
    gl.workbook = openpyxl.Workbook()
    # https://foss.heptapod.net/openpyxl/openpyxl/-/issues/920
    DEFAULT_FONT = {'name': 'Verdana', 'size': 8}
    gl.workbook.remove(gl.workbook.active)
    # Set format for all cells
    gl.workbook._named_styles['Normal'].font = Font(**DEFAULT_FONT)


def save_workbook():
    """ grava a folha mas calcula o nome antes"""
    xls_file_name = stdio.make_xls_file_name()
    gl.GLOBAL_DICT['excel_file'] = xls_file_name
    gl.GLOBAL_DICT['excel_path'] = xls_file_name  # caminho completo, usado pelo main.py
    gl.workbook.save(xls_file_name)


def sort_worksheets():
    """
        a ordem : Resumo, artigos, Clientes, Vendas, Mapa de Vendas
    """
    gl.workbook.active = 5  # the sheet index starts from 0 , hence 1 will select the second sheet ie xyz
    try:
        gl.workbook.move_sheet(gl.workbook.active, offset=-1)  # this wi
    except KeyError:
        pass
    #  erro se não tiver vendas 2025-11-19

    gl.workbook.active = 4  # the sheet index starts from 0 , hence 1 will select the second sheet ie xyz
    gl.workbook.move_sheet(gl.workbook.active, offset=-1)  # this wi
    gl.workbook.active = 3  # the sheet index starts from 0 , hence 1 will select the second sheet ie xyz
    gl.workbook.move_sheet(gl.workbook.active, offset=-1)  # this wi
    gl.workbook.active = 2  # the sheet index starts from 0 , hence 1 will select the second sheet ie xyz
    gl.workbook.move_sheet(gl.workbook.active, offset=-1)  # this wi
    gl.workbook.active = 1  # the sheet index starts from 0 , hence 1 will select the second sheet ie xyz
    gl.workbook.move_sheet(gl.workbook.active, offset=-1)  # this wi
    gl.workbook.active = 3  # the sheet index starts from 0 , hence 1 will select the second sheet ie xyz
    gl.workbook.move_sheet(gl.workbook.active, offset=-1)  # this wi
    gl.workbook.active = 2  # the sheet index starts from 0 , hence 1 will select the second sheet ie xyz
    gl.workbook.move_sheet(gl.workbook.active, offset=-1)  # this wi

    gl.workbook.active = 0  # the sheet index starts from 0 , hence 1 will select the second sheet ie xyz


def database_to_excel():
    """ cria o excel e grava o ficheiro
        não processa vendas com linhas se mais de 50000 facturas
        funciona para facturação, contabilidade e integrado
    """
    # print('{:>17}'.format('BUILD XLS...'))
    total_execution_time = 0
    start_time = time.time()
    create_workbook()
    intro_sheet.create_intro()
    sales.create_excel()
    payments.payments_excel()
    work_documents.create_excel()
    movements.create_excel()
    products.create_excel()
    customers.create_customers()
    accounts.create_excel()
    transactions.create_excel()
    journals.create_excel()
    suppliers.create_excel()

    if gl.LEDGER:
        # se for de contabilidade não ordena
        pass
    else:
        pass
    save_workbook()
    end_time = time.time()
    total_execution_time = total_execution_time + end_time - start_time
    # print('{:>14}'.format('FILE XLS:'), gl.GLOBAL_DICT['excel_file'][gl.GLOBAL_DICT['excel_file'].rfind('/')+1:])
    gl.GLOBAL_DICT['excel_file_size'] = os.path.getsize(gl.GLOBAL_DICT['excel_file'])
    gl.GLOBAL_DICT['excel_file'] = gl.GLOBAL_DICT['excel_file'][gl.GLOBAL_DICT['excel_file'].rfind('/')+1:]
    gl.GLOBAL_DICT['to_excel_time'] = stdio.seconds_to_hours(total_execution_time)


def e_factura_to_excel(file_xls):
    """ cria o excel e grava o ficheiro
        não processa vendas com linhas se mais de 50000 facturas
    """
    total_execution_time = 0
    start_time = time.time()
    create_workbook()
    e_factura.check_to_excel()
    save_workbook()
    gl.GLOBAL_DICT['excel_file_size'] = os.path.getsize(gl.GLOBAL_DICT['excel_file'])
    gl.GLOBAL_DICT['to_excel_time'] = stdio.seconds_to_hours(total_execution_time)

def e_factura_irs_excel(file_xls):
    """ cria o excel e grava o ficheiro
        não processa vendas com linhas se mais de 50000 facturas
    """
    total_execution_time = 0
    start_time = time.time()
    create_workbook()
    e_factura.irs_to_excel()
    save_workbook()
    gl.GLOBAL_DICT['excel_file_size'] = os.path.getsize(gl.GLOBAL_DICT['excel_file'])
    gl.GLOBAL_DICT['to_excel_time'] = stdio.seconds_to_hours(total_execution_time)


def stock_count_to_excel():
    """ cria o excel e grava o ficheiro
       inventário
    """
    total_execution_time = 0
    start_time = time.time()
    create_workbook()
    stock.stock_build_excel()
    intro_sheet.create_intro()

    save_workbook()
    dum_xls = gl.GLOBAL_DICT['excel_file']
    end_time = time.time()
    total_execution_time = total_execution_time + end_time - start_time
    # print('{:>14}'.format('FILE XLS:'), dum_xls[dum_xls.rfind('/') + 1:])
    gl.GLOBAL_DICT['excel_file'] = dum_xls[dum_xls.rfind('/') + 1:]
    gl.GLOBAL_DICT['excel_file_size'] = os.path.getsize(dum_xls)
    gl.GLOBAL_DICT['to_excel_time'] = stdio.seconds_to_hours(total_execution_time)




