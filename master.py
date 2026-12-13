#!/usr/bin/python
# -*- coding: utf-8 -*-
import parameters as gl
import sqlite_crud


def init():
    """
        vai buscar os dados as variaveis globais

    """
    sql = '''insert into master (root_path,working_dir,action, send_to_mails ) values (?,?,?,?) '''
    sqlite_crud.execute_query(sql, (gl.SAFT_PATH, gl.WORKING_DIR, gl.GLOBAL_DICT['action'], gl.GLOBAL_DICT['to_mails']))

def update(field, value):
    sql = '''update master set ''' + field + '= ?'
    sqlite_crud.execute_query(sql, (value, ))

def read_field(field):
    return sqlite_crud.query_one('''select ''' + field + ''' from master''')[0]
