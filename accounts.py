from openpyxl.styles import Font
import openpyxl
from openpyxl.styles.borders import Border, Side
from openpyxl.styles import PatternFill

import parameters as gl
import saft
import scripts
import sqlite_crud


def get_account(file_pointers):

    flag = False
    account_list = []
    account_dict = {}
    for p_line in range(file_pointers['accounts'][0], file_pointers['accounts'][1]):
        a = ''
        n = gl.SAFT_FILE_DATA[p_line]
        if n.find('<Account>') > -1:
            flag = True
        else:
            if n.find('</Account>') > -1:
                flag = False
                account_list.append(account_dict_to_tuple(account_dict))
                account_dict = {}
            else:
                if flag:
                    account_dict.update(saft.tag_to_dict(n))

    sql = '''INSERT INTO accounts (account_id, account_description, opening_debit_balance, opening_credit_balance,
                     closing_debit_balance, closing_credit_balance, grouping_category, grouping_code, taxonomy_code)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)'''
    scripts.many(sql, account_list)
    # print('{:>14}'.format('CONTAS:'), '{:>6}'.format(len(account_list)))
    gl.GLOBAL_DICT['accounts'] = len(account_list)

    return len(account_list)


def account_dict_to_tuple(lines_dict):
    """
        convert o dicionario para um tuple
    """
    data = (lines_dict['account_id'],)
    data += (lines_dict['account_description'],)
    data += (lines_dict['opening_debit_balance'],)
    data += (lines_dict['opening_credit_balance'],)
    data += (lines_dict['closing_debit_balance'],)
    data += (lines_dict['closing_credit_balance'],)
    data += (lines_dict['grouping_category'],)
    try:
        data += (lines_dict['grouping_code'],)
    except KeyError:
        data += (None,)
    try:
        data += (lines_dict['taxonomy_code'],)
    except KeyError:
        data += (None,)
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
    sheet = gl.workbook.create_sheet('Contas')
    title_background = PatternFill(start_color='B4B6DC', end_color='B4B6DC', fill_type='solid')
    title_font = openpyxl.styles.Font(name='Verdana', size=8, bold=True, color='000000')
    money_format = '### ### ### ##0.00;[RED]-### ### ### ##0.00'
    qtd_format = '### ##0'
    center_align = openpyxl.styles.Alignment(horizontal='center', vertical='center')
    right_align = openpyxl.styles.Alignment(horizontal='right', vertical='center')
    wb_color = 'ffffcc'
    dotted_border = Border(left=Side(style='dotted'),
                     right=Side(style='dotted'),
                     top=Side(style='dotted'),
                     bottom=Side(style='dotted'))
    # get data
    line = 1
    col = 0  # 0=A
    colum_data = [('A', 'Conta', 15),
                  ('B', 'Nome', 40),
                  ('C', 'Saldo Devedor de Abertura', 10),
                  ('D', 'Saldo Credor de Abertura', 10),
                  ('E', 'Saldo Devedor de Fecho', 10),
                  ('F', 'Saldo Credor de Fecho', 10),
                  ('G', 'Categoria', 5),
                  ('H', 'Grupo', 8),
                  ('I', 'Taxonomia', 5)
                  ]

    # cria as colunas
    for cc in colum_data:
        col = cc[0]
        sheet.column_dimensions[col].width = cc[2]  # width
        sheet[cell()].font = title_font
        sheet[cell()].alignment = center_align
        sheet[cell()].fill = title_background
        sheet[cell()] = cc[1]
    sheet.freeze_panes = 'A2'  # primeira linha+1 fixa
    sql = '''select *
            from accounts
            order by accounts.account_id '''
    customers = sqlite_crud.query_many(sql)
    line += 1
    col = 0
    for l in customers:  # lines_detail:
        col = 'A'  # A
        sheet[cell()] = l[0]
        col = 'B'
        sheet[cell()] = l[1]
        col = 'C'
        if l[2] == 0:
            sheet[cell()] = '-'
            sheet[cell()].alignment = right_align
        else:
            sheet[cell()] = l[2]
            sheet[cell()].number_format = money_format
        col = 'D'
        if l[3] == 0:
            sheet[cell()] = '-'
            sheet[cell()].alignment = right_align
        else:
            sheet[cell()] = l[3]
            sheet[cell()].number_format = money_format
        col = 'E'
        if l[4] == 0:
            sheet[cell()] = '-'
            sheet[cell()].alignment = right_align
        else:
            sheet[cell()] = l[4]
            sheet[cell()].number_format = money_format
        col = 'F'
        if l[5] == 0:
            sheet[cell()] = '-'
            sheet[cell()].alignment = right_align
        else:
            sheet[cell()] = l[5]
            sheet[cell()].number_format = money_format

        col = 'G'
        sheet[cell()] = l[6]  # grouping catgeory
        col = 'H'
        sheet[cell()] = l[7]  # grouping code
        col = 'I'
        sheet[cell()] = l[8]  # credit_notes

        line += 1

    for rows in sheet.iter_rows(min_row=2, max_row=line-1, min_col=1, max_col=sheet.max_column):
        for cell in rows:
            if cell.row % 2:
                cell.fill = PatternFill(start_color=wb_color, end_color=wb_color, fill_type = "solid")
                cell.border = dotted_border

if __name__ == '__main__':
    pass
