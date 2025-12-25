#!/usr/bin/env python3
"""
Calcolatore Soglia IRPEF/INPS
Calcola il reddito lordo IRPEF sottraendo le ritenute dal lordo busta paga
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime

MESI = [
    "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
    "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre",
    "13esima", "14esima"
]


class CalcolatoreIRPEF:
    def __init__(self, root):
        self.root = root
        self.root.title("Calcolatore Soglia IRPEF/INPS")
        self.root.geometry("1200x750")
        self.root.minsize(1200, 700)

        # Colori tema bianco-azzurro
        self.colori = {
            'sfondo': '#E8F4FC',       # Azzurro molto chiaro
            'sfondo_chiaro': '#F5FAFD', # Quasi bianco con sfumatura azzurra
            'azzurro': '#4A90D9',       # Azzurro medio
            'azzurro_scuro': '#2E6AB3', # Azzurro scuro
            'bianco': '#FFFFFF',
            'testo': '#1a1a1a'
        }

        # Configura stile
        self.configura_stile()

        # Anno di riferimento (parte dal 2026)
        self.anno = tk.IntVar(value=2026)

        # Soglia INPS default 2026
        self.soglia_inps = tk.DoubleVar(value=20029.55)

        # Variabili per ogni mese (dizionario di StringVar)
        self.mesi_data = {}
        for mese in MESI:
            self.mesi_data[mese] = {
                'lordo': tk.StringVar(value=""),
                'previdenziali': tk.StringVar(value=""),
                'credito_dl': tk.StringVar(value=""),
                'credito_art1': tk.StringVar(value=""),
                'fondo_categoria': tk.StringVar(value=""),
                'lordo_irpef': tk.StringVar(value="0,00")
            }

        # Altre entrate
        self.altre_entrate = []

        # Traccia l'anno precedente per il cambio anno
        self.anno_precedente = self.anno.get()

        self.setup_ui()
        self.carica_dati_automatico()

        # Salva automaticamente alla chiusura
        self.root.protocol("WM_DELETE_WINDOW", self.chiudi_app)

    def configura_stile(self):
        """Configura lo stile con colori bianco-azzurro"""
        self.root.configure(bg=self.colori['sfondo'])

        style = ttk.Style()
        style.theme_use('clam')

        # Frame
        style.configure('TFrame', background=self.colori['sfondo'])

        # Label
        style.configure('TLabel', background=self.colori['sfondo'], foreground=self.colori['testo'],
                       font=('Helvetica', 12))

        # LabelFrame
        style.configure('TLabelframe', background=self.colori['sfondo'])
        style.configure('TLabelframe.Label', background=self.colori['sfondo'],
                       foreground=self.colori['azzurro_scuro'], font=('Helvetica', 11, 'bold'))

        # Entry
        style.configure('TEntry', fieldbackground=self.colori['bianco'], font=('Helvetica', 12))

        # Button
        style.configure('TButton', background=self.colori['azzurro'], foreground=self.colori['bianco'],
                       font=('Helvetica', 11))
        style.map('TButton',
                 background=[('active', self.colori['azzurro_scuro'])],
                 foreground=[('active', self.colori['bianco'])])

        # Notebook (tabs)
        style.configure('TNotebook', background=self.colori['sfondo'])
        style.configure('TNotebook.Tab', background=self.colori['sfondo_chiaro'],
                       foreground=self.colori['testo'], padding=[15, 5])
        style.map('TNotebook.Tab',
                 background=[('selected', self.colori['azzurro'])],
                 foreground=[('selected', self.colori['bianco'])])

        # Spinbox
        style.configure('TSpinbox', fieldbackground=self.colori['bianco'])

        # Treeview
        style.configure('Treeview', background=self.colori['bianco'],
                       fieldbackground=self.colori['bianco'], foreground=self.colori['testo'])
        style.configure('Treeview.Heading', background=self.colori['azzurro'],
                       foreground=self.colori['bianco'], font=('Helvetica', 10, 'bold'))

    def setup_ui(self):
        # Frame principale con scroll
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Titolo con anno
        frame_titolo = ttk.Frame(main_frame)
        frame_titolo.pack(pady=(0, 10))

        ttk.Label(frame_titolo, text="Calcolatore Soglia Guadagni Lordi IRPEF - Anno",
                  font=('Helvetica', 16, 'bold')).pack(side=tk.LEFT)

        spinbox_anno = ttk.Spinbox(frame_titolo, from_=2026, to=2036,
                                    textvariable=self.anno, width=6,
                                    font=('Helvetica', 16, 'bold'),
                                    command=self.cambio_anno)
        spinbox_anno.bind('<Return>', lambda e: self.cambio_anno())
        spinbox_anno.pack(side=tk.LEFT, padx=5)

        # Frame soglia INPS
        frame_soglia = ttk.LabelFrame(main_frame, text="Soglia INPS", padding="10")
        frame_soglia.pack(fill=tk.X, pady=(0, 10))

        lbl_soglia = tk.Label(frame_soglia, text="Soglia INPS annuale:",
                              font=('Helvetica', 13, 'bold'), fg='#CC0000',
                              bg=self.colori['sfondo'])
        lbl_soglia.pack(side=tk.LEFT)
        entry_soglia = ttk.Entry(frame_soglia, textvariable=self.soglia_inps, width=15)
        entry_soglia.pack(side=tk.LEFT, padx=5)
        ttk.Label(frame_soglia, text="EUR").pack(side=tk.LEFT)

        # Frame centrale con notebook a sinistra e riepilogo a destra
        frame_centrale = ttk.Frame(main_frame)
        frame_centrale.pack(fill=tk.Y, anchor='nw', pady=10)

        # Notebook per le tab (sinistra) - non espandere
        notebook = ttk.Notebook(frame_centrale)
        notebook.pack(side=tk.LEFT, anchor='nw')

        # Tab Stipendi Mensili
        tab_stipendi = ttk.Frame(notebook, padding="2")
        notebook.add(tab_stipendi, text="Stipendi Mensili")

        # Tab Altre Entrate
        tab_altre = ttk.Frame(notebook, padding="2")
        notebook.add(tab_altre, text="Altre Entrate")

        self.setup_tab_stipendi(tab_stipendi)
        self.setup_tab_altre_entrate(tab_altre)

        # Frame riepilogo (destra) - subito dopo notebook
        frame_riepilogo = ttk.LabelFrame(frame_centrale, text="Riepilogo", padding="15")
        frame_riepilogo.pack(side=tk.LEFT, anchor='nw', padx=(15, 0))

        self.setup_riepilogo(frame_riepilogo)

        # Frame bottoni
        frame_bottoni = ttk.Frame(main_frame)
        frame_bottoni.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(frame_bottoni, text="Istruzioni", command=self.mostra_istruzioni).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_bottoni, text="Salva Dati", command=self.salva_dati).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_bottoni, text="Carica Dati", command=self.carica_dati).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_bottoni, text="Nuovo Anno", command=self.nuovo_anno).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_bottoni, text="Calcola", command=self.calcola_totali).pack(side=tk.RIGHT, padx=5)

    def setup_tab_stipendi(self, parent):
        # Frame griglia senza scrollbar - non espandere
        griglia_frame = ttk.Frame(parent)
        griglia_frame.pack(anchor='nw')

        # Intestazioni colonne
        headers = ["Mese", "Lordo Totale", "Tratt. Previd.", "Credito DL",
                   "Credito Art.1", "Fondo Categoria", "Lordo IRPEF"]

        for col, header in enumerate(headers):
            lbl = ttk.Label(griglia_frame, text=header, font=('Helvetica', 10, 'bold'))
            lbl.grid(row=0, column=col, padx=5, pady=5, sticky='w')

        # Righe per ogni mese
        self.entries = {}
        for row, mese in enumerate(MESI, start=1):
            self.entries[mese] = {}

            # Nome mese
            ttk.Label(griglia_frame, text=mese, width=12).grid(row=row, column=0, padx=5, pady=2, sticky='w')

            # Lordo Totale
            e_lordo = ttk.Entry(griglia_frame, textvariable=self.mesi_data[mese]['lordo'], width=12)
            e_lordo.grid(row=row, column=1, padx=5, pady=2)
            e_lordo.bind('<FocusOut>', lambda e, m=mese: self.calcola_riga(m))
            e_lordo.bind('<Return>', lambda e, m=mese: self.calcola_riga(m))

            # Trattenute Previdenziali
            e_prev = ttk.Entry(griglia_frame, textvariable=self.mesi_data[mese]['previdenziali'], width=12)
            e_prev.grid(row=row, column=2, padx=5, pady=2)
            e_prev.bind('<FocusOut>', lambda e, m=mese: self.calcola_riga(m))
            e_prev.bind('<Return>', lambda e, m=mese: self.calcola_riga(m))

            # Credito DL
            e_dl = ttk.Entry(griglia_frame, textvariable=self.mesi_data[mese]['credito_dl'], width=12)
            e_dl.grid(row=row, column=3, padx=5, pady=2)
            e_dl.bind('<FocusOut>', lambda e, m=mese: self.calcola_riga(m))
            e_dl.bind('<Return>', lambda e, m=mese: self.calcola_riga(m))

            # Credito Art.1
            e_art1 = ttk.Entry(griglia_frame, textvariable=self.mesi_data[mese]['credito_art1'], width=12)
            e_art1.grid(row=row, column=4, padx=5, pady=2)
            e_art1.bind('<FocusOut>', lambda e, m=mese: self.calcola_riga(m))
            e_art1.bind('<Return>', lambda e, m=mese: self.calcola_riga(m))

            # Fondo Categoria
            e_fondo = ttk.Entry(griglia_frame, textvariable=self.mesi_data[mese]['fondo_categoria'], width=12)
            e_fondo.grid(row=row, column=5, padx=5, pady=2)
            e_fondo.bind('<FocusOut>', lambda e, m=mese: self.calcola_riga(m))
            e_fondo.bind('<Return>', lambda e, m=mese: self.calcola_riga(m))

            # Lordo IRPEF (calcolato, non editabile)
            lbl_irpef = ttk.Label(griglia_frame, textvariable=self.mesi_data[mese]['lordo_irpef'],
                                  width=10, font=('Helvetica', 10, 'bold'), anchor='e')
            lbl_irpef.grid(row=row, column=6, padx=(5, 2), pady=2)

        # Riga totali
        ttk.Separator(griglia_frame, orient='horizontal').grid(row=len(MESI)+1, column=0,
                                                                columnspan=7, sticky='ew', pady=10)

        ttk.Label(griglia_frame, text="TOTALI", font=('Helvetica', 11, 'bold')).grid(
            row=len(MESI)+2, column=0, padx=5, pady=5, sticky='w')

        self.lbl_tot_lordo = ttk.Label(griglia_frame, text="0,00", font=('Helvetica', 10, 'bold'), anchor='e')
        self.lbl_tot_lordo.grid(row=len(MESI)+2, column=1, padx=5, pady=5)

        self.lbl_tot_prev = ttk.Label(griglia_frame, text="0,00", font=('Helvetica', 10, 'bold'), anchor='e')
        self.lbl_tot_prev.grid(row=len(MESI)+2, column=2, padx=5, pady=5)

        self.lbl_tot_dl = ttk.Label(griglia_frame, text="0,00", font=('Helvetica', 10, 'bold'), anchor='e')
        self.lbl_tot_dl.grid(row=len(MESI)+2, column=3, padx=5, pady=5)

        self.lbl_tot_art1 = ttk.Label(griglia_frame, text="0,00", font=('Helvetica', 10, 'bold'), anchor='e')
        self.lbl_tot_art1.grid(row=len(MESI)+2, column=4, padx=5, pady=5)

        self.lbl_tot_fondo = ttk.Label(griglia_frame, text="0,00", font=('Helvetica', 10, 'bold'), anchor='e')
        self.lbl_tot_fondo.grid(row=len(MESI)+2, column=5, padx=5, pady=5)

        self.lbl_tot_irpef = ttk.Label(griglia_frame, text="0,00", font=('Helvetica', 11, 'bold'),
                                        foreground='blue', anchor='e')
        self.lbl_tot_irpef.grid(row=len(MESI)+2, column=6, padx=(5, 2), pady=5)

    def setup_tab_altre_entrate(self, parent):
        # Frame per aggiungere nuova entrata
        frame_nuova = ttk.LabelFrame(parent, text="Aggiungi Altra Entrata", padding="10")
        frame_nuova.pack(fill=tk.X, pady=(0, 10))

        row = ttk.Frame(frame_nuova)
        row.pack(fill=tk.X, pady=2)

        ttk.Label(row, text="Descrizione:").pack(side=tk.LEFT)
        self.entry_altra_desc = ttk.Entry(row, width=25)
        self.entry_altra_desc.pack(side=tk.LEFT, padx=5)

        ttk.Label(row, text="Importo:").pack(side=tk.LEFT, padx=(10, 0))
        self.entry_altra_importo = ttk.Entry(row, width=12)
        self.entry_altra_importo.pack(side=tk.LEFT, padx=5)

        ttk.Button(row, text="Aggiungi", command=self.aggiungi_altra_entrata).pack(side=tk.RIGHT, padx=5)

        # Treeview per altre entrate
        frame_tree = ttk.Frame(parent)
        frame_tree.pack(fill=tk.BOTH, expand=True)

        columns = ('descrizione', 'importo')
        self.tree_altre = ttk.Treeview(frame_tree, columns=columns, show='headings', height=8)

        self.tree_altre.heading('descrizione', text='Descrizione')
        self.tree_altre.heading('importo', text='Importo Lordo IRPEF')

        self.tree_altre.column('descrizione', width=250)
        self.tree_altre.column('importo', width=100, anchor='e')

        self.tree_altre.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Bottone elimina
        ttk.Button(parent, text="Elimina Entrata Selezionata",
                  command=self.elimina_altra_entrata).pack(pady=5)

    def setup_riepilogo(self, parent):
        # Griglia riepilogo
        self.lbl_totale_stipendi = ttk.Label(parent, text="Totale Lordo IRPEF (Stipendi): 0,00 EUR",
                                              font=('Helvetica', 11))
        self.lbl_totale_stipendi.grid(row=0, column=0, sticky='w', pady=2)

        self.lbl_totale_altre = ttk.Label(parent, text="Totale Altre Entrate: 0,00 EUR",
                                           font=('Helvetica', 11))
        self.lbl_totale_altre.grid(row=1, column=0, sticky='w', pady=2)

        ttk.Separator(parent, orient='horizontal').grid(row=2, column=0, columnspan=2, sticky='ew', pady=5)

        self.lbl_totale_incassi = ttk.Label(parent, text="TOTALE INCASSI: 0,00 EUR",
                                             font=('Helvetica', 12, 'bold'))
        self.lbl_totale_incassi.grid(row=3, column=0, sticky='w', pady=2)

        self.lbl_soglia = ttk.Label(parent, text="Soglia INPS: 20.029,55 EUR",
                                     font=('Helvetica', 11))
        self.lbl_soglia.grid(row=4, column=0, sticky='w', pady=2)

        self.lbl_rimanenza = ttk.Label(parent, text="RIMANENZA SOGLIA: 20.029,55 EUR",
                                        font=('Helvetica', 12, 'bold'))
        self.lbl_rimanenza.grid(row=5, column=0, sticky='w', pady=2)

        self.lbl_stato = ttk.Label(parent, text="", font=('Helvetica', 12, 'bold'))
        self.lbl_stato.grid(row=6, column=0, sticky='w', pady=5)

    def parse_float(self, value):
        """Converte stringa in float, gestendo valori vuoti"""
        if not value or value.strip() == '':
            return 0.0
        try:
            return float(value.replace(',', '.').replace(' ', ''))
        except ValueError:
            return 0.0

    def format_currency(self, value):
        """Formatta numero come valuta"""
        return f"{value:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

    def calcola_riga(self, mese):
        """Calcola il lordo IRPEF per un singolo mese"""
        data = self.mesi_data[mese]

        lordo = self.parse_float(data['lordo'].get())
        previdenziali = self.parse_float(data['previdenziali'].get())
        credito_dl = self.parse_float(data['credito_dl'].get())
        credito_art1 = self.parse_float(data['credito_art1'].get())
        fondo_categoria = self.parse_float(data['fondo_categoria'].get())

        lordo_irpef = lordo - previdenziali - credito_dl - credito_art1 - fondo_categoria
        data['lordo_irpef'].set(self.format_currency(lordo_irpef))

        self.calcola_totali()

    def calcola_totali(self):
        # Totali per colonna
        tot_lordo = 0
        tot_prev = 0
        tot_dl = 0
        tot_art1 = 0
        tot_fondo = 0
        tot_irpef = 0

        for mese in MESI:
            data = self.mesi_data[mese]
            tot_lordo += self.parse_float(data['lordo'].get())
            tot_prev += self.parse_float(data['previdenziali'].get())
            tot_dl += self.parse_float(data['credito_dl'].get())
            tot_art1 += self.parse_float(data['credito_art1'].get())
            tot_fondo += self.parse_float(data['fondo_categoria'].get())
            tot_irpef += self.parse_float(data['lordo_irpef'].get())

        # Aggiorna labels totali nella griglia
        self.lbl_tot_lordo.config(text=self.format_currency(tot_lordo))
        self.lbl_tot_prev.config(text=self.format_currency(tot_prev))
        self.lbl_tot_dl.config(text=self.format_currency(tot_dl))
        self.lbl_tot_art1.config(text=self.format_currency(tot_art1))
        self.lbl_tot_fondo.config(text=self.format_currency(tot_fondo))
        self.lbl_tot_irpef.config(text=self.format_currency(tot_irpef))

        # Totale altre entrate
        totale_altre = sum(e['importo'] for e in self.altre_entrate)

        # Totale incassi
        totale_incassi = tot_irpef + totale_altre

        # Soglia e rimanenza
        soglia = self.soglia_inps.get()
        rimanenza = soglia - totale_incassi

        # Aggiorna labels riepilogo
        self.lbl_totale_stipendi.config(
            text=f"Totale Lordo IRPEF (Stipendi): {self.format_currency(tot_irpef)} EUR")
        self.lbl_totale_altre.config(
            text=f"Totale Altre Entrate: {self.format_currency(totale_altre)} EUR")
        self.lbl_totale_incassi.config(
            text=f"TOTALE INCASSI: {self.format_currency(totale_incassi)} EUR")
        self.lbl_soglia.config(
            text=f"Soglia INPS: {self.format_currency(soglia)} EUR")
        self.lbl_rimanenza.config(
            text=f"RIMANENZA SOGLIA: {self.format_currency(rimanenza)} EUR")

        # Stato soglia
        if rimanenza > 0:
            self.lbl_stato.config(
                text=f"OK - Sotto la soglia di {self.format_currency(rimanenza)} EUR",
                foreground='green')
        elif rimanenza == 0:
            self.lbl_stato.config(
                text="ATTENZIONE - Soglia raggiunta esattamente!",
                foreground='orange')
        else:
            self.lbl_stato.config(
                text=f"SUPERATA SOGLIA di {self.format_currency(abs(rimanenza))} EUR",
                foreground='red')

    def aggiungi_altra_entrata(self):
        descrizione = self.entry_altra_desc.get().strip()
        if not descrizione:
            messagebox.showwarning("Attenzione", "Inserire una descrizione")
            return

        importo = self.parse_float(self.entry_altra_importo.get())

        entrata = {
            'descrizione': descrizione,
            'importo': importo
        }
        self.altre_entrate.append(entrata)

        self.tree_altre.insert('', 'end', values=(
            descrizione,
            self.format_currency(importo)
        ))

        self.entry_altra_desc.delete(0, tk.END)
        self.entry_altra_importo.delete(0, tk.END)

        self.calcola_totali()

    def elimina_altra_entrata(self):
        selected = self.tree_altre.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Selezionare un'entrata da eliminare")
            return

        idx = self.tree_altre.index(selected[0])
        self.altre_entrate.pop(idx)
        self.tree_altre.delete(selected[0])
        self.calcola_totali()

    def salva_dati(self):
        anno = self.anno.get()
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            initialfile=f"dati_irpef_{anno}.json"
        )
        if not filename:
            return

        # Raccogli dati mesi
        mesi_salvati = {}
        for mese in MESI:
            mesi_salvati[mese] = {
                'lordo': self.mesi_data[mese]['lordo'].get(),
                'previdenziali': self.mesi_data[mese]['previdenziali'].get(),
                'credito_dl': self.mesi_data[mese]['credito_dl'].get(),
                'credito_art1': self.mesi_data[mese]['credito_art1'].get(),
                'fondo_categoria': self.mesi_data[mese]['fondo_categoria'].get()
            }

        dati = {
            'anno': self.anno.get(),
            'soglia_inps': self.soglia_inps.get(),
            'mesi': mesi_salvati,
            'altre_entrate': self.altre_entrate
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(dati, f, indent=2, ensure_ascii=False)

        messagebox.showinfo("Salvataggio", "Dati salvati correttamente!")

    def carica_dati(self):
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json")]
        )
        if not filename:
            return

        self.carica_file(filename)

    def carica_file(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                dati = json.load(f)
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile caricare il file: {e}")
            return

        # Carica anno
        if 'anno' in dati:
            self.anno.set(dati['anno'])

        # Carica soglia
        if 'soglia_inps' in dati:
            self.soglia_inps.set(dati['soglia_inps'])

        # Carica mesi
        if 'mesi' in dati:
            for mese in MESI:
                if mese in dati['mesi']:
                    m = dati['mesi'][mese]
                    self.mesi_data[mese]['lordo'].set(m.get('lordo', ''))
                    self.mesi_data[mese]['previdenziali'].set(m.get('previdenziali', ''))
                    self.mesi_data[mese]['credito_dl'].set(m.get('credito_dl', ''))
                    self.mesi_data[mese]['credito_art1'].set(m.get('credito_art1', ''))
                    self.mesi_data[mese]['fondo_categoria'].set(m.get('fondo_categoria', ''))
                    self.calcola_riga(mese)

        # Pulisci e carica altre entrate
        self.altre_entrate = []
        for item in self.tree_altre.get_children():
            self.tree_altre.delete(item)

        for entrata in dati.get('altre_entrate', []):
            self.altre_entrate.append(entrata)
            self.tree_altre.insert('', 'end', values=(
                entrata['descrizione'],
                self.format_currency(entrata['importo'])
            ))

        self.calcola_totali()
        messagebox.showinfo("Caricamento", "Dati caricati correttamente!")

    def carica_dati_automatico(self):
        """Carica automaticamente i dati dell'anno corrente se esistono"""
        filename = self.get_file_anno()
        if os.path.exists(filename):
            self.carica_file_silenzioso(filename)

    def nuovo_anno(self):
        if messagebox.askyesno("Nuovo Anno", "Vuoi iniziare un nuovo anno? I dati correnti verranno cancellati."):
            # Pulisci tutti i mesi
            for mese in MESI:
                self.mesi_data[mese]['lordo'].set('')
                self.mesi_data[mese]['previdenziali'].set('')
                self.mesi_data[mese]['credito_dl'].set('')
                self.mesi_data[mese]['credito_art1'].set('')
                self.mesi_data[mese]['fondo_categoria'].set('')
                self.mesi_data[mese]['lordo_irpef'].set('0,00')

            # Pulisci altre entrate
            self.altre_entrate = []
            for item in self.tree_altre.get_children():
                self.tree_altre.delete(item)

            self.calcola_totali()

    def get_file_anno(self, anno=None):
        """Restituisce il percorso del file per l'anno specificato"""
        if anno is None:
            anno = self.anno.get()
        return os.path.join(os.path.dirname(__file__), f"dati_irpef_{anno}.json")

    def cambio_anno(self):
        """Gestisce il cambio di anno: salva i dati dell'anno precedente e carica quelli del nuovo"""
        # Salva i dati dell'anno precedente
        self.salva_dati_auto(self.anno_precedente)

        # Aggiorna l'anno precedente
        self.anno_precedente = self.anno.get()

        # Carica i dati del nuovo anno (se esistono) o pulisci
        filename = self.get_file_anno()
        if os.path.exists(filename):
            self.carica_file_silenzioso(filename)
        else:
            self.pulisci_dati()

    def salva_dati_auto(self, anno=None):
        """Salva automaticamente senza dialogo"""
        if anno is None:
            anno = self.anno.get()

        # Raccogli dati mesi
        mesi_salvati = {}
        for mese in MESI:
            mesi_salvati[mese] = {
                'lordo': self.mesi_data[mese]['lordo'].get(),
                'previdenziali': self.mesi_data[mese]['previdenziali'].get(),
                'credito_dl': self.mesi_data[mese]['credito_dl'].get(),
                'credito_art1': self.mesi_data[mese]['credito_art1'].get(),
                'fondo_categoria': self.mesi_data[mese]['fondo_categoria'].get()
            }

        dati = {
            'anno': anno,
            'soglia_inps': self.soglia_inps.get(),
            'mesi': mesi_salvati,
            'altre_entrate': self.altre_entrate
        }

        filename = self.get_file_anno(anno)
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(dati, f, indent=2, ensure_ascii=False)

    def carica_file_silenzioso(self, filename):
        """Carica un file senza mostrare messaggi"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                dati = json.load(f)
        except Exception:
            return

        # Carica soglia
        if 'soglia_inps' in dati:
            self.soglia_inps.set(dati['soglia_inps'])

        # Carica mesi
        if 'mesi' in dati:
            for mese in MESI:
                if mese in dati['mesi']:
                    m = dati['mesi'][mese]
                    self.mesi_data[mese]['lordo'].set(m.get('lordo', ''))
                    self.mesi_data[mese]['previdenziali'].set(m.get('previdenziali', ''))
                    self.mesi_data[mese]['credito_dl'].set(m.get('credito_dl', ''))
                    self.mesi_data[mese]['credito_art1'].set(m.get('credito_art1', ''))
                    self.mesi_data[mese]['fondo_categoria'].set(m.get('fondo_categoria', ''))
                    self.calcola_riga(mese)

        # Pulisci e carica altre entrate
        self.altre_entrate = []
        for item in self.tree_altre.get_children():
            self.tree_altre.delete(item)

        for entrata in dati.get('altre_entrate', []):
            self.altre_entrate.append(entrata)
            self.tree_altre.insert('', 'end', values=(
                entrata['descrizione'],
                self.format_currency(entrata['importo'])
            ))

        self.calcola_totali()

    def pulisci_dati(self):
        """Pulisce tutti i dati senza chiedere conferma"""
        for mese in MESI:
            self.mesi_data[mese]['lordo'].set('')
            self.mesi_data[mese]['previdenziali'].set('')
            self.mesi_data[mese]['credito_dl'].set('')
            self.mesi_data[mese]['credito_art1'].set('')
            self.mesi_data[mese]['fondo_categoria'].set('')
            self.mesi_data[mese]['lordo_irpef'].set('0,00')

        self.altre_entrate = []
        for item in self.tree_altre.get_children():
            self.tree_altre.delete(item)

        self.calcola_totali()

    def chiudi_app(self):
        """Salva e chiudi l'applicazione"""
        self.salva_dati_auto()
        self.root.destroy()

    def mostra_istruzioni(self):
        """Mostra finestra popup con le istruzioni"""
        testo_istruzioni = """ISTRUZIONI - CALCOLATORE SOGLIA IRPEF/INPS

Questo programma serve a calcolare il reddito lordo ai fini IRPEF,
sottraendo dal lordo della busta paga le varie trattenute, per verificare
se si supera o meno la soglia INPS annuale.


ANNO DI RIFERIMENTO
-------------------
In alto puoi selezionare l'anno di riferimento. Cambiando anno, i dati
vengono salvati automaticamente e vengono caricati i dati del nuovo anno
(se esistenti).


SOGLIA INPS ANNUALE
-------------------
Inserisci qui la soglia INPS per l'anno in corso (es. 19.772 EUR per il 2025).
Questo valore viene usato per calcolare quanto margine hai prima di superare
la soglia.


TAB "STIPENDI MENSILI"
----------------------
Per ogni mese (da Gennaio a Dicembre, più 13esima e 14esima) puoi inserire:

- LORDO TOTALE: L'importo lordo totale della busta paga

- TRATT. PREVID.: Le trattenute previdenziali (contributi INPS/INPDAP)

- CREDITO DL: Il credito D.L. 03/2020 (bonus 100 euro ex Renzi)

- CREDITO ART.1: Il credito Art.1 Comma 4 L. 207/2024

- FONDO CATEGORIA: Versamenti a fondi pensione di categoria (es. Espero,
  Cometa, ecc.)

- LORDO IRPEF: Calcolato automaticamente come:
  Lordo Totale - Tratt. Previd. - Credito DL - Credito Art.1 - Fondo Categoria

In fondo alla tabella trovi i TOTALI di tutte le colonne.


TAB "ALTRE ENTRATE"
-------------------
Qui puoi inserire altre entrate che concorrono al reddito lordo IRPEF:
- Rendite immobiliari
- Proventi da investimenti (Directa, Fineco, Trade Republic, ecc.)
- TFR
- Arretrati anni precedenti
- Qualsiasi altra entrata tassabile

Per ogni entrata inserisci una descrizione e l'importo lordo IRPEF.


RIEPILOGO
---------
Il pannello a destra mostra:

- TOTALE LORDO IRPEF (STIPENDI): Somma dei lordi IRPEF mensili

- TOTALE ALTRE ENTRATE: Somma delle altre entrate inserite

- TOTALE INCASSI: Somma totale di stipendi + altre entrate

- SOGLIA INPS: La soglia che hai impostato

- RIMANENZA SOGLIA: Quanto margine hai prima di superare la soglia
  (positivo = sotto soglia, negativo = sopra soglia)

- STATO: Indicatore colorato
  - VERDE: Sei sotto la soglia
  - ARANCIONE: Hai raggiunto esattamente la soglia
  - ROSSO: Hai superato la soglia


PULSANTI
--------
- ISTRUZIONI: Mostra questa finestra

- SALVA DATI: Salva i dati in un file JSON a tua scelta (per backup o export)

- CARICA DATI: Carica dati da un file JSON esterno

- NUOVO ANNO: Azzera tutti i dati per iniziare un nuovo anno

- CALCOLA: Ricalcola tutti i totali (normalmente avviene in automatico)


SALVATAGGIO AUTOMATICO
----------------------
I dati vengono salvati automaticamente:
- Quando cambi anno
- Quando chiudi il programma

I file vengono salvati nella stessa cartella del programma con il nome
"dati_irpef_ANNO.json" (es. dati_irpef_2025.json).

All'avvio, il programma carica automaticamente i dati dell'anno corrente
se presenti.
"""

        # Crea finestra popup
        popup = tk.Toplevel(self.root)
        popup.title("Istruzioni")
        popup.geometry("650x500")
        popup.resizable(True, True)

        # Frame con padding
        frame = ttk.Frame(popup, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        # Text widget con scrollbar
        text_frame = ttk.Frame(frame)
        text_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=('Helvetica', 11),
                              yscrollcommand=scrollbar.set)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)

        text_widget.insert(tk.END, testo_istruzioni)
        text_widget.config(state=tk.DISABLED)  # Rendi il testo non modificabile

        # Bottone chiudi
        ttk.Button(frame, text="Chiudi", command=popup.destroy).pack(pady=(10, 0))


def main():
    root = tk.Tk()
    app = CalcolatoreIRPEF(root)
    root.mainloop()


if __name__ == "__main__":
    main()
