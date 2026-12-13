import sqlite3
import parameters as gl

def query_output(sql,data=None):
    conn = sqlite3.connect(gl.DATABASE)  
    cursor = conn.cursor()
    if data == None:
        cursor.execute(sql)  
    else:
        cursor.execute(sql,data)  
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows