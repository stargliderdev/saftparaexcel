#!/usr/bin/python
# -*- coding: utf-8 -*-
import bz2
import re
import sys
import unicodedata
import glob
import hashlib
import json
import os
import datetime
import random
import shutil
import string
import tarfile
import zipfile
from os.path import basename
from operator import itemgetter

import gzip
import py7zr

import header
import parameters as gl
import sqlite_crud


def log_write(file_name, content):
    d = datetime.datetime.now().strftime("%Y.%b.%d %H:%M:?")
    with open(file_name, "a", encoding="utf-8") as myfile:
        myfile.write(d + ': ' + content + '\n')


def sort_files_by_last_modified(files):
    """ Given a list of files, return them sorted by the last
         modified times. """
    fileData = {}
    for fname in files:
        fileData[fname] = os.stat(fname).st_mtime
    fileData = sorted(list(fileData.items()), key=itemgetter(1))
    return fileData


def delete_file(path):
    if os.path.isfile(path):
        os.remove(path)


def file_ok(file):
    if os.path.exists(file):
        return True
    else:
        return False


def dir_ok(path, create=True):
    if os.path.isdir(path):
        pass
    else:
        if create:
            try:
                os.makedirs(path)
            except OSError:
                print('ERROR #59', path)

def last_file(path):
    files_by_date = sort_files_by_last_modified(path)
    if not files_by_date:
        toto = -1
    else:
        toto = files_by_date[0][0]
    return toto


def zip_file(filename):
    import gzip
    dum = filename + '.gz'
    dum = dum[:dum.rfind('.xml')]
    f_in = open(filename, 'rb')
    f_out = gzip.open(filename + '.gz', 'wb')
    f_out.writelines(f_in)
    f_out.close()
    f_in.close()
    if not file_ok(dum + '.gz'):
        os.rename(filename + '.gz', dum + '.gz', )
    return dum + '.gz'


# ---- descompressão: tudo vai para a pasta de trabalho (gl.WORKING_DIR) ----
DATA_EXT = ('.xml', '.csv')


def _extract_dir():
    d = os.path.join(gl.WORKING_DIR, '_extrair')
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    return d


def _collect(src_dir):
    """Move os .xml/.csv extraídos (de qualquer subpasta) para a pasta de trabalho.
    Ignora os ficheiros auxiliares do macOS (__MACOSX, ._nome)."""
    found = 0
    for root, dirs, files in os.walk(src_dir):
        if '__MACOSX' in root:
            continue
        for f in files:
            if f.startswith(('._', '!')) or not f.lower().endswith(DATA_EXT):
                continue
            base, ext = os.path.splitext(f)
            dest, k = os.path.join(gl.WORKING_DIR, f), 1
            while os.path.exists(dest):
                dest, k = os.path.join(gl.WORKING_DIR, f'{base}_{k}{ext}'), k + 1
            shutil.move(os.path.join(root, f), dest)
            found += 1
    shutil.rmtree(src_dir, ignore_errors=True)
    if not found:
        print('o ficheiro comprimido não tem nenhum .xml ou .csv')
    return found > 0


def un_zip_file(file_to_decompress):
    d = _extract_dir()
    try:
        with zipfile.ZipFile(file_to_decompress, 'r') as zip_ref:
            zip_ref.extractall(d)
    except zipfile.BadZipFile:
        print('não é um ficheiro zip')
        shutil.rmtree(d, ignore_errors=True)
        return False
    return _collect(d)


def un_7z_file(file_to_decompress):
    d = _extract_dir()
    try:
        with py7zr.SevenZipFile(file_to_decompress, mode='r') as seven7z:
            seven7z.extractall(path=d)
    except py7zr.exceptions.Bad7zFile:
        print('não é um ficheiro 7zip')
        shutil.rmtree(d, ignore_errors=True)
        return False
    return _collect(d)


def un_targz_file(file_to_decompress):
    """.tgz, .tar.gz, .tar.bz2"""
    d = _extract_dir()
    try:
        with tarfile.open(file_to_decompress) as tf:
            try:
                tf.extractall(d, filter='data')   # Python 3.12+: bloqueia caminhos perigosos
            except TypeError:
                tf.extractall(d)
    except tarfile.TarError:
        print('não é um ficheiro tar')
        shutil.rmtree(d, ignore_errors=True)
        return False
    return _collect(d)


def _single_file_name(file_to_decompress, suffix_len):
    """saft.xml.gz -> saft.xml ; saft.gz -> saft.xml"""
    name = os.path.basename(file_to_decompress)[:-suffix_len]
    if not name.lower().endswith(DATA_EXT):
        name += '.xml'
    return os.path.join(gl.WORKING_DIR, name)


def un_bzip_file(file_to_decompress):
    try:
        with bz2.BZ2File(file_to_decompress) as fr, \
                open(_single_file_name(file_to_decompress, 4), 'wb') as fw:
            shutil.copyfileobj(fr, fw)
    except OSError:
        print('não é um ficheiro bz2')
        return False
    return True


def un_gzip_file(file_to_decompress):
    try:
        with gzip.open(file_to_decompress) as fr, \
                open(_single_file_name(file_to_decompress, 3), 'wb') as fw:
            shutil.copyfileobj(fr, fw)
    except OSError:
        print('não é um ficheiro gzip')
        return False
    return True


def zip_file():  # Apagar
    compression = zipfile.ZIP_DEFLATED
    old_zip_file = gl.WORKING_FILE.replace('.xml', '.zip')
    head, tail = os.path.split(gl.WORKING_FILE)
    tail = tail.replace('.xml', '.zip')
    if file_ok(head + '/' + tail):
        os.rename(old_zip_file, head + '/old_' + tail)
    zf = zipfile.ZipFile(head + '/' + tail, mode='w')
    try:
        zf.write(gl.WORKING_FILE, arcname=basename(gl.WORKING_FILE), compress_type=compression)
    except Exception:
        print('erro')
    finally:
        zf.close()
    # print('COMPRESSED:', tail)


def decompress_file(file_to_check):
    """
            descompacta os ficheiros para a pasta de trabalho
            aceita .xml .csv .zip .7z .gz .bz2 .tgz .tar.gz .tar.bz2
    """
    ext = os.path.splitext(file_to_check)[1][1:].lower()
    if ext in ('xml', 'csv'):
        shutil.copy(file_to_check, gl.WORKING_DIR)
        a = True
    elif ext == '7z':
        a = un_7z_file(file_to_check)
    elif ext == 'zip':
        a = un_zip_file(file_to_check)
    elif ext == 'tgz' or (ext in ('gz', 'bz2') and tarfile.is_tarfile(file_to_check)):
        a = un_targz_file(file_to_check)
    elif ext == 'bz2':
        a = un_bzip_file(file_to_check)
    elif ext == 'gz':
        a = un_gzip_file(file_to_check)
    else:
        return False
    if not a:
        #  se houve um problema na descompactação devolve Falso
        return False
    for files in os.listdir(gl.WORKING_DIR):
        if files.find('!') >= 0:
            continue
        if files.lower().endswith(DATA_EXT):
            rename_file(gl.SAFT_PATH + gl.WORKING_DIR + files)
    return True


def rename_file(input_file):
    # só muda o nome do ficheiro, nunca as pastas (podem ter espaços, ex.: C:\Users\Ana Silva)
    folder, name = os.path.split(input_file)
    name = name.replace(' ', '_').replace(')', '_').replace('(', '_')
    dum = os.path.join(folder, name)
    if dum != input_file:
        os.replace(input_file, dum)
    return dum


def write_error_to_file():
    """ cria um ficheiro do erro"""
    list_of_strings = [f'{key} : {gl.GLOBAL_DICT[key]}' for key in gl.GLOBAL_DICT]
    with open(gl.SAFT_PATH + '/' + gl.GLOBAL_DICT['working_dir'] + '/' + 'ERROR' + '.txt', 'w', encoding='utf-8') as f:
        [f.write(f'{st}\n') for st in list_of_strings]


def calculate_hash(file_name):
    # BUF_SIZE is totally arbitrary, change for your app!
    BUF_SIZE = 65536  # lets read stuff in 64kb chunks!
    # md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    with open(file_name, 'rb') as f:
        while True:
            data = f.read(BUF_SIZE)
            if not data:
                break
            # md5.update(data)
            sha1.update(data)
    return sha1.hexdigest().upper()

def date_f(date_as_string):
    """
        formata um string de time stamp para o formato ano mes dia hora para ser utilizado na analise de horas
    """
    d = datetime.datetime.strptime(date_as_string, '%Y-%m-%dT%H:%M:%S')
    return datetime.date.strftime(d, "%Y-%m-%d %H:%M")


def read_ini():
    """ lê as configurações do sistema principal"""
    file_name = './etc/config.ini'

    lines = []
    try:
        f = open(file_name, "r")
        try:
            lines = f.readlines()
        finally:
            f.close()
    except Exception as e:
        print('error_read_config_file.txt', 'erro ao ler ini\n' + str(e))
        print('erro ao ler ini=>' + file_name + str(e))
    config_dict = {}
    for n in lines:
        dum = n.split('=')
        try:
            a = int(dum[1])
            config_dict[dum[0]] = a
        except ValueError:
            config_dict[dum[0]] = dum[1].rstrip()
    if config_dict['log'] == 'True':
        config_dict['log'] = True
    else:
        config_dict['log'] = False
    if config_dict['send_mail'] == 'True':
        config_dict['send_mail'] = True
    else:
        config_dict['send_mail'] = False
    if config_dict['excel'] == 'True':
        config_dict['excel'] = True
    else:
        config_dict['excel'] = False

    return config_dict


def print_str(text, value):
    """ não está a ser utilizada"""
    print('{:>10}'.format(text), end='')
    if type(value) == int:
        print('{:10d}'.format(value))
    else:
        print(str(value))


def date_diff(str_start, str_end):
    """ calcula os dias entre datas"""
    import datetime
    start = datetime.datetime.strptime(str_start, "%Y-%m-%d").date()
    end = datetime.datetime.strptime(str_end, "%Y-%m-%d").date()
    return (start - end).days


def mkdir(p):
    # Create the directory if it doesn't exist
    os.makedirs(p, exist_ok=True)


def write_json():
    with open(gl.GLOBAL_DICT['root_path'] + gl.GLOBAL_DICT['working_dir'] + '/result.json', 'w', encoding='utf-8') as fp:
        json.dump(gl.GLOBAL_DICT, fp)
    return True


def remove_miliseconds(text):
    a = text.find('.')
    if a > -1:
        return text[:a]
    return text


def read_version():
    try:
        with open('version.json') as f:
            data = json.load(f)
    except FileNotFoundError:
        with open('version.json', 'w') as f:
            json.dump(data, f)
    return data


def generate_hash_from_datetime(size=-1, start=0):
    """ gera um hash a partir do dia hora"""
    datetime_str = str(datetime.datetime.now())
    sha256_hash = hashlib.sha256()
    sha256_hash.update(datetime_str.encode('utf-8'))
    hashed_datetime = sha256_hash.hexdigest()
    if size == -1:
        pass
    else:
        hashed_datetime = hashed_datetime[start:start + size]
    return hashed_datetime.upper()


def save_json(file_path, d):
    """file_path o caminho completo com o nome
       d o dicionario
    """
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(d, f)


def load_json(file_path):
    try:
        with open(file_path, encoding='utf-8') as f:
            d = json.load(f)
    except FileNotFoundError:
        # print('Erro #335', os.path.basename(__file__))
        # print('file path')

        # print(file_path)
        exit(1)
    return d


def app_data_dir():
    """Pasta de dados quando a aplicação corre como executável (.exe / .app).
    Windows: %LOCALAPPDATA%\\SAF-t para Excel
    macOS:   ~/Library/Application Support/SAF-t para Excel
    Linux:   ~/.local/share/SAF-t para Excel"""
    name = 'SAF-t para Excel'
    if sys.platform.startswith('win'):
        base = os.environ.get('LOCALAPPDATA') or os.path.expanduser('~')
    elif sys.platform == 'darwin':
        base = os.path.expanduser('~/Library/Application Support')
    else:
        base = os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share')
    path = os.path.join(base, name)
    os.makedirs(path, exist_ok=True)
    return path


def get_paths():
    """ cria as variaveis dos caminhos principais """
    if getattr(sys, 'frozen', False):
        # executável PyInstaller: a pasta do programa é temporária ou só de leitura,
        # por isso tmp/, db/, excel/ e settings.json ficam na pasta de dados do utilizador
        a = app_data_dir()
    else:
        a = os.path.dirname(os.path.abspath(__file__))
    gl.ROOT_PATH = a
    gl.WORKING_DIR = os.path.join(gl.ROOT_PATH, 'tmp') + os.sep
    gl.DATABASE = os.path.join(gl.ROOT_PATH, 'db') + os.sep
    d = {'root_path': gl.ROOT_PATH,
         'database': gl.DATABASE,
         'saft_path': gl.SAFT_PATH}
    dir_ok(gl.WORKING_DIR)
    return d


def seconds_to_hours(bc):
    """converte segundo para horas"""
    m, s = divmod(bc, 60)
    h, m = divmod(m, 60)
    return "%d:%02d:%02d" % (h, m, s)

def make_file_error():
    pass


def make_xls_file_name():
    header_dict = sqlite_crud.record_to_dict('''select * from header where header_id = 1''')
    if header_dict['company_name'] == 'N/D':

        """inventário """
        z = gl.SAFT_PATH + gl.GLOBAL_DICT['working_dir'] + '/'
        z += 'Ficheiro de Inventario do NIF ' + str(header_dict['tax_registration_number']) + '-' + str(header_dict['fiscal_year'])
        z += '.xlsx'
    elif header_dict['fiscal_year'] == 0:
        if gl.GLOBAL_DICT['efatura'] == 'IRS':
            z = gl.SAFT_PATH + gl.GLOBAL_DICT['working_dir'] + '/' + 'Excel do CSV Deduções de e-Fatura.xlsx'
        else:
            z = gl.SAFT_PATH + gl.GLOBAL_DICT['working_dir'] + '/' + 'Excel do CSV Verificações de e-Fatura.xlsx'
    else:
        # ex.: Quinta da Terrincha - Sociedade Agrícola S.A 2026-01-01 a 2026-10-31.xlsx
        # grava na pasta excel/ (a pasta tmp/ é apagada em cada Run)
        clean = unicodedata.normalize('NFC', str(header_dict['company_name']))  # mantém os acentos
        clean = re.sub(r'[,/\\:*?"<>|]', '', clean).strip()
        clean = re.sub(r'\s+', ' ', clean)
        out_dir = os.path.join(gl.ROOT_PATH, 'excel')
        dir_ok(out_dir)
        z = os.path.join(out_dir, clean + ' ' + str(header_dict['start_date']) + ' a ' + str(header_dict['end_date']) + '.xlsx')

    return z


def delete_all_files(dir_where):
    files = glob.glob(dir_where + '/*')
    for f in files:
        if os.path.isdir(f):
            shutil.rmtree(f, ignore_errors=True)
        else:
            os.remove(f)

def read_file_as_string():
    with open('', encoding='Windows-1252') as file:
        data = file.read().replace('><', '>\r\n<')
    lines = data.split('\r\n')
    with open('', 'w') as f:
        for line in lines:
            # print (line)
            f.write(f"{line}\n")
    return data

def write_field(value, ext, name='00000'):
    filename = gl.WORKING_DIR + id_generator() + ext
    filename = gl.WORKING_DIR + name + ext
    f = open(filename, 'w', encoding='utf-8')
    # print(str(value), file=f)  # Python 3.x


def id_generator(size=6, chars=string.ascii_uppercase + string.digits):
    return ''.join(random.choice(chars) for _ in range(size))


if __name__ == '__main__':
    read_file_as_string()

