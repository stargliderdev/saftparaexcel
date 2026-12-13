#!/usr/bin/env python
# -*- coding: utf-8 -*-


import parameters as gl


def get_value(text, limiter):
    a = text.find(limiter)
    b = text.rfind(limiter)
    return text[a+1:b]


def get_encoding(text):
    a = text.find('encoding')
    b = text.find(' ', a)
    if b == -1:
        b = text.find('?', a)
    if a == -1:
        return 'Windows-1252'
    else:
        dum = text[a:b].replace('\'', '"')
        return get_value(dum, '"')


def is_multidocumento(text):
    a = text.find('eFaturaMD')
    if a == -1:
        return False
    else:
        return True

def is_e_fatura(text):
    a = text.find('Setor')
    if a >= 0:
        return True
    a = text.find('Forncecedor')
    if a >= 0:
        return True
    return False

def is_saft(text):
    a = text.find('SAFTPT_1_')
    if a >= 0:
        return True
    else:
        a = text.find('StandardAuditFile-Tax')
        if a >= 0:
            return True
        else:
            a = text.find('Tax:AO')
            if a >= 0:
                return True
            return False

def is_inventario(text):
    a = text.find('StockFile')
    if a >= 0:
        return True
    return False

def find_file_type(path_to_file):
    # não utilizado nesta versão 28JUN2026
    with open(path_to_file, "rb") as file:
        data = file.read(4097)
    dum = str(data)
    file_type_dic = dict()
    file_type_dic['encoding'] = get_encoding(dum)
    file_type_dic['multidocument'] = is_multidocumento(dum)
    file_type_dic['e-fatura'] = is_e_fatura(dum)
    file_type_dic['stock'] = is_inventario(dum)
    file_type_dic['saft'] = is_saft(dum)
    gl.GLOBAL_DICT['encoding'] = file_type_dic['encoding']
    return file_type_dic


if __name__ == '__main__':
    pass


