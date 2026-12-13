import sqlite_crud
import parameters as gl
from stdio import write_field


def create_from_sales():
    """ não existem artigos no SAF-t temos de cria-los apartir das vendas e dos
        só depois é que são calculados os stocks e as a CC dos clientes"""
    if gl.NO_DATABASE:
        pass
    else:
        sql = '''select distinct product_code, product_description \
                 from sales_lines \
                 order by product_code'''
        linhas_de_vendas = sqlite_crud.query_many(sql)
        gl.GLOBAL_DICT['products'] = len(linhas_de_vendas)
        # print('{:>14}'.format('CALC. ARTIGOS:'), len(linhas_de_vendas))
        write_field(len(linhas_de_vendas), '.CLI', '00000')
        for n in linhas_de_vendas:
            sql = '''INSERT \
            OR IGNORE  INTO products ( product_code, product_description,
                     product_group, product_number_code, product_type)
                     VALUES (?, ?, 'ND',?, 'P');'''
            sqlite_crud.execute_query(sql, (n[0], n[1], n[0]))
