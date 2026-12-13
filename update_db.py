#!/usr/bin/python
# -*- coding: utf-8 -*-
import parameters as gl
import sqlite_crud
import scripts


def customers():
    """operações finais sobre clientes, estatisticas, limpar cliente sem movimento etc"""
    sql = '''update customers
     set invoices =
    (select count(sales_header.customer_id) from sales_header
    where customers.customer_id = sales_header.customer_id and sales_header.invoice_type in ('FT', 'FS', 'FR','VD','TV')),
    credit_notes =
    (select count(sales_header.customer_id) from sales_header
    where customers.customer_id = sales_header.customer_id and sales_header.invoice_type in
        ('ND', 'NC', 'AA','DA','RP','RE', 'LD','CS', 'LD', 'RA')),
    credit = (select coalesce(sum(sales_lines.credit_amount), 0.0) from sales_lines where customers.customer_id = sales_lines.customer_id),
    credit_t = (select coalesce(sum(sales_lines.credit_amount * (100+ sales_lines.tax_percentage )/100), 0.0) from sales_lines where customers.customer_id = sales_lines.customer_id),
    debit = (select coalesce(sum(sales_lines.debit_amount), 0.0) from sales_lines where customers.customer_id = sales_lines.customer_id),
    debit_t = (select coalesce(sum(sales_lines.debit_amount * (100+ sales_lines.tax_percentage )/100), 0.0) from sales_lines where customers.customer_id = sales_lines.customer_id),
    reciptes=
    (select count(payment_header.customer_id) from payment_header
    where customers.customer_id = payment_header.customer_id ),
    invoice_pay =
        (select count(payment_lines.customer_id) from payment_lines
    where customers.customer_id = payment_lines.customer_id ),
    payments =
        (select coalesce(sum(payment_lines.credit_amount), 0.0) from payment_lines where customers.customer_id = payment_lines.customer_id),
    working_doc =
        (select count(working_header.customer_id) from working_header
        where customers.customer_id = working_header.customer_id ),
    stock_doc =
        (select count(movement_header.customer_id) from movement_header
        where customers.customer_id = movement_header.customer_id )'''
    sqlite_crud.execute_query(sql)
    # 24-11-2025
    # sql = '''update customers set balance = coalesce(customers.credit - (customers.debit), 0.0)'''
    sql = '''update customers set balance = coalesce(customers.credit + (customers.debit), 0.0)'''
    sqlite_crud.execute_query(sql)


def products():
    """ actuliza os produtos"""
    sql = []
    sql.append('''update products set stock_sale = (select coalesce(abs(sum(sales_lines.quantity)), 0.0) from sales_lines where credit_amount > 0 and products.product_code = sales_lines.product_code); ''')
    sql.append('''update products set stock_return = (select coalesce(sum(sales_lines.quantity),0.0)from sales_lines where debit_amount < 0 and products.product_code = sales_lines.product_code); ''')
    sql.append('''update products set stock_real =  coalesce(((stock_sale * -1) - stock_return),0.0); ''')
    sql.append('''update products set credit = (select coalesce(sum(sales_lines.credit_amount),0.0)from sales_lines where credit_amount >0 and products.product_code = sales_lines.product_code); ''')
    sql.append('''update products set credit_inc = (select coalesce(sum(sales_lines.credit_amount * (100+ sales_lines.tax_percentage )/100),0.0)from sales_lines where credit_amount >0 and products.product_code = sales_lines.product_code); ''')
    sql.append('''update products set debit = (select coalesce(sum(sales_lines.debit_amount),0.0)from sales_lines where debit_amount <0 and products.product_code = sales_lines.product_code); ''')
    sql.append('''update products set debit_inc = (select coalesce(sum(sales_lines.debit_amount * (100+ sales_lines.tax_percentage )/100),0.0)from sales_lines where debit_amount <0 and products.product_code = sales_lines.product_code); ''')
    sql.append('''update products set balance = credit+debit,  balance_inc = credit_inc+debit_inc; ''')
    sql.append('''update products set stock_real = 0, stock_return = 0 where product_type !='P';''')
    scripts.run_script(sql)


if __name__ == '__main__':
    pass