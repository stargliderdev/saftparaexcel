import os
from pprint import pprint

import openpyxl
from openpyxl.styles import Font
from openpyxl.styles import numbers
from openpyxl.styles import Alignment
import parameters as gl
import sqlite_crud


def create_intro():
    """
    cria folha de introduça~com as estatisticas
    """

    files_count = sqlite_crud.query_many('select count(header_id) from header')[0][0]
    sheet = gl.workbook.create_sheet('SAF-t para Excel')
    # -------- styles --------
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')
    # ------------------------
    sheet.column_dimensions[gl.column_ref[0]].width = 30
    sheet.column_dimensions[gl.column_ref[1]].width = 50
    if files_count == 1:
        d = sqlite_crud.record_to_dict('''select * from header
        inner join tax_accounting_basis on header.tax_accounting_basis=tax_accounting_basis.tax_basis_id 
                                       inner join countrys on header.country=countrys.alpha_2 
                                       where header_id = 1''')
        # larguras
        sheet['A1'] = 'Empresa:'
        sheet['A1'].alignment = right_align
        sheet['B1'] = d['company_name']
        sheet['A2'] = 'Contribuinte:'
        sheet['A2'].alignment = right_align
        sheet['B2'] = d['tax_registration_number']
        sheet['B2'].number_format = numbers.FORMAT_TEXT
        sheet['A3'] = 'Morada:'
        sheet['A3'].alignment = right_align
        sheet['B3'] = d['address_detail']
        sheet['A4'] = 'Morada 2:'
        sheet['A4'].alignment = right_align
        sheet['B4'] = 'company_address REMOVER'
        sheet['A4'] = 'Localidade:'
        sheet['A4'].alignment = right_align
        sheet['B4'] = d['city']
        sheet['A5'] = 'Código Postal:'
        sheet['A5'].alignment = right_align
        sheet['B5'] = d['postal_code']
        sheet['A6'] = 'Pais:'
        sheet['A6'].alignment = right_align
        sheet['B6'] = d['name']
        sheet['A7'] = 'Telefone:'
        sheet['A7'].alignment = right_align
        sheet['B7'] = d['telephone']
        sheet['A8'] = 'e-mail:'
        sheet['A8'].alignment = right_align
        sheet['B8'] = d['email']
        sheet['A9'] = 'website:'
        sheet['A9'].alignment = right_align
        sheet['B9'] = d['website']
        sheet['A10'] = 'Versão do SAF-t:'
        sheet['A10'].alignment = right_align
        sheet['B10'] = d['audit_file_version']
        sheet['A11'] = 'Sistema Contabilistico:'
        sheet['A11'].alignment = right_align
        sheet['B11'] = d['tax_basis_name']
        sheet['A12'] = 'Ano Fiscal:'
        sheet['A12'].alignment = right_align
        sheet['B12'] = d['fiscal_year']
        sheet['B12'].number_format = numbers.FORMAT_TEXT
        sheet['A13'] = 'Data de inicio:'
        sheet['A13'].alignment = right_align
        sheet['B13'] = d['start_date']
        sheet['A14'] = 'Data de Fim:'
        sheet['A14'].alignment = right_align
        sheet['B14'] = d['end_date']
        sheet['A15'] = 'Criado a:'
        sheet['A15'].alignment = right_align
        sheet['B15'] = d['date_created']
        sheet['A16'] = 'Estabelecimento:'
        sheet['A16'].alignment = right_align
        sheet['B16'] = d['tax_entity']
        sheet['A17'] = 'Entidade Produtora do Software:'
        sheet['A17'].alignment = right_align
        sheet['B17'] = d['product_company_tax_id']
        sheet['A18'] = 'Certificado:'
        sheet['A18'].alignment = right_align
        sheet['B18'] = d['software_certificate_number']
        sheet['B18'].number_format = numbers.FORMAT_TEXT
        sheet['A19'] = 'Programa:'
        sheet['A19'].alignment = right_align
        sheet['B19'] = d['product_id']
        sheet['A20'] = 'Versão da Aplicação:'
        sheet['A20'].alignment = right_align
        sheet['B20'] = d['product_version']
        sheet['A21'] = 'Ficheiro Original:'
        sheet['A21'].alignment = right_align
        sheet['B21'] = os.path.basename(d['file_name'])
        if gl.LEDGER:
            sheet['B25'] = '''Este é um SAF-t de contabilidade.'''
        if gl.LEDGER and gl.SALES:
            sheet['B25'] = '''Este é um SAF-t vendas e de contabilidade.'''
        sheet['B26'] = gl.MESSAGES_TO_EXCEL
        sheet['B26'].alignment = Alignment(wrapText=True)
    else:
        #  é mais do que um ficheiro
        #  passa para modo tubular
        sheet['A1'] = 'Empresa'
        sheet['B1'] = 'Contribuinte'
        sheet['C1'] = 'Morada'
        sheet['D1'] = 'Localidade'
        sheet['E1'] = 'Código Postal'
        sheet['G1'] = 'Pais'
        sheet['H1'] = 'Telefone'
        sheet['I1'] = 'e-mail'
        sheet['J1'] = 'website'
        sheet['K1'] = 'Versão do SAF-t'
        sheet['L1'] = 'Sistema Contabilistico'
        sheet['M1'] = 'Ano Fiscal'
        sheet['N1'] = 'Data de inicio'
        sheet['O1'] = 'Data de Fim'
        sheet['P1'] = 'Criado a'
        sheet['Q1'] = 'Estabelecimento'
        sheet['R1'] = 'Entidade Produtora do Software'
        sheet['S1'] = 'Certificado'
        sheet['T1'] = 'Programa'
        sheet['U1'] = 'Versão da Aplicação'
        sheet['V1'] = 'Ficheiro'
        if gl.LEDGER:
            sheet['X1'] = '''SAF-t de contabilidade.'''
        if gl.LEDGER and gl.SALES:
            sheet['X1'] = '''SAF-t vendas e de contabilidade.'''
        line_ = 2
        header_records = sqlite_crud.query_many('select * from header')
        for n in header_records:
            d = sqlite_crud.record_to_dict('''select * from header
            inner join tax_accounting_basis on header.tax_accounting_basis=tax_accounting_basis.tax_basis_id inner join countrys on header.country=countrys.alpha_2 where header_id = ''' + str(n[0]))
            sheet['A' + str(line_)] = d['company_name']
            sheet['B' + str(line_)].number_format = '@' 
            sheet['B' + str(line_)] = d['tax_registration_number']
            sheet['C' + str(line_)] = d['address_detail']
            sheet['D' + str(line_)] = d['city']
            sheet['E' + str(line_)] = d['postal_code']
            sheet['G' + str(line_)] = d['name']
            sheet['H' + str(line_)] = d['telephone']
            sheet['I' + str(line_)] = d['email']
            sheet['J' + str(line_)] = d['website']
            sheet['K' + str(line_)] = d['audit_file_version']
            sheet['L' + str(line_)] = d['tax_basis_name']
            sheet['M' + str(line_)] = d['fiscal_year']
            sheet['N' + str(line_)] = d['start_date']
            sheet['O' + str(line_)] = d['end_date']
            sheet['P' + str(line_)] = d['date_created']
            sheet['Q' + str(line_)] = d['tax_entity']
            sheet['R' + str(line_)] = d['product_company_tax_id']
            sheet['S' + str(line_)] = d['software_certificate_number']
            sheet['T' + str(line_)] = d['product_id']
            sheet['U' + str(line_)] = d['product_version']
            sheet['V' + str(line_)] = os.path.basename(d['file_name'])
            if gl.LEDGER:
                sheet['X' + str(line_)] = '''SAF-t de contabilidade.'''
            if gl.LEDGER and gl.SALES:
                sheet['X' + str(line_)] = '''SAF-t vendas e de contabilidade.'''
            line_ += 1



if __name__ == '__main__':
    pass
