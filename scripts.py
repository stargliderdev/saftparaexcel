import sqlite3
import parameters as gl

def many(sql, data=None, debug=False):
    """grava uma lista de uma só vez"""
    try:
        conn = sqlite3.connect(gl.DATABASE, uri=True)
        cursor = conn.cursor()
        if debug:
            conn.set_trace_callback(print)
        cursor.executemany(sql, data)
        conn.commit()
        conn.close()
    except Exception as e:
        print("An exception occurred:", e)
        print('WRITE MANY ', sql)
        print('DATA', data)
        print('\nEND DUMP')
        exit(2)


def run_script(script_list, debug=False):
    """executa script apartir de uma lista de uma só vez"""
    try:
        for script in script_list:
            conn = sqlite3.connect(gl.DATABASE, uri=True)
            cursor = conn.cursor()
            if debug:
                conn.set_trace_callback(print)
            cursor.executescript(script)
            conn.commit()
            conn.close()
    except Exception as e:
        # print("\nAn exception occurred:", e)
        # print('WRITE EXECUTE SCRIPT \n', script)
        # log_crud.write_error('WRITE EXECUTE SCRIPT \n' + str(e) + script)
        exit(2)

