#!/usr/bin/env python
# -*- coding: utf-8 -*-
import pprint
import parameters as gl
import sqlite3
import sqlite_crud

def insert_header(head_dict):
    sql = '''insert into header (audit_file_version, company_id, tax_registration_number,tax_accounting_basis,
                         company_name, address_detail, city, postal_code, country, fiscal_year,
                         start_date, end_date, currency_code, date_created, tax_entity, product_company_tax_id,
                         software_certificate_number, product_id, product_version, telephone, email,
                         website,file_hash,file_name)
                         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)'''
    try:
        data = (head_dict['audit_file_version'],)
    except KeyError:
        data = ('1.04_01',)
    try:
        data += (head_dict['company_id'],)
        data += (head_dict['tax_registration_number'],)
        data += (head_dict['tax_accounting_basis'],)
        data += (head_dict['company_name'],)
        try:
            data += (head_dict['address_detail'],)
        except KeyError:
            head_dict['address_detail'] = 'Sem Morada'
            data += (head_dict['address_detail'],)
        try:
            data += (head_dict['city'],)
        except KeyError:
            head_dict['city'] = 'Sem Localidade'
            data += (head_dict['city'],)
        try:
            data += (head_dict['postal_code'],)
        except KeyError:
            data += ('0000-000',)
        try:
            data += (head_dict['country'],)
        except KeyError:
            data += ('PT',)
        data += (head_dict['fiscal_year'],)
        data += (head_dict['start_date'],)
        data += (head_dict['end_date'],)
        try:
            data += (head_dict['currency_code'],)
        except KeyError:
            data += ('EUR',)
        data += (head_dict['date_created'],)
        if head_dict ['tax_entity'] == '':
            head_dict ['tax_entity'] = 'Global'
        # varialvel global com o nome do estabelecimento 26-11-2025
        
        gl.GLOBAL_DICT ['tax_entity'] = head_dict ['tax_entity']
        data += (head_dict['tax_entity'],)
        data += (head_dict['product_company_tax_id'],)
        try:
            data += (head_dict['software_certificate_number'],)
        except KeyError:
            gl.GLOBAL_DICT ['software_certificate_number'] = 0
            data += ('NO CERTIFICATE NUMBER',)
        data += (head_dict['product_id'],)
        data += (head_dict['product_version'],)
        try:
            data += (head_dict['telephone'],)
        except KeyError:
            data += ('',)
        try:
            data += (head_dict['email'],)
        except KeyError:
            data += ('',)
        try:
            data += (head_dict['website'],)
        except KeyError:
            data += ('',)
        data += (head_dict['file_hash'],)
        data += (head_dict['file_name'],)
    except KeyError as e:
        # print('-' * 40)
        # print('SQL ERROR')
        # print('     #insert_header:', str(e))
        # gl.GLOBAL_DICT['error'] = 'ERROR @insert_header: ' + str(e)
        # pprint.pp(head_dict)
        # print('-' * 40)
        exit (93)
        return False

    sqlite_crud.execute_query(sql, data)
    return True


def insert_customers(customer_dict):
    sql = ''' INSERT OR IGNORE INTO customers (customer_id, account_id, customer_tax_id, company_name, address_detail, city,
                              postal_code, country, self_billing_indicator)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);'''
    data = (customer_dict['customer_id'],)
    data += (customer_dict['account_id'],)
    data += (customer_dict['customer_tax_id'],)
    data += (customer_dict['company_name'],)
    try:
        data += (customer_dict['address_detail'],)
    except KeyError:
        data += ('ERRO NA TAG address_detail',)
    try:
        data += (customer_dict['city'],)
    except KeyError:
        data += ('ERRO NA TAG city',)
    try:
        data += (customer_dict['postal_code'],)
    except KeyError:
        data += ('ERRO NA TAG postal_code',)
    if len(customer_dict['country']) > 2:
        data += ('PT',)
    else:
        data += (customer_dict['country'],)
    data += (customer_dict['self_billing_indicator'],)

    sqlite_crud.execute_query(sql, data)


def insert_product(product_dict):
    sql = '''INSERT OR IGNORE INTO products ( product_type, product_code, product_company_tax_id, product_description,
                             product_group, product_id, product_number_code, product_version)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?);'''
    data = (product_dict['product_type'],)
    data += (product_dict['product_code'],)
    data += (None,)
    data += (product_dict['product_description'],)
    try:
        data += (product_dict['product_group'],)
    except KeyError:
        data += ('ND',)

    data += (None,)
    data += (product_dict['product_number_code'],)
    data += (None,)
    sqlite_crud.execute_query(sql, data)


def insert_stock_count(stock_dict):
    """insere a contagem de stock nos inventários"""
    error = False
    sql = '''INSERT OR IGNORE INTO stock_lines ( product_category, product_code, product_description,
                             product_number_code, closing_stock_quantity, unit_of_measure,closing_stock_value)
             VALUES (?, ?, ?, ?, ?, ?, ?);'''
    data = ()
    try:
        data += (stock_dict['product_category'],)
    except KeyError:
        error = True
    try:
        data += (stock_dict['product_code'],)
    except KeyError:
        error = True
    try:
        data += (stock_dict['product_description'],)
    except KeyError:
        error = True

    try:
        data += (stock_dict['product_number_code'],)
    except KeyError:
        error = True
    try:
        data += (stock_dict['closing_stock_quantity'],)
    except KeyError:
        error = True
    try:
        data += (stock_dict['unit_of_measure'],)
    except KeyError:
        error = True
    try: # não eixste na versão 1.02
        data += (stock_dict['closing_stock_value'],)
    except KeyError:
        data += (0.0,)
    if error:
        pass
    else:
        sqlite_crud.execute_query(sql, data)

def sql_data_to_list_of_dicts(select_query, data):
    """Returns data from an SQL query as a list of dicts."""
    try:
        con = sqlite3.connect(gl.DATABASE)
        con.row_factory = sqlite3.Row
        things = con.execute(select_query, data).fetchall()
        unpacked = [{k: item[k] for k in item.keys()} for item in things]
        return unpacked
    except Exception as e:
        # print(f"Failed to execute. Query: {select_query}\n with error:\n{e}")
        return []
    finally:
        con.close()

if __name__ == "__main__":
    pass
