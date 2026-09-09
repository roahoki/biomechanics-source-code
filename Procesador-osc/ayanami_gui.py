#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AYANAMI GUI — interfaz nativa macOS (tkinter)

Lanza: python ayanami_gui.py
O desde el .app: doble-click en AYANAMI.app (actualiza el ejecutable para apuntar aquí)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading, subprocess, queue, json, os, sys, time

PYTHON_BIN  = sys.executable
HERE        = os.path.dirname(os.path.abspath(__file__))
AYANAMI_PY  = os.path.join(HERE, 'ayanami.py')
CONFIG_FILE = os.path.join(HERE, 'ayanami_gui_config.json')

DEFAULT_CFG = {
    'mode': 'meditation',
    'use_eeg': True,
    'use_acc': True,
    'use_ppg': True,
    'use_jaw': False,
    'eeg_processing_mode': 'individual',
    'baseline_duration_seconds': 30,
    'meditation_timer_minutes': 20,
    'save_data': True,
    'ableton_enabled': True,
    'ableton_ip': '127.0.0.1',
    'ableton_port': 11000,
    'ableton_map': {
        'delta': '/ayanami/delta',
        'theta': '/ayanami/theta',
        'alpha': '/ayanami/alpha',
        'beta':  '/ayanami/beta',
        'gamma': '/ayanami/gamma',
        'acc_x': '/ayanami/acc_x',
        'acc_y': '/ayanami/acc_y',
        'acc_z': '/ayanami/acc_z',
        'bpm':   '/ayanami/bpm',
        'jaw':   '/ayanami/jaw',
        'blink': '/ayanami/blink',
    }
}

# Color palette
C = {
    'bg':      '#0d0d1a',
    'panel':   '#13132b',
    'border':  '#1e1e3a',
    'accent':  '#e94560',
    'green':   '#00b894',
    'blue':    '#4cc9f0',
    'yellow':  '#fdcb6e',
    'text':    '#e8e8f0',
    'dim':     '#6b6b8a',
    'entry':   '#0a0a1f',
}

BAND_CFG = [
    ('delta', 'δ  Delta', '#a29bfe'),
    ('theta', 'θ  Theta', '#74b9ff'),
    ('alpha', 'α  Alpha', '#00cec9'),
    ('beta',  'β  Beta',  '#fdcb6e'),
    ('gamma', 'γ  Gamma', '#e17055'),
]


class BarChart(tk.Canvas):
    """Mini barra horizontal para una señal."""
    def __init__(self, parent, color, min_val=-3.0, max_val=3.0, **kw):
        kw.setdefault('height', 16)
        kw.setdefault('width', 200)
        kw.setdefault('bg', C['entry'])
        kw.setdefault('highlightthickness', 0)
        super().__init__(parent, **kw)
        self.color = color
        self.min_val = min_val
        self.max_val = max_val
        self._draw(0.0)

    def update(self, value):
        self._draw(value)

    def _draw(self, value):
        self.delete('all')
        w = self.winfo_width() or 200
        h = self.winfo_height() or 16
        span = self.max_val - self.min_val
        if span <= 0:
            return
        frac = max(0.0, min(1.0, (value - self.min_val) / span))

        if self.min_val < 0 < self.max_val:
            # Signed: bar from center
            mid = int(w * (-self.min_val / span))
            bar_px = int((frac - (-self.min_val / span)) * w)
            if bar_px >= 0:
                x0, x1 = mid, mid + bar_px
            else:
                x0, x1 = mid + bar_px, mid
            self.create_rectangle(x0, 3, x1, h - 3, fill=self.color, outline='')
            self.create_line(mid, 0, mid, h, fill=C['border'], width=1)
        else:
            bar_px = int(frac * w)
            self.create_rectangle(0, 3, bar_px, h - 3, fill=self.color, outline='')


class AyanamiApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('AYANAMI')
        self.geometry('820x680')
        self.minsize(720, 560)
        self.configure(bg=C['bg'])

        self.cfg  = self._load_cfg()
        self.proc = None
        self.q    = queue.Queue()
        self._running = False

        self._build()
        self._poll()

    # ── Config ──────────────────────────────────────────────────
    def _load_cfg(self):
        try:
            with open(CONFIG_FILE) as f:
                loaded = json.load(f)
            merged = dict(DEFAULT_CFG)
            merged.update(loaded)
            merged.setdefault('ableton_map', dict(DEFAULT_CFG['ableton_map']))
            return merged
        except Exception:
            return dict(DEFAULT_CFG)

    def _save_cfg(self):
        self.cfg['mode']                      = self.mode_var.get()
        self.cfg['eeg_processing_mode']       = self.eeg_var.get()
        self.cfg['baseline_duration_seconds'] = int(self.baseline_var.get() or 30)
        self.cfg['meditation_timer_minutes']  = int(self.timer_var.get() or 20)
        self.cfg['ableton_port']              = int(self.port_var.get() or 11000)
        self.cfg['use_ppg']  = self.cfg['mode'] != 'simulation'
        self.cfg['save_data'] = self.cfg['mode'] == 'meditation'
        with open(CONFIG_FILE, 'w') as f:
            json.dump(self.cfg, f, indent=2)

    # ── Layout ──────────────────────────────────────────────────
    def _build(self):
        # ── Header ──────────────────────────────────────────────
        hdr = tk.Frame(self, bg=C['bg'], pady=10)
        hdr.pack(fill='x', padx=18)

        tk.Label(hdr, text='🧠 AYANAMI', bg=C['bg'], fg=C['text'],
                 font=('System', 18, 'bold')).pack(side='left')

        self.status_lbl = tk.Label(hdr, text='● Detenido', bg=C['bg'], fg=C['dim'],
                                    font=('System', 11))
        self.status_lbl.pack(side='left', padx=14)

        self.start_btn = tk.Button(hdr, text='▶  Iniciar',
                                    bg=C['accent'], fg='white',
                                    font=('System', 12, 'bold'),
                                    relief='flat', padx=18, pady=5,
                                    cursor='hand2', command=self._toggle)
        self.start_btn.pack(side='right')

        sep = tk.Frame(self, bg=C['border'], height=1)
        sep.pack(fill='x')

        # ── Body: left + notebook ────────────────────────────────
        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=18, pady=10)

        left = tk.Frame(body, bg=C['panel'], width=220)
        left.pack(side='left', fill='y', padx=(0, 10))
        left.pack_propagate(False)
        self._build_config(left)

        right = tk.Frame(body, bg=C['bg'])
        right.pack(side='left', fill='both', expand=True)
        self._build_notebook(right)

    # ── Config panel ────────────────────────────────────────────
    def _build_config(self, p):
        def section(text):
            tk.Label(p, text=text, bg=C['panel'], fg=C['dim'],
                     font=('System', 9, 'bold')).pack(anchor='w', padx=12, pady=(12, 3))

        def hline():
            tk.Frame(p, bg=C['border'], height=1).pack(fill='x', padx=10, pady=5)

        section('MODO')
        self.mode_var = tk.StringVar(value=self.cfg['mode'])
        for val, lbl in [('meditation', '⟳  Meditación'),
                          ('simulation', '◎  Simulación'),
                          ('real',       '⚡  Real')]:
            tk.Radiobutton(p, text=lbl, variable=self.mode_var, value=val,
                           bg=C['panel'], fg=C['text'], selectcolor=C['panel'],
                           activebackground=C['panel'], activeforeground=C['text'],
                           font=('System', 11)).pack(anchor='w', padx=12, pady=1)

        hline()
        section('PARÁMETROS')

        def row(lbl, attr, default, suffix=''):
            f = tk.Frame(p, bg=C['panel'])
            f.pack(fill='x', padx=12, pady=2)
            tk.Label(f, text=lbl, bg=C['panel'], fg=C['text'],
                     font=('System', 10), width=10, anchor='w').pack(side='left')
            var = tk.StringVar(value=str(self.cfg.get(attr, default)))
            setattr(self, f'{attr}_var', var)
            tk.Entry(f, textvariable=var, width=6,
                     bg=C['entry'], fg=C['text'], insertbackground=C['text'],
                     relief='flat', font=('Menlo', 10)).pack(side='left', padx=4)
            tk.Label(f, text=suffix, bg=C['panel'], fg=C['dim'],
                     font=('System', 9)).pack(side='left')

        row('Baseline', 'baseline_duration_seconds', 30, 'seg')
        row('Timer',    'meditation_timer_minutes',  20, 'min')

        hline()
        section('EEG')
        self.eeg_var = tk.StringVar(value=self.cfg.get('eeg_processing_mode', 'individual'))
        for val, lbl in [('individual', '4 canales'), ('average', 'Promedio')]:
            tk.Radiobutton(p, text=lbl, variable=self.eeg_var, value=val,
                           bg=C['panel'], fg=C['text'], selectcolor=C['panel'],
                           activebackground=C['panel'], activeforeground=C['text'],
                           font=('System', 10)).pack(anchor='w', padx=12, pady=1)

        hline()
        section('ABLETON')
        row('Puerto', 'ableton_port', 11000, '')

    # ── Notebook tabs ───────────────────────────────────────────
    def _build_notebook(self, p):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('A.TNotebook',     background=C['bg'])
        style.configure('A.TNotebook.Tab', background=C['panel'],  foreground=C['dim'],
                         padding=[12, 4])
        style.map('A.TNotebook.Tab',
                  background=[('selected', C['border'])],
                  foreground=[('selected', C['text'])])

        nb = ttk.Notebook(p, style='A.TNotebook')
        nb.pack(fill='both', expand=True)

        for tab_name, builder in [
            ('  Señales  ',    self._build_signals),
            ('  Routing  ',    self._build_routing),
            ('  Ableton Map  ', self._build_map),
            ('  Log  ',        self._build_log),
        ]:
            frame = tk.Frame(nb, bg=C['panel'])
            nb.add(frame, text=tab_name)
            builder(frame)

    # ── Tab: Señales ─────────────────────────────────────────────
    def _build_signals(self, p):
        self._bars  = {}
        self._vlbls = {}

        def add_row(key, label, color, min_v=-3.0, max_v=3.0):
            f = tk.Frame(p, bg=C['panel'])
            f.pack(fill='x', padx=14, pady=4)
            tk.Label(f, text=label, bg=C['panel'], fg=C['text'],
                     font=('System', 10), width=10, anchor='w').pack(side='left')
            bar = BarChart(f, color=color, min_val=min_v, max_val=max_v, width=220)
            bar.pack(side='left', padx=6)
            vlbl = tk.Label(f, text='  —  ', bg=C['panel'], fg=C['dim'],
                             font=('Menlo', 10), width=8, anchor='e')
            vlbl.pack(side='left')
            self._bars[key]  = bar
            self._vlbls[key] = vlbl

        for key, lbl, color in BAND_CFG:
            add_row(key, lbl, color)

        tk.Frame(p, bg=C['border'], height=1).pack(fill='x', padx=14, pady=6)
        add_row('bpm',   '♥  BPM',   C['accent'],  60,  140)

        tk.Frame(p, bg=C['border'], height=1).pack(fill='x', padx=14, pady=6)
        add_row('acc_x', '↔  ACC X', '#a29bfe', -1, 1)
        add_row('acc_y', '↕  ACC Y', '#a29bfe', -1, 1)
        add_row('acc_z', '⊙  ACC Z', '#a29bfe', -1, 1)

        tk.Frame(p, bg=C['border'], height=1).pack(fill='x', padx=14, pady=6)
        add_row('jaw',   '⌇  Jaw',   C['yellow'], 0, 1)

    def _update_bar(self, key, value):
        if key in self._bars:
            self._bars[key].update(float(value))
            fmt = f'{value:+.2f}' if abs(value) < 100 else f'{value:.0f}'
            self._vlbls[key].config(text=fmt, fg=C['text'])

    # ── Tab: Routing ──────────────────────────────────────────────
    def _build_routing(self, p):
        tk.Label(p, text='ENTRADAS  →  DESTINOS',
                 bg=C['panel'], fg=C['dim'], font=('System', 9, 'bold')).pack(
                 anchor='w', padx=16, pady=(14, 8))

        grid = tk.Frame(p, bg=C['panel'])
        grid.pack(fill='x', padx=16)

        # Inputs
        in_f = tk.Frame(grid, bg=C['panel'])
        in_f.grid(row=0, column=0, sticky='nw')

        self._in_dots = {}
        for name, desc in [
            ('EEG',   '5 bandas × 4 canales'),
            ('ACC',   'Acelerómetro X Y Z'),
            ('PPG',   'Heartbeat / BPM'),
            ('JAW',   'Jaw clench'),
            ('BLINK', 'Parpadeo'),
        ]:
            row = tk.Frame(in_f, bg=C['panel'])
            row.pack(anchor='w', pady=3)
            dot = tk.Label(row, text='●', bg=C['panel'], fg=C['dim'], font=('System', 12))
            dot.pack(side='left')
            tk.Label(row, text=f'  Muse {name}', bg=C['panel'], fg=C['text'],
                     font=('System', 11)).pack(side='left')
            tk.Label(row, text=f'   {desc}', bg=C['panel'], fg=C['dim'],
                     font=('System', 9)).pack(side='left')
            self._in_dots[name] = dot

        # Arrow
        tk.Label(grid, text='  ──→  ', bg=C['panel'], fg=C['dim'],
                 font=('Menlo', 14)).grid(row=0, column=1, padx=12, sticky='n', pady=12)

        # Outputs
        out_f = tk.Frame(grid, bg=C['panel'])
        out_f.grid(row=0, column=2, sticky='nw')

        for name, detail, color in [
            ('TouchDesigner', 'OSC :5002',       C['blue']),
            ('Ableton Live',  'OSC :configurable', C['accent']),
            ('Web Live',      'Realtime / Supabase', C['green']),
        ]:
            row = tk.Frame(out_f, bg=C['panel'])
            row.pack(anchor='w', pady=3)
            tk.Label(row, text='●', bg=C['panel'], fg=color, font=('System', 12)).pack(side='left')
            tk.Label(row, text=f'  {name}', bg=C['panel'], fg=C['text'],
                     font=('System', 11)).pack(side='left')
            tk.Label(row, text=f'   {detail}', bg=C['panel'], fg=C['dim'],
                     font=('System', 9)).pack(side='left')

        tk.Frame(p, bg=C['border'], height=1).pack(fill='x', padx=16, pady=12)

        tk.Label(p, text='SEÑALES ACTIVAS (últimas recibidas)',
                 bg=C['panel'], fg=C['dim'], font=('System', 9, 'bold')).pack(
                 anchor='w', padx=16, pady=(0, 6))

        self._active_lbl = tk.Label(p, text='—  inicia AYANAMI para ver señales',
                                     bg=C['panel'], fg=C['dim'], font=('Menlo', 10))
        self._active_lbl.pack(anchor='w', padx=16)

    def _update_active_signals(self, state):
        active = []
        threshold = 0.05
        for band in ('delta', 'theta', 'alpha', 'beta', 'gamma'):
            if abs(state.get(band, 0)) > threshold:
                active.append(band)
        if state.get('bpm', 0) > 1:
            active.append('bpm')
        if abs(state.get('acc_x', 0)) > 0.01 or abs(state.get('acc_y', 0)) > 0.01:
            active.append('acc')
        self._active_lbl.config(text='  '.join(active) if active else '(sin datos aún)',
                                 fg=C['green'] if active else C['dim'])

    # ── Tab: Ableton Map ─────────────────────────────────────────
    def _build_map(self, p):
        tk.Label(p, text='Señal → Ruta OSC enviada a Ableton (M4L udpreceive)',
                 bg=C['panel'], fg=C['dim'], font=('System', 9, 'bold')).pack(
                 anchor='w', padx=12, pady=(12, 4))

        tv_frame = tk.Frame(p, bg=C['panel'])
        tv_frame.pack(fill='both', expand=True, padx=12, pady=4)

        style = ttk.Style()
        style.configure('Map.Treeview', background=C['entry'], fieldbackground=C['entry'],
                         foreground=C['text'], rowheight=26)
        style.configure('Map.Treeview.Heading', background=C['panel'], foreground=C['dim'])
        style.map('Map.Treeview', background=[('selected', '#1e1e5a')])

        self._tree = ttk.Treeview(tv_frame, columns=('signal', 'path'),
                                   show='headings', height=9, style='Map.Treeview')
        self._tree.heading('signal', text='Señal')
        self._tree.heading('path',   text='Ruta OSC')
        self._tree.column('signal', width=110, anchor='w')
        self._tree.column('path',   width=280, anchor='w')
        self._tree.pack(side='left', fill='both', expand=True)

        sb = ttk.Scrollbar(tv_frame, orient='vertical', command=self._tree.yview)
        sb.pack(side='right', fill='y')
        self._tree.config(yscrollcommand=sb.set)
        self._tree.bind('<Double-1>', self._on_tree_dclick)

        self._refresh_tree()

        # Edit row
        ef = tk.Frame(p, bg=C['panel'])
        ef.pack(fill='x', padx=12, pady=6)

        def lbl(text):
            tk.Label(ef, text=text, bg=C['panel'], fg=C['text'],
                     font=('System', 10)).pack(side='left')

        def entry(attr, width):
            var = tk.StringVar()
            setattr(self, attr, var)
            tk.Entry(ef, textvariable=var, width=width,
                     bg=C['entry'], fg=C['text'], insertbackground=C['text'],
                     relief='flat', font=('Menlo', 10)).pack(side='left', padx=4)

        lbl('Señal:');    entry('_new_sig',  10)
        lbl('  Ruta:');   entry('_new_path', 24)

        def btn(text, cmd, color=C['panel']):
            tk.Button(ef, text=text, command=cmd, bg=color, fg=C['text'],
                      relief='flat', font=('System', 10), cursor='hand2',
                      padx=6, pady=2).pack(side='left', padx=3)

        btn('+ Agregar', self._map_add,    C['border'])
        btn('✕ Quitar',  self._map_remove, C['bg'])

    def _refresh_tree(self):
        for item in self._tree.get_children():
            self._tree.delete(item)
        for sig, path in self.cfg.get('ableton_map', {}).items():
            self._tree.insert('', 'end', values=(sig, path))

    def _map_add(self):
        sig  = self._new_sig.get().strip()
        path = self._new_path.get().strip()
        if not sig or not path:
            return
        self.cfg.setdefault('ableton_map', {})[sig] = path
        self._refresh_tree()
        self._new_sig.set(''); self._new_path.set('')

    def _map_remove(self):
        for item in self._tree.selection():
            sig = self._tree.item(item, 'values')[0]
            self.cfg.get('ableton_map', {}).pop(sig, None)
        self._refresh_tree()

    def _on_tree_dclick(self, event):
        item = self._tree.identify_row(event.y)
        if not item:
            return
        sig, path = self._tree.item(item, 'values')
        self._new_sig.set(sig); self._new_path.set(path)
        self.cfg.get('ableton_map', {}).pop(sig, None)
        self._refresh_tree()

    # ── Tab: Log ─────────────────────────────────────────────────
    def _build_log(self, p):
        self._log_txt = scrolledtext.ScrolledText(
            p, bg='#080810', fg='#7fba00',
            font=('Menlo', 10), relief='flat',
            state='disabled', wrap='word'
        )
        self._log_txt.pack(fill='both', expand=True, padx=8, pady=8)

    def _log(self, text):
        self._log_txt.config(state='normal')
        self._log_txt.insert('end', text + '\n')
        self._log_txt.see('end')
        self._log_txt.config(state='disabled')

    # ── Start / Stop ─────────────────────────────────────────────
    def _toggle(self):
        if self._running:
            self._stop()
        else:
            self._start()

    def _start(self):
        self._save_cfg()
        cmd = [PYTHON_BIN, AYANAMI_PY, '--headless', '--config', CONFIG_FILE]
        try:
            self.proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                bufsize=1, text=True,
                cwd=HERE,
            )
        except Exception as e:
            messagebox.showerror('Error', f'No se pudo iniciar AYANAMI:\n{e}')
            return

        self._running = True
        self.start_btn.config(text='■  Detener', bg='#2d2d4a')
        self.status_lbl.config(text='● Iniciando…', fg=C['yellow'])
        self._log(f'▶ AYANAMI iniciado (modo: {self.cfg["mode"]})')

        threading.Thread(target=self._read_stdout, daemon=True).start()

    def _stop(self):
        if self.proc:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=3)
            except Exception:
                try: self.proc.kill()
                except Exception: pass
            self.proc = None
        self._running = False
        self.start_btn.config(text='▶  Iniciar', bg=C['accent'])
        self.status_lbl.config(text='● Detenido', fg=C['dim'])
        self._log('■ AYANAMI detenido')

    # ── Subprocess IO ────────────────────────────────────────────
    def _read_stdout(self):
        try:
            for line in self.proc.stdout:
                self.q.put(line.rstrip('\n'))
        except Exception:
            pass
        finally:
            self.q.put(None)

    def _poll(self):
        try:
            while True:
                item = self.q.get_nowait()
                if item is None:
                    if self._running:
                        self._stop()
                    break
                self._handle_line(item)
        except queue.Empty:
            pass
        self.after(100, self._poll)

    def _handle_line(self, line):
        if line.startswith('AYANAMI_STATE:'):
            try:
                state = json.loads(line[len('AYANAMI_STATE:'):])
                self._apply_state(state)
            except Exception:
                pass
            return
        if line.startswith('AYANAMI_STATUS:'):
            self._log(line[len('AYANAMI_STATUS:'):])
            return
        self._log(line)

    def _apply_state(self, state):
        for key in ('delta', 'theta', 'alpha', 'beta', 'gamma',
                    'bpm', 'acc_x', 'acc_y', 'acc_z', 'jaw'):
            if key in state:
                self._update_bar(key, state[key])

        phase = state.get('phase', '')
        if phase == 'running':
            self.status_lbl.config(text='● Activo', fg=C['green'])
        elif phase == 'calibrating':
            self.status_lbl.config(text='● Calibrando…', fg=C['yellow'])

        self._update_active_signals(state)


def main():
    app = AyanamiApp()
    app.mainloop()


if __name__ == '__main__':
    main()
