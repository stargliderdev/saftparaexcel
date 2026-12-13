#!/usr/bin/python
# -*- coding: utf-8 -*-
SAFT_FILE_RAW = []
SAFT_FILE_DATA = []
INVOICE_HASH = ''
EXCEL = False
GLOBAL_DICT = {}
GLOBAL_DICT['invoices'] = 0
GLOBAL_DICT['payments'] = 0
GLOBAL_DICT['products'] = 0
GLOBAL_DICT['stock_movements'] = 0
GLOBAL_DICT['work_docs'] = 0
GLOBAL_DICT['tax_entity'] = ''

column_ref = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U',
              'V', 'W', 'X', 'Y', 'Z', 'AA', 'AB', 'AC', 'AD', 'AE', 'AF', 'AG', 'AH', 'AI', 'AJ', 'AK', 'AL', 'AM', 'AN',
              'AO', 'AP', 'AQ', 'AR', 'AS', 'AT', 'AU', 'AV', 'AW', 'AX', 'AY', 'AZ', 'BA', 'BB', 'BC', 'BD', 'BE', 'BF',
              'BG', 'BH', 'BI', 'BJ', 'BK', 'BL', 'BM', 'BN', 'BO', 'BP', 'BQ', 'BR', 'BS', 'BT', 'BU', 'BV', 'BW', 'BX',
              'BY', 'BZ', 'CA', 'CB', 'CC', 'CD', 'CE', 'CF', 'CG', 'CH', 'CI', 'CJ', 'CK', 'CL', 'CM', 'CN', 'CO', 'CP',
              'CQ', 'CR', 'CS', 'CT', 'CU', 'CV', 'CW', 'CX', 'CY', 'CZ', 'DA', 'DB', 'DC', 'DD', 'DE', 'DF', 'DG', 'DH', 'DI',
              'DJ', 'DK', 'DL', 'DM', 'DN', 'DO', 'DP', 'DQ', 'DR', 'DS', 'DT', 'DU', 'DV', 'DW', 'DX', 'DY', 'DZ']
CUSTOMER_TOTALS_DIC = {'credit': 0.0, 'debit': 0.0, 'invoices': 0, 'credit_notes': 0, 'balance': 0.0}
DEBUG = False

WORKING_DIR = ''
ROOT_PATH = ''
SPOOL_DIR = ''
SAFT_PATH = ''
SOURCE_PATH = ''
DATABASE = ''
WORKING_FILES: str = ''
COMPRESSED_FILE = []
JOURNAL_COUNT = 0
TRANSACTIONS_COUNTS = 0
TR_LINES_COUNT = 0
LEDGER = False
SALES = False
WATCHDOG_VERSION = '1.34'
MESSAGES_TO_EXCEL = ''  # mensagens a adicionar na ultima linha do excel
JSON_FILE = ''
"""variaveis que controlam o programa."""
NO_DATABASE = False
NO_MAIL = True
MULTIDOCS = True
FILE_POINTERS = []
CSS = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Title</title>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css?family=Sofia">
    <link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Open+Sans:ital,wght@0,300..800;1,300..800&family=PT+Sans:ital,wght@0,400;0,700;1,400;1,700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.7.2/css/all.min.css" integrity="sha512-Evv84Mr4kqVGRNSgIGL/F/aIDqQb7xQ2vcrdIwxfjThSH8CSR7PBEakCr51Ck+w+/U6swU2Im1vVX0SVk9ABhg==" crossorigin="anonymous" referrerpolicy="no-referrer" />

    <style>

 body {
  background-color: #ffffff;
    font-family: "PT Sans", sans-serif;
    font-size: 16px;
    font-weight: normal;
  color: #424242;
  margin-left: 10px;
}

.z {

}

a {
    color: #366bcc;
    text-decoration: none;
    font-weight: bold;
    margin-left: 5px;

}
pre {
    font-size: small;
}
i {
    color: #1823c7;
}
[class*="lab-"] {
    color: #070707;
    background: rgba(151, 177, 236, 0.97);
    font-family: "PT sans", sans-serif;
    font-size: 1rem;
    display: inline-block;
    width: 5rem;
    height: 20px;
    padding-left: 5px;
    /*margin-left: -5px;*/
    margin-bottom: 5px;
    /*padding-bottom: 5px;*/
}
.lab-left {
    text-align: left;
    width: 6rem;
    background: #ffffff;

}
.lab-right {
    text-align: right;
    width: 8rem;
}
.lab-data-left {
    text-align: left;
    width: 23rem;
    background: #FAFAFA;
    border: 1px solid #CCC;
}
.lab-data-right {
    text-align: right;
    width: 5rem;
    background: #FAFAFA;
    border: 1px solid #CCC;
}
.line {
  width: 25%;
  height: 0;
  border-bottom: 1px dotted #C4C4C4;
  margin: 3px;
  display:inline-block;
}
 .line-gray {
  width: 15%;
  height: 0;
  border-bottom: 3px solid #C4C4C4;
  margin: 3px;
  display:inline-block;
}
 .row {
  display: flex;
}

.column {
  flex: 50%;
  padding: 4px;
  /*height: 300px; !* Should be removed. Only for demonstration *!*/
}
</style>

'''
