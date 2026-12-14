import os
import queue
import shutil
import sys
import threading
import time
import traceback
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font as tkfont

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
        # cursor durante a conversão: a abelha (Windows e macOS)
        self.busy_cursor = ui_dialogs.load_bee_cursor(self, resource_path(os.path.join('assets', 'bee.cur')))
        self.files_list = []
        self.cnt = 0
        self.ui_queue = queue.Queue()   # pedidos da conversão (outra thread) para a janela
        self.t0 = None                  # início da conversão (None = parado)
        self.running = False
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

        # tabela: nome | total (soma de todos os ficheiros do Run) + relógio à direita
        mid = ttk.Frame(main)
        mid.pack(fill=tk.X, padx=5, pady=5)
        self.grid = ttk.Treeview(main, columns=('nome', 'total'),
                                 show='headings', height=len(ROWS))
        self.grid.heading('nome', text='Tabela')
        self.grid.heading('total', text='Total')
        self.grid.column('nome', width=120, stretch=False, anchor=tk.W)
        self.grid.column('total', width=100, stretch=False, anchor=tk.E)
        self.rows = {}
        self.counts = {}
        for n in ROWS:
            self.rows[n] = self.grid.insert('', tk.END, values=(n, '0'))
        self.grid.pack(in_=mid, side=tk.LEFT, anchor=tk.N)

        # painel à direita: relógio, barra de progresso e passo em curso
        big = tkfont.nametofont('TkFixedFont').copy()
        big.configure(size=30, weight='bold')
        small = tkfont.nametofont('TkDefaultFont').copy()
        small.configure(size=max(tkfont.nametofont('TkDefaultFont').cget('size') - 1, 9))
        self._clock_fonts = (big, small)
        bg = ttk.Style(self).lookup('TFrame', 'background') or self.cget('background')
        self.panel = tk.Canvas(mid, highlightthickness=0, bd=0, bg=bg, width=230, height=10)
        self.panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        x = 16
        y = 4
        self.panel.create_text(x, y, anchor='nw', text='Tempo decorrido', font=small, fill='#6B7280')
        y += small.metrics('linespace') + 2
        self.clock_var = tk.StringVar(value='00:00')
        self._clock_item = self.panel.create_text(x, y, anchor='nw', text='00:00', font=big, fill='#9CA3AF')
        self.clock_var.trace_add('write', lambda *a: self.panel.itemconfigure(
            self._clock_item, text=self.clock_var.get()))
        y += big.metrics('linespace') + 6
        self.progress = ttk.Progressbar(self.panel, mode='determinate', maximum=100, value=0, length=200)
        self._progress_item = self.panel.create_window(x, y, anchor='nw', window=self.progress, width=200)
        y += self.progress.winfo_reqheight() + 8
        self.status_var = tk.StringVar(value='')
        self._status_item = self.panel.create_text(x, y, anchor='nw', text='', font=small,
                                                   fill='#4B5563', width=200)
        self.status_var.trace_add('write', lambda *a: self.panel.itemconfigure(
            self._status_item, text=self.status_var.get()))
        self.panel.bind('<Configure>', self._layout_panel)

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
        self.update_idletasks()
        self.panel.configure(height=self.grid.winfo_reqheight())
        # janela estreita, ajustada ao conteúdo e centrada
        self.update_idletasks()
        w = max(480, self.winfo_reqwidth())
        h = self.winfo_reqheight()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 3
        self.geometry(f'{w}x{h}+{x}+{y}')
        self.minsize(360, h)
        self.after(100, self._poll)

    # ---- tabela -------------------------------------------------------
    def set_cell(self, name, col, value):
        """col 1 = total: guarda o número e mostra-o formatado (3 503)"""
        item = self.rows[name]
        vals = list(self.grid.item(item, 'values'))
        if col == 1:
            try:
                value = int(value)
            except (TypeError, ValueError):
                value = 0
            self.counts[name] = value
            vals[col] = ui_dialogs.fmt_int(value)
        else:
            vals[col] = str(value)
        self.grid.item(item, values=vals)

    def get_cell(self, name, col):
        if col == 1:
            return self.counts.get(name, 0)
        return self.grid.item(self.rows[name], 'values')[col]

    def set_clock_color(self, color):
        self.panel.itemconfigure(self._clock_item, fill=color)

    def _layout_panel(self, event):
        """a barra e o texto acompanham a largura do painel"""
        w = max(120, min(event.width - 16 - 10, 300))
        self.panel.itemconfigure(self._progress_item, width=w)
        self.panel.itemconfigure(self._status_item, width=w)

    def add(self, name, value):
        """soma ao total da linha (vários ficheiros no mesmo Run)"""
        try:
            value = int(self.get_cell(name, 1)) + int(value)
        except (TypeError, ValueError):
            pass
        self.set_cell(name, 1, value)

    # ---- comunicação conversão -> janela ------------------------------
    # O Tkinter só pode ser usado na thread principal. A conversão corre noutra
    # thread e pede alterações à janela através de self.ui(...).
    def ui(self, fn, *args):
        self.ui_queue.put((fn, args))

    def _poll(self):
        try:
            while True:
                fn, args = self.ui_queue.get_nowait()
                fn(*args)
        except queue.Empty:
            pass
        if self.t0 is not None:
            self.clock_var.set(self.elapsed())
        self.after(200, self._poll)

    def elapsed(self):
        sec = int(time.monotonic() - self.t0) if self.t0 is not None else 0
        h, rest = divmod(sec, 3600)
        m, s = divmod(rest, 60)
        return f'{h}:{m:02d}:{s:02d}' if h else f'{m:02d}:{s:02d}'

    def set_status(self, text):
        self.status_var.set(text)

    def refresh(self):
        """mantido por compatibilidade: a janela atualiza-se sozinha (ver _poll)"""
        pass

    # ---- botões -------------------------------------------------------
    def on_press(self):
        initial_dir = self.last_xml_dir
        if initial_dir and not os.path.isdir(initial_dir):
            initial_dir = None
        paths = filedialog.askopenfilenames(
            parent=self, title='Abrir ficheiro SAF-T', initialdir=initial_dir,
            filetypes=[('SAF-t XML', '*.xml *.XML'),
                       ('Compactados', '*.zip *.7z *.bz2 *.tgz *.gz'),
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
        for n in ROWS:  # novo ficheiro: contadores e relógio a zero
            self.set_cell(n, 1, 0)
        self.clock_var.set('00:00')
        self.set_clock_color('#9CA3AF')
        self.progress.configure(mode='determinate', value=0)
        self.status_var.set('')

    def on_close(self):
        if self.running and not messagebox.askyesno(
                'SAF-t para Excel', 'A conversão ainda está a decorrer.\n\nSair mesmo assim?'):
            return
        self.destroy()

    def run_like_hell(self):
        if not self.files_list:
            messagebox.showwarning('SAF-t para Excel', 'Escolher primeiro um ficheiro (Abrir ficheiro).')
            return
        if self.running:
            return
        self.running = True
        self.btnRun.set_enabled(False)
        self.btnLoad.set_enabled(False)
        self.cnt += 1
        for n in ROWS:  # recomeça a contagem em cada conversão
            self.set_cell(n, 1, 0)
        self.t0 = time.monotonic()
        self.clock_var.set('00:00')
        self.set_clock_color('#1E7145')
        self.status_var.set('A preparar…')
        if self.busy_cursor:
            self.configure(cursor=self.busy_cursor)   # abelha enquanto converte
        self.progress.configure(mode='indeterminate')   # barra em movimento enquanto converte
        self.progress.start(12)
        threading.Thread(target=self._convert_worker, args=(list(self.files_list),), daemon=True).start()

    def _convert_worker(self, files):
        """Corre noutra thread: não pode tocar na janela diretamente (usa self.ui)."""
        info = {'compressed': 0, 'xml_size': 0, 'xml_lines': 0, 'xml_files': 0}
        try:
            sql_lite_init.init_database()
            stdio.delete_all_files(gl.WORKING_DIR)
            for n in files:
                if not n.lower().endswith(('.xml', '.csv')):
                    info['compressed'] += os.path.getsize(n)
                if n.lower().endswith(('.xml', '.csv')):
                    self.ui(self.set_status, 'A copiar o ficheiro…')
                else:
                    self.ui(self.set_status, 'A descompactar…')
                if not stdio.decompress_file(n):
                    raise RuntimeError('Não foi possível abrir ' + os.path.basename(n) +
                                       '.\nO ficheiro está danificado ou não tem nenhum XML.')
            for file_name in sorted(os.listdir(gl.WORKING_DIR)):
                if file_name.find('!') >= 0:  # ! do mac
                    continue
                if not os.path.isfile(gl.WORKING_DIR + file_name) or \
                        not file_name.lower().endswith(('.xml', '.csv')):
                    continue
                info['xml_size'] += os.path.getsize(gl.WORKING_DIR + file_name)
                info['xml_files'] += 1
                self.ui(self.file_var.set, file_name)
                self.ui(self.set_status, 'A ler o ficheiro…')
                if saft.read_file(gl.WORKING_DIR + file_name):
                    info['xml_lines'] += len(gl.SAFT_FILE_DATA or [])
                    if not self.saft_to_database(gl.WORKING_DIR + file_name):
                        # print('Error on integration from SAF-t to DBb #54', __file__)
                        raise RuntimeError('Erro ao integrar o SAF-t na base de dados.')
                else:
                    print('Error on reading SAF-t file #56', __file__)
                if gl.GLOBAL_DICT['products'] == 0:  # cria artigos apartir das vendas
                    artigos.create_from_sales()
                update_db.customers()
                update_db.products()
            # print('Converte para Excel')
            self.ui(self.set_status, 'A criar o ficheiro Excel…')
            excel.database_to_excel()
            xls = gl.GLOBAL_DICT.get('excel_path', '')
            # print('TERMINOU #119', xls)
            self.ui(self._conversion_done, xls, None, info)
        except Exception as e:
            traceback.print_exc()
            self.ui(self._conversion_done, None, str(e) or e.__class__.__name__, info)

    def _conversion_done(self, xls, error, info):
        """Thread principal: pára o relógio e mostra a janela final (estatísticas + gravar)."""
        total = self.elapsed()
        self.t0 = None
        self.running = False
        self.configure(cursor='')                        # cursor normal outra vez
        self.progress.stop()
        self.progress.configure(mode='determinate', value=0 if error else 100)  # cheia = concluído
        self.clock_var.set(total)
        if self.files_list:
            self.btnRun.set_enabled(True)
        self.btnLoad.set_enabled(True)
        if error:
            self.set_clock_color('#B91C1C')
            self.status_var.set('A conversão falhou.')
            messagebox.showerror('SAF-t para Excel', 'A conversão falhou:\n\n' + error)
            return
        self.status_var.set(f'Concluído em {total}.')
        if not xls or not os.path.isfile(xls):
            return

        # estatísticas: ficheiros (1.ª linha) e tabelas com dados (2.ª linha)
        fs = []
        if info.get('compressed'):
            fs.append(('Compactado', ui_dialogs.human_size(info['compressed'])))
        xml_label = 'XML' if info.get('xml_files', 1) <= 1 else f"XML ({info['xml_files']} ficheiros)"
        fs.append((xml_label, ui_dialogs.human_size(info.get('xml_size', 0))))
        fs.append(('Linhas do XML', ui_dialogs.fmt_int(info.get('xml_lines', 0))))
        fs.append(('Excel', ui_dialogs.human_size(os.path.getsize(xls))))
        fs.append(('Tempo', total))
        ts = []
        for n in ROWS:
            try:
                v = int(self.get_cell(n, 1))
            except ValueError:
                continue
            if v:
                ts.append((n, ui_dialogs.fmt_int(v)))

        saft_dir = os.path.dirname(self.files_list[0])
        dlg = ui_dialogs.ConversionDialog(self, xls, fs, ts,
                                          initial_dir=self.save_dir or saft_dir,
                                          saft_dir=saft_dir, last_dir=self.save_dir)
        self.wait_window(dlg)
        if not dlg.result:
            self.file_var.set(xls)
            self.status_var.set(f'Concluído em {total}. O Excel ficou na pasta da aplicação.')
            return
        dest, action = dlg.result
        dest = self.move_excel(xls, dest)
        self.file_var.set(dest)
        if action == 'show':
            ui_dialogs.show_in_folder(dest)
        elif action == 'open':
            ui_dialogs.open_in_excel(dest)

    def move_excel(self, xls, dest):
        """Move o Excel da pasta da aplicação para o destino escolhido."""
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

    # ---- conversão (corre na thread de trabalho) ---------------------
    def step(self, name, value):
        self.ui(self.add, name, value)

    def saft_to_database(self, file_name):
        """
         esta é a rotina principal , daqui é tudo integrado na base de dados
         (corre na thread de trabalho: a janela só é alterada através de self.ui)
        """
        if gl.NO_DATABASE:
            return True
        start_time = time.time()
        flag, a = saft.get_file_pointers()
        gl.FILE_POINTERS = a
        if not saft.get_header(a, file_name):  # deu erro no header
            return False
        for label, name, fn in (('Clientes', 'Clientes', customers.get_customers),
                                ('Fornecedores', 'Fornecedores', suppliers.get_suppliers),
                                ('Artigos', 'Artigos', products.get_products),
                                ('Documentos de venda', 'Vendas', sales.get_sales_invoice),
                                ('Pagamentos', 'Pagamentos', payments.get_payments)):
            self.ui(self.set_status, f'A ler: {label}…')
            self.step(name, fn(a))
        self.ui(self.set_status, 'A ler: Movimentação de mercadorias…')
        movements.get_movements(a)
        self.ui(self.set_status, 'A ler: Documentos de trabalho…')
        self.step('Docs Trabalho', work_documents.get_work_documents(a))
        """ contabilidade """
        if gl.LEDGER:
            # print('SAFT DE CONTABILIDADE')
            self.ui(self.set_status, 'A ler: Plano de contas…')
            self.step('Contas', accounts.get_account(a))
            self.ui(self.set_status, 'A ler: Diários e transações (o passo mais demorado)…')
            dum = journals.insert_jornals(a)
            self.step('Diarios', dum[0])
            self.step('Transações', dum[1])
            self.step('Linhas', dum[2])

        gl.GLOBAL_DICT['to_db_time'] = stdio.seconds_to_hours(time.time() - start_time)
        return True


if __name__ == '__main__':
    stdio.get_paths()
    app = MyFrame()
    app.mainloop()
