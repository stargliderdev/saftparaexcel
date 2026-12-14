"""Diálogos da interface Tkinter do SAF-t para Excel."""
import os
import subprocess
import sys
import tkinter as tk
from tkinter import font as tkfont

IS_MAC = sys.platform == 'darwin'
IS_WIN = sys.platform.startswith('win')

# cores
GREEN = '#1E7145'        # verde Excel
GREEN_DARK = '#155A36'
BG = '#FFFFFF'
GREY_BG = '#F2F4F3'
GREY_TXT = '#6B7280'
BORDER = '#D1D5DB'


def show_in_folder(path):
    """Mostra o ficheiro no Finder / Explorador."""
    if IS_MAC:
        subprocess.run(['open', '-R', path])
    elif IS_WIN:
        subprocess.run(['explorer', '/select,', os.path.normpath(path)])
    else:
        subprocess.run(['xdg-open', os.path.dirname(path)])


def open_in_excel(path):
    """Abre o ficheiro no Excel (ou na app associada a .xlsx)."""
    if IS_MAC:
        r = subprocess.run(['open', '-a', 'Microsoft Excel', path])
        if r.returncode != 0:          # Excel não instalado: usa a app por omissão
            subprocess.run(['open', path])
    elif IS_WIN:
        os.startfile(path)             # noqa: (só existe no Windows)
    else:
        subprocess.run(['xdg-open', path])


def human_size(n):
    for unit in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or unit == 'GB':
            return f'{n:.0f} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
        n /= 1024


class FlatButton(tk.Label):
    """Botão com cor própria (no macOS o tk.Button ignora a cor de fundo)."""

    def __init__(self, parent, text, command, primary=False, **kw):
        self.colors = ((GREEN, GREEN_DARK, '#FFFFFF') if primary
                       else (GREY_BG, '#E5E7EB', '#111827'))
        bg, _, fg = self.colors
        super().__init__(parent, text=text, bg=bg, fg=fg, padx=16, pady=8,
                         cursor='hand2', font=kw.pop('font', None), **kw)
        self.command = command
        self.bind('<Enter>', lambda e: self.config(bg=self.colors[1]))
        self.bind('<Leave>', lambda e: self.config(bg=self.colors[0]))
        self.bind('<Button-1>', lambda e: self.command())


class ExcelDoneDialog(tk.Toplevel):
    """Janela final: Excel criado + Mostrar no Finder/Explorador, Abrir no Excel, Fechar."""

    def __init__(self, parent, path, stats=None):
        super().__init__(parent)
        self.path = path
        self.title('Excel criado')
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(parent)

        base = tkfont.nametofont('TkDefaultFont')
        f_title = base.copy(); f_title.configure(size=base.cget('size') + 6, weight='bold')
        f_bold = base.copy(); f_bold.configure(weight='bold')
        f_small = base.copy(); f_small.configure(size=max(base.cget('size') - 1, 9))
        f_btn = base.copy(); f_btn.configure(weight='bold')
        self._fonts = (f_title, f_bold, f_small, f_btn)   # manter referências

        # faixa verde no topo
        tk.Frame(self, bg=GREEN, height=6).pack(fill=tk.X)

        body = tk.Frame(self, bg=BG, padx=24, pady=20)
        body.pack(fill=tk.BOTH, expand=True)

        # ícone: círculo verde com visto
        icon = tk.Canvas(body, width=56, height=56, bg=BG, highlightthickness=0)
        icon.create_oval(2, 2, 54, 54, fill=GREEN, outline=GREEN)
        icon.create_line(16, 29, 25, 38, 41, 19, fill='white', width=5,
                         capstyle=tk.ROUND, joinstyle=tk.ROUND)
        icon.grid(row=0, column=0, rowspan=3, sticky='n', padx=(0, 16))

        tk.Label(body, text='Conversão concluída', font=f_title, bg=BG,
                 fg='#111827').grid(row=0, column=1, sticky='w')
        tk.Label(body, text=os.path.basename(path), font=f_bold, bg=BG,
                 fg='#111827', wraplength=420, justify='left').grid(row=1, column=1, sticky='w', pady=(6, 0))
        try:
            size = human_size(os.path.getsize(path))
        except OSError:
            size = ''
        info = os.path.dirname(path) + (f'   ·   {size}' if size else '')
        tk.Label(body, text=info, font=f_small, bg=BG, fg=GREY_TXT,
                 wraplength=420, justify='left').grid(row=2, column=1, sticky='w', pady=(2, 0))

        # resumo dos números (opcional)
        if stats:
            box = tk.Frame(body, bg=GREY_BG, padx=12, pady=8)
            box.grid(row=3, column=0, columnspan=2, sticky='we', pady=(16, 0))
            for i, (k, v) in enumerate(stats):
                try:
                    v = f'{int(v):,}'.replace(',', ' ')   # 3503 -> 3 503
                except (TypeError, ValueError):
                    pass
                tk.Label(box, text=str(v), font=f_bold, bg=GREY_BG, fg=GREEN
                         ).grid(row=0, column=i, padx=10)
                tk.Label(box, text=k, font=f_small, bg=GREY_BG, fg=GREY_TXT
                         ).grid(row=1, column=i, padx=10)

        # linha separadora + botões
        tk.Frame(self, bg=BORDER, height=1).pack(fill=tk.X)
        bar = tk.Frame(self, bg=BG, padx=16, pady=12)
        bar.pack(fill=tk.X)
        folder_name = 'Finder' if IS_MAC else 'Explorador'
        FlatButton(bar, 'Fechar', self.close, font=f_btn).pack(side=tk.LEFT)
        FlatButton(bar, 'Abrir no Excel', self.open_excel, primary=True,
                   font=f_btn).pack(side=tk.RIGHT)
        FlatButton(bar, f'Mostrar no {folder_name}', self.show, font=f_btn
                   ).pack(side=tk.RIGHT, padx=8)

        self.bind('<Return>', lambda e: self.open_excel())
        self.bind('<Escape>', lambda e: self.close())
        self.protocol('WM_DELETE_WINDOW', self.close)

        # centra sobre a janela principal e torna modal
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 3
        self.geometry(f'+{max(x, 0)}+{max(y, 0)}')
        self.lift()
        self.grab_set()
        self.focus_force()

    def show(self):
        show_in_folder(self.path)
        self.close()

    def open_excel(self):
        open_in_excel(self.path)
        self.close()

    def close(self):
        self.grab_release()
        self.destroy()


ORANGE = '#B45309'


def _short_path(path, maxlen=58):
    """Mostra ~ em vez da pasta pessoal e corta o meio de caminhos longos."""
    home = os.path.expanduser('~')
    if path == home or path.startswith(home + os.sep):
        path = '~' + path[len(home):]
    if len(path) > maxlen:
        keep = (maxlen - 1) // 2
        path = path[:keep] + '…' + path[-keep:]
    return path


class SaveDialog(tk.Toplevel):
    """Pergunta o nome e a pasta onde gravar o Excel.
    Depois de fechar: self.result = caminho completo, ou None se cancelou."""

    def __init__(self, parent, file_name, initial_dir, saft_dir=None, last_dir=None):
        super().__init__(parent)
        self.result = None
        self.title('Gravar Excel')
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(parent)

        base = tkfont.nametofont('TkDefaultFont')
        f_title = base.copy(); f_title.configure(size=base.cget('size') + 6, weight='bold')
        f_bold = base.copy(); f_bold.configure(weight='bold')
        f_small = base.copy(); f_small.configure(size=max(base.cget('size') - 1, 9))
        self._fonts = (f_title, f_bold, f_small)

        tk.Frame(self, bg=GREEN, height=6).pack(fill=tk.X)
        body = tk.Frame(self, bg=BG, padx=24, pady=20)
        body.pack(fill=tk.BOTH, expand=True)
        body.columnconfigure(1, weight=1)

        # ícone: documento com seta para baixo
        icon = tk.Canvas(body, width=56, height=56, bg=BG, highlightthickness=0)
        icon.create_polygon(10, 2, 36, 2, 48, 14, 48, 54, 10, 54, fill=GREEN, outline=GREEN)
        icon.create_polygon(36, 2, 36, 14, 48, 14, fill=GREEN_DARK, outline=GREEN_DARK)
        icon.create_line(29, 20, 29, 42, fill='white', width=4, capstyle=tk.ROUND)
        icon.create_line(20, 34, 29, 43, 38, 34, fill='white', width=4,
                         capstyle=tk.ROUND, joinstyle=tk.ROUND)
        icon.grid(row=0, column=0, rowspan=2, sticky='n', padx=(0, 16))

        tk.Label(body, text='Gravar o ficheiro Excel', font=f_title, bg=BG,
                 fg='#111827').grid(row=0, column=1, columnspan=2, sticky='w')
        tk.Label(body, text='Escolher o nome e a pasta de destino.', font=f_small,
                 bg=BG, fg=GREY_TXT).grid(row=1, column=1, columnspan=2, sticky='w', pady=(2, 0))

        # nome do ficheiro
        tk.Label(body, text='Nome do ficheiro', font=f_bold, bg=BG, fg='#111827'
                 ).grid(row=2, column=0, columnspan=3, sticky='w', pady=(18, 4))
        name_box = tk.Frame(body, bg=BORDER, padx=1, pady=1)
        name_box.grid(row=3, column=0, columnspan=3, sticky='we')
        inner = tk.Frame(name_box, bg=BG)
        inner.pack(fill=tk.X)
        stem = file_name[:-5] if file_name.lower().endswith('.xlsx') else file_name
        self.name_var = tk.StringVar(value=stem)
        self.name_entry = tk.Entry(inner, textvariable=self.name_var, relief=tk.FLAT,
                                   bg=BG, fg='#111827', insertbackground='#111827',
                                   highlightthickness=0, width=52)
        self.name_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8, pady=6)
        tk.Label(inner, text='.xlsx', bg=BG, fg=GREY_TXT).pack(side=tk.RIGHT, padx=8)

        # pasta
        tk.Label(body, text='Pasta', font=f_bold, bg=BG, fg='#111827'
                 ).grid(row=4, column=0, columnspan=3, sticky='w', pady=(14, 4))
        self.dir = initial_dir
        self.dir_label = tk.Label(body, text='', bg=GREY_BG, fg='#111827', anchor='w',
                                  padx=10, pady=7)
        self.dir_label.grid(row=5, column=0, columnspan=2, sticky='we')
        FlatButton(body, 'Alterar…', self.choose_dir).grid(row=5, column=2, sticky='e', padx=(8, 0))

        # atalhos para pastas
        home = os.path.expanduser('~')
        shortcuts = [('Pasta do SAF-T', saft_dir), ('Última pasta', last_dir),
                     ('Secretária', os.path.join(home, 'Desktop')),
                     ('Documentos', os.path.join(home, 'Documents')),
                     ('Transferências', os.path.join(home, 'Downloads'))]
        chips = tk.Frame(body, bg=BG)
        chips.grid(row=6, column=0, columnspan=3, sticky='w', pady=(10, 0))
        self.chips = []
        seen = set()
        for label, path in shortcuts:
            if not path or not os.path.isdir(path) or path in seen:
                continue
            seen.add(path)
            chip = tk.Label(chips, text=label, font=f_small, padx=10, pady=4, cursor='hand2')
            chip.pack(side=tk.LEFT, padx=(0, 6))
            chip.bind('<Button-1>', lambda e, p=path: self.set_dir(p))
            self.chips.append((chip, path))

        # aviso (ficheiro já existe / nome inválido)
        self.warn = tk.Label(body, text='', font=f_small, bg=BG, fg=ORANGE,
                             wraplength=480, justify='left')
        self.warn.grid(row=7, column=0, columnspan=3, sticky='w', pady=(12, 0))

        # botões
        tk.Frame(self, bg=BORDER, height=1).pack(fill=tk.X)
        bar = tk.Frame(self, bg=BG, padx=16, pady=12)
        bar.pack(fill=tk.X)
        FlatButton(bar, 'Cancelar', self.cancel, font=f_bold).pack(side=tk.LEFT)
        FlatButton(bar, 'Gravar', self.save, primary=True, font=f_bold).pack(side=tk.RIGHT)

        self.name_var.trace_add('write', lambda *a: self.check())
        self.set_dir(initial_dir)
        self.bind('<Return>', lambda e: self.save())
        self.bind('<Escape>', lambda e: self.cancel())
        self.protocol('WM_DELETE_WINDOW', self.cancel)

        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 3
        self.geometry(f'+{max(x, 0)}+{max(y, 0)}')
        self.lift()
        self.grab_set()
        self.name_entry.focus_set()
        self.name_entry.icursor(tk.END)

    # ---- pasta --------------------------------------------------------
    def set_dir(self, path):
        self.dir = path
        self.dir_label.config(text='📁  ' + _short_path(path))
        for chip, p in self.chips:
            on = os.path.abspath(p) == os.path.abspath(path)
            chip.config(bg=GREEN if on else GREY_BG, fg='white' if on else '#111827')
        self.check()

    def choose_dir(self):
        from tkinter import filedialog
        d = filedialog.askdirectory(parent=self, title='Escolher a pasta de destino',
                                    initialdir=self.dir, mustexist=True)
        if d:
            self.set_dir(d)

    # ---- validação ----------------------------------------------------
    def full_path(self):
        name = self.name_var.get().strip()
        if name.lower().endswith('.xlsx'):
            name = name[:-5]
        return name, os.path.join(self.dir, name + '.xlsx')

    def check(self):
        name, path = self.full_path()
        if not name:
            msg = 'Escrever um nome para o ficheiro.'
        elif any(c in name for c in '/\\:*?"<>|'):
            msg = 'O nome não pode ter nenhum destes caracteres:  / \\ : * ? " < > |'
        elif os.path.exists(path):
            msg = '⚠  Já existe um ficheiro com este nome nesta pasta. Será substituído.'
        else:
            msg = ''
        self.warn.config(text=msg)
        return msg

    # ---- botões -------------------------------------------------------
    def save(self):
        msg = self.check()
        name, path = self.full_path()
        if msg and not os.path.exists(path):   # erro real (o aviso de substituir deixa gravar)
            self.bell()
            return
        self.result = path
        self.close()

    def cancel(self):
        self.result = None
        self.close()

    def close(self):
        self.grab_release()
        self.destroy()


# ---------------------------------------------------------------------------
# Botões da janela principal
# ---------------------------------------------------------------------------
DISABLED_BG = '#E5E7EB'
DISABLED_FG = '#9CA3AF'
RED = '#B91C1C'
RED_BG = '#FEE2E2'


def _draw_icon(c, kind, color):
    """Desenha o ícone num Canvas 30x26 (sem depender de emojis)."""
    c.delete('all')
    if kind == 'folder':
        c.create_polygon(2, 6, 11, 6, 14, 9, 28, 9, 28, 24, 2, 24, fill='', outline=color, width=2,
                         joinstyle=tk.ROUND)
        c.create_line(2, 12, 28, 12, fill=color, width=2)
    elif kind == 'convert':
        # folha -> seta -> grelha (XML para Excel)
        c.create_rectangle(2, 4, 11, 22, outline=color, width=2)
        c.create_line(13, 13, 19, 13, fill=color, width=2)
        c.create_polygon(17, 9, 22, 13, 17, 17, fill=color, outline=color)
        c.create_rectangle(22, 4, 29, 22, outline=color, width=2)
        c.create_line(22, 10, 29, 10, fill=color, width=1)
        c.create_line(22, 16, 29, 16, fill=color, width=1)


class BigButton(tk.Frame):
    """Botão grande com ícone e texto; primary=True fica verde."""

    def __init__(self, parent, text, command, icon=None, primary=False,
                 width=170, height=64):
        super().__init__(parent, width=width, height=height, cursor='hand2',
                         highlightthickness=1)
        self.pack_propagate(False)
        self.command = command
        self.icon = icon
        self.enabled = True
        if primary:
            self.pal = {'bg': GREEN, 'hover': GREEN_DARK, 'fg': '#FFFFFF', 'border': GREEN}
        else:
            self.pal = {'bg': BG, 'hover': GREY_BG, 'fg': '#111827', 'border': BORDER}

        base = tkfont.nametofont('TkDefaultFont')
        self._font = base.copy()
        self._font.configure(size=base.cget('size') + 1, weight='bold')

        inner = tk.Frame(self)
        inner.place(relx=0.5, rely=0.5, anchor='center')
        self.canvas = tk.Canvas(inner, width=30, height=26, highlightthickness=0)
        self.label = tk.Label(inner, text=text, font=self._font)
        if icon:
            self.canvas.pack(side=tk.LEFT, padx=(0, 8))
        self.label.pack(side=tk.LEFT)
        self._parts = (self, inner, self.canvas, self.label)
        for w in self._parts:
            w.bind('<Enter>', lambda e: self._paint(hover=True))
            w.bind('<Leave>', lambda e: self._paint(hover=False))
            w.bind('<Button-1>', lambda e: self._click())
        self._paint()

    def _paint(self, hover=False):
        if not self.enabled:
            bg, fg, border = DISABLED_BG, DISABLED_FG, DISABLED_BG
        else:
            bg = self.pal['hover'] if hover else self.pal['bg']
            fg, border = self.pal['fg'], self.pal['border']
        self.config(bg=bg, highlightbackground=border, highlightcolor=border,
                    cursor='hand2' if self.enabled else 'arrow')
        for w in self._parts[1:]:
            w.config(bg=bg)
        self.label.config(fg=fg)
        if self.icon:
            _draw_icon(self.canvas, self.icon, fg)

    def _click(self):
        if self.enabled:
            self.command()

    def set_enabled(self, on):
        self.enabled = bool(on)
        self._paint()

    def set_text(self, text):
        self.label.config(text=text)


class SquareButton(tk.Frame):
    """Botão pequeno e quadrado (ex.: Sair); fica vermelho ao passar o rato."""

    def __init__(self, parent, text, command, size=48):
        super().__init__(parent, width=size, height=size, cursor='hand2',
                         highlightthickness=1, highlightbackground=BORDER, bg=BG)
        self.pack_propagate(False)
        self.command = command
        base = tkfont.nametofont('TkDefaultFont')
        self._font = base.copy()
        self._font.configure(size=max(base.cget('size') - 1, 9), weight='bold')
        self.label = tk.Label(self, text=text, font=self._font, bg=BG, fg='#374151')
        self.label.place(relx=0.5, rely=0.5, anchor='center')
        for w in (self, self.label):
            w.bind('<Enter>', lambda e: self._paint(True))
            w.bind('<Leave>', lambda e: self._paint(False))
            w.bind('<Button-1>', lambda e: self.command())

    def _paint(self, hover):
        bg, fg, border = (RED_BG, RED, RED) if hover else (BG, '#374151', BORDER)
        self.config(bg=bg, highlightbackground=border)
        self.label.config(bg=bg, fg=fg)
