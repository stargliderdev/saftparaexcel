#!/usr/bin/python
# -*- coding: utf-8 -*-
import parameters as gl
import sqlite_crud


def write_header_to_file(header):
    list_of_strings = [f'{key} : {header[key]}' for key in header]
    with open(gl.SAFT_PATH + gl.WORKING_DIR + '/' + header['tax_registration_number'] + '.txt',
              'w', encoding='utf-8') as my_file:
        [my_file.write(f'{st}\n') for st in list_of_strings]


def X_write(field, value):
    a = sqlite_crud.execute_query('''update header set ''' + field + ''' = ?''', (value,))
    return a


