import sqlite3
import parameters as gl
import stdio


def execute_query(sql, data=None, debug=False):
    try:
        conn = sqlite3.connect(gl.DATABASE, uri=True)
        cursor = conn.cursor()
        if debug:
            conn.set_trace_callback(print)
        if data is None:
            cursor.execute(sql)
        elif type(data) is str:
            cursor.execute(sql, (data,))
        else:
            cursor.execute(sql, data)
        conn.commit()
        conn.close()
    except Exception as e:
        # print("An exception occurred:", e)
        # print('EXECUTE QUERY ', sql)
        # print('DATA', data)
        # print('\nEND DUMP')
        # envia em mail de fall back
        if gl.NO_MAIL == True:
            pass
        else:
            gl.GLOBAL_DICT['error'] = 'SQL error'
            gl.GLOBAL_DICT['mail_subject'] = 'ERRO: SQL execute_query on:' + gl.GLOBAL_DICT['working_dir']
            gl.GLOBAL_DICT['body_mail'] = "<pre> " + sql + "<br>" + str(data) + "<br>" + str(e) + "</pre>"
            stdio.write_error_to_file()
        exit(99)


def record_to_dict(sql):
    """ um registo para dicionario
    """
    conn = sqlite3.connect(gl.DATABASE, uri=True)
    cursor = conn.cursor()
    query = sql
    cursor.execute(query)
    records = cursor.fetchall()
    # Convert records to a list of dictionaries
    columns = [column[0] for column in cursor.description]
    record_dic = [dict(zip(columns, record)) for record in records]

    # Close the connection
    conn.close()
    try:
        dum = record_dic[0]
    except IndexError:
        # print()
        # print('ERRO NO record_to_dict')
        # print('   SQL:', sql)
        # exit(99)
        dum = {}
    return dum


def query_many(sql, data=None):
    xl = []
    try:
        conn = sqlite3.connect(gl.DATABASE, uri=True)
        if data is None:
            cur = conn.execute(sql)
        elif type(data) is str:
            cur = conn.execute(sql, (data,))
        else:
            cur = conn.execute(sql, data)
        for n in cur:
            xl.append(n)
        conn.close()
    except Exception as e:
        # print(e, '\n SQL-> ' + sql, '\n DATA '
        #                             '\n *** query_main #69 ***')
        # print('exit')
        exit()
    return xl


def query_one(sql, data=None):
    """ a
    """
    xl = []
    try:
        conn = sqlite3.connect(gl.DATABASE, uri=True)
        if data is None:
            cur = conn.execute(sql)
            xl = cur.fetchone()
        else:
            cur = conn.execute(sql, data)
            xl = cur.fetchone()
        conn.close()
    except Exception as e:
        # print(e, '\n SQL-> ' + sql, '\n DATA ',
        #       '\n *** query_main #98 ***\n',
        #       'DATABASE:',gl.DATABASE
        #       )
        # print('exit')
        exit()
    return xl


def clean_movements():
    """
    limpa os calculos acumulados
    """
    print('Limpa movimentos')
    sql = '''update products
            set price_min=0,  price_first_sale=NULL, stock_real=0,
            stock_return=0, stock_sale=0, credit = 0, debit = 0, balance = 0; '''
    execute_query(sql)
    sql = '''update customers set  credit = 0, debit = 0, invoices=0,
    credit_notes=0, balance = 0; '''
    execute_query(sql)


def col_names(sql):
    conn = sqlite3.connect(gl.DATABASE, uri=True)
    cursor = conn.cursor()
    cursor.execute(sql)
    colnames = [desc[0] for desc in cursor.description]
    return colnames


if __name__ == '__main__':
    pass
