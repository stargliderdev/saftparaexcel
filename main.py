import os
import shutil
import sys
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import accounts
import artigos
import customers
import excel
import journals
import movements
import parameters as gl
import payments
import products
import saft
import sales
import settings
import sql_lite_init
import stdio
import suppliers
import ui_dialogs
import update_db
import work_documents

# linhas da tabela de progresso (nome mostrado)
ROWS = ['Clientes', 'Fornecedores', 'Artigos', 'Vendas', 'Pagamentos',
        'Docs Trabalho', 'Contas', 'Diarios', 'Transações', 'Linhas']


def resource_path(relative):
    """Caminho para ficheiros incluídos (assets/), também dentro do .exe do PyInstaller."""
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative)


class MyFrame(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('SAF-t para Excel')
        try:  # ícone da janela (e da Dock / barra de tarefas)
            self._icon = tk.PhotoImage(file=resource_path(os.path.join('assets', 'icon.png')))
            self.iconphoto(True, self._icon)
        except tk.TclError:
            pass
        self.files_list = []
        self.cnt = 0
        prefs = settings.load()
        # pasta do último SAF-T escolhido (só a pasta, não o ficheiro)
        self.last_xml_dir = prefs.get('last_xml_dir') or (
            os.path.dirname(prefs['last_xml']) if prefs.get('last_xml') else None)
        self.save_dir = prefs.get('last_save_dir')  # última pasta onde se gravou um Excel
        if self.save_dir and not os.path.isdir(self.save_dir):
            self.save_dir = None

        main = ttk.Frame(self, padding=5)
        main.pack(fill=tk.BOTH, expand=True)

        self.file_var = tk.StringVar()
        self.fileEdit = ttk.Entry(main, textvariable=self.file_var)
        self.fileEdit.pack(fill=tk.X, padx=5, pady=5)

        # tabela: nome | total (soma de todos os ficheiros do Run)
        self.grid = ttk.Treeview(main, columns=('nome', 'total'),
                                 show='headings', height=len(ROWS))
        self.grid.heading('nome', text='Tabela')
        self.grid.heading('total', text='Total')
        self.grid.column('nome', width=120, stretch=False, anchor=tk.W)
        self.grid.column('total', width=100, stretch=False, anchor=tk.E)
        self.rows = {}
        for n in ROWS:
            self.rows[n] = self.grid.insert('', tk.END, values=(n, '0'))
        self.grid.pack(anchor=tk.W, padx=5, pady=5)

        # botões lado a lado: Abre | Converte | Sair (pequeno, quadrado)
        bar = ttk.Frame(main)
        bar.pack(fill=tk.X, padx=5, pady=(10, 5))
        self.btnLoad = ui_dialogs.BigButton(bar, 'Abrir ficheiro', self.on_press, icon='folder')
        self.btnLoad.pack(side=tk.LEFT)
        self.btnRun = ui_dialogs.BigButton(bar, 'Converter o Ficheiro', self.run_like_hell,
                                           icon='convert', primary=True, width=225)
        self.btnRun.pack(side=tk.LEFT, padx=8)
        self.btnRun.set_enabled(False)  # só fica ativo depois de escolher um ficheiro
        ui_dialogs.SquareButton(bar, 'Sair', self.on_close).pack(side=tk.RIGHT)

        self.protocol('WM_DELETE_WINDOW', self.on_close)
        # janela estreita, ajustada ao conteúdo e centrada
        self.update_idletasks()
        w = max(480, self.winfo_reqwidth())
        h = self.winfo_reqheight()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 3
        self.geometry(f'{w}x{h}+{x}+{y}')
        self.minsize(360, h)

    # ---- tabela -------------------------------------------------------
    def set_cell(self, name, col, value):
        item = self.rows[name]
        vals = list(self.grid.item(item, 'values'))
        vals[col] = str(value)
        self.grid.item(item, values=vals)

    def get_cell(self, name, col):
        return self.grid.item(self.rows[name], 'values')[col]

    def refresh(self):
        """equivalente ao wx.Yield(): atualiza o ecrã durante o processamento"""
        self.update()

    # ---- botões -------------------------------------------------------
    def on_press(self):
        initial_dir = self.last_xml_dir
        if initial_dir and not os.path.isdir(initial_dir):
            initial_dir = None
        paths = filedialog.askopenfilenames(
            parent=self, title='Abrir ficheiro SAF-T', initialdir=initial_dir,
            filetypes=[('SAF-t XML', '*.xml *.XML'),
                       ('Comprimidos', '*.zip *.7z *.bz2 *.tgz *.gz'),
                       ('Todos', '*.*')])
        if not paths:
            return
        self.files_list = list(paths)
        if len(paths) == 1:
            self.file_var.set(paths[0])
            self.btnRun.set_text('Converter o Ficheiro')
        else:
            self.file_var.set(f'{len(paths)} ficheiros:  ' + ', '.join(os.path.basename(p) for p in paths))
            self.btnRun.set_text('Converter os Ficheiros')
        self.btnRun.set_enabled(True)
        self.last_xml_dir = os.path.dirname(paths[0])
        settings.save(last_xml_dir=self.last_xml_dir, last_xml=None)
        for n in ROWS:  # novo ficheiro: contadores a zero
            self.set_cell(n, 1, 0)

    def on_close(self):
        self.destroy()

    def run_like_hell(self):
        if not self.files_list:
            messagebox.showwarning('SAF-t para Excel', 'Escolher primeiro um ficheiro (Abrir ficheiro).')
            return
        self.btnRun.set_enabled(False)
        self.btnLoad.set_enabled(False)
        try:
            self.file_var.set(str(self.cnt))
            self.cnt += 1
            for n in ROWS:  # recomeça a contagem em cada conversão
                self.set_cell(n, 1, 0)

            sql_lite_init.init_database()
            stdio.delete_all_files(gl.WORKING_DIR)
            for n in self.files_list:
                stdio.decompress_file(n)
            for file_name in os.listdir(gl.WORKING_DIR):
                self.file_var.set(file_name)
                self.refresh()
                if file_name.find('!') >= 0:  # ! do mac
                    continue
                if saft.read_file(gl.WORKING_DIR + file_name):
                    if not self.saft_to_database(gl.WORKING_DIR + file_name):
                        print('Error on integration from SAF-t to DBb #54', __file__)
                        messagebox.showerror('SAF-t para Excel', 'Erro ao integrar o SAF-t na base de dados.')
                        return
                else:
                    print('Error on reading SAF-t file #56', __file__)
                if gl.GLOBAL_DICT['products'] == 0:  # cria artigos apartir das vendas
                    artigos.create_from_sales()
                update_db.customers()
                update_db.products()
            print('Converte para Excel')
            self.file_var.set('A converter para Excel...')
            self.refresh()
            excel.database_to_excel()
            xls = gl.GLOBAL_DICT.get('excel_path', '')
            self.file_var.set(os.path.basename(xls) or 'Terminou')
            print('TERMINOU #119', xls)
            if xls:
                xls = self.ask_where_to_save(xls)
                self.file_var.set(xls)
                stats = [(n, self.get_cell(n, 1)) for n in ('Clientes', 'Artigos', 'Vendas', 'Docs Trabalho')]
                dlg = ui_dialogs.ExcelDoneDialog(self, xls, stats)
                self.wait_window(dlg)
        finally:
            if self.files_list:
                self.btnRun.set_enabled(True)
            self.btnLoad.set_enabled(True)

    def ask_where_to_save(self, xls):
        """Pergunta onde gravar o Excel e move-o para lá. Cancelar deixa-o na pasta excel/."""
        saft_dir = os.path.dirname(self.files_list[0])
        dlg = ui_dialogs.SaveDialog(self, os.path.basename(xls),
                                    initial_dir=self.save_dir or saft_dir,
                                    saft_dir=saft_dir, last_dir=self.save_dir)
        self.wait_window(dlg)
        dest = dlg.result
        if not dest:
            return xls
        if not dest.lower().endswith('.xlsx'):
            dest += '.xlsx'
        try:
            if os.path.abspath(dest) != os.path.abspath(xls):
                shutil.move(xls, dest)
            self.save_dir = os.path.dirname(dest)
            settings.save(last_save_dir=self.save_dir)
            return dest
        except OSError as e:
            messagebox.showerror('SAF-t para Excel',
                                 f'Não foi possível gravar em:\n{dest}\n\n{e}\n\nO Excel ficou em:\n{xls}')
            return xls

    def add(self, name, value):
        """soma ao total da linha (vários ficheiros no mesmo Run)"""
        try:
            value = int(self.get_cell(name, 1)) + int(value)
        except (TypeError, ValueError):
            pass
        self.set_cell(name, 1, value)

    def step(self, name, value):
        self.add(name, value)
        self.refresh()
        time.sleep(0.1)

    def saft_to_database(self, file_name):
        """
         esta é a rotina principal , daqui é tudo integrado na base de dados
        """
        if gl.NO_DATABASE:
            return True
        start_time = time.time()
        flag, a = saft.get_file_pointers()
        gl.FILE_POINTERS = a
        if not saft.get_header(a, file_name):  # deu erro no header
            return False
        self.refresh()
        self.step('Clientes', customers.get_customers(a))
        self.step('Fornecedores', suppliers.get_suppliers(a))
        self.step('Artigos', products.get_products(a))
        self.step('Vendas', sales.get_sales_invoice(a))  # documentos de venda
        self.step('Pagamentos', payments.get_payments(a))  # documentos de pagamentos
        movements.get_movements(a)
        self.step('Docs Trabalho', work_documents.get_work_documents(a))
        """ contabilidade """
        if gl.LEDGER:
            print('SAFT DE CONTABILIDADE')
            self.add('Contas', accounts.get_account(a))
            self.refresh()
            dum = journals.insert_jornals(a)
            self.add('Diarios', dum[0])
            self.add('Transações', dum[1])
            self.add('Linhas', dum[2])
            self.refresh()

        gl.GLOBAL_DICT['to_db_time'] = stdio.seconds_to_hours(time.time() - start_time)
        return True


if __name__ == '__main__':
    stdio.get_paths()
    app = MyFrame()
    app.mainloop()
