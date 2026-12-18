import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageTk

from src.core import islemler as F

MAX_GENISLIK = 900
MAX_YUKSEKLIK = 520


class Uygulama:
    def __init__(self, kok: tk.Tk) -> None:
        self.kok = kok
        self.kok.title("Mini Foto Filtre")

        self.orijinal = None
        self.dizi = None
        self.taban = None
        self.tk_resim = None

        ust = tk.Frame(kok)
        ust.pack(fill="x", padx=8, pady=6)
        tk.Button(ust, text="Aç", command=self.ac).pack(side="left", padx=2)
        tk.Button(ust, text="Sıfırla", command=self.sifirla).pack(side="left", padx=2)
        tk.Button(ust, text="Kaydet", command=self.kaydet).pack(side="left", padx=2)

        self.resim_etiketi = tk.Label(kok, text="Bir fotoğraf açın",
                                      bg="#222", fg="white", width=60, height=15)
        self.resim_etiketi.pack(padx=8, pady=4)

        self._buton_cubugu([
            ("Gri",          lambda: self.uygula(F.gri)),
            ("Negatif",      lambda: self.uygula(F.negatif)),
            ("Eşik",         lambda: self.uygula(F.esik)),
            ("Sepya",        lambda: self.uygula(F.sepya)),
            ("Bulanık",      lambda: self.uygula(F.bulanik)),
            ("Kenar",        lambda: self.uygula(F.kenar)),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
            ("↻ Döndür",     lambda: self.uygula(F.dondur)),
            ("⇄ Aynala",     lambda: self.uygula(F.aynala)),
        ])

        cerceve = tk.Frame(kok)
        cerceve.pack(fill="x", padx=8, pady=4)
        tk.Label(cerceve, text="Parlaklık").pack(side="left")
        self.kaydirici = tk.Scale(cerceve, from_=-100, to=100,
                                  orient="horizontal", command=self.kaydir)
        self.kaydirici.pack(side="left", fill="x", expand=True)

        damga_cerceve = tk.Frame(kok)
        damga_cerceve.pack(fill="x", padx=8, pady=4)
        tk.Label(damga_cerceve, text="Damga yazısı:").pack(side="left")
        self.damga_metni = tk.Entry(damga_cerceve)
        self.damga_metni.pack(side="left", fill="x", expand=True, padx=4)
        tk.Button(damga_cerceve, text="Damgala", command=self.damgala).pack(side="left")

        self.durum = tk.Label(kok, text="Hazır.", anchor="w")
        self.durum.pack(fill="x", padx=8, pady=(0, 6))

    def _buton_cubugu(self, butonlar) -> None:
        satir = tk.Frame(self.kok)
        satir.pack(fill="x", padx=8, pady=4)
        for yazi, komut in butonlar:
            tk.Button(satir, text=yazi, command=komut).pack(side="left", padx=2)

    def goster(self) -> None:
        """Güncel numpy dizisini pencerede göster."""
        im = Image.fromarray(self.dizi.astype(np.uint8))
        im.thumbnail((MAX_GENISLIK, MAX_YUKSEKLIK))
        self.tk_resim = ImageTk.PhotoImage(im)   # referansı sakla!
        self.resim_etiketi.config(image=self.tk_resim, text="",
                                  width=im.width, height=im.height)

    def uygula(self, fn) -> None:
        """Filtreyi güncel görüntüye uygula (filtreler birikir)."""
        if self.dizi is None:
            return
        self.dizi = fn(self.dizi)
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text="Filtre uygulandı. (Sıfırla ile orijinale dönebilirsiniz.)")

    def kaydir(self, deger) -> None:
        """Kaydırıcı: tabana parlaklık ekle, birikmez."""
        if self.taban is None:
            return
        self.dizi = F.parlaklik(self.taban, int(float(deger)))
        self.goster()

    def damgala(self) -> None:
        if self.dizi is None:
            return
        metin = self.damga_metni.get().strip() or "© Foto Filtre"
        self.dizi = F.damga(self.dizi, metin)
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text=f"Damga eklendi: “{metin}”")

    def ac(self) -> None:
        yol = filedialog.askopenfilename(
            title="Fotoğraf seç",
            filetypes=[("Görüntüler", "*.png *.jpg *.jpeg *.bmp *.gif"), ("Tümü", "*.*")])
        if not yol:
            return
        try:
            self.orijinal = F.yukle(yol)
        except Exception as hata:
            messagebox.showerror("Hata", f"Dosya açılamadı:\n{hata}")
            return
        self.dizi = self.orijinal.copy()
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text=f"Açıldı: {yol}")

    def sifirla(self) -> None:
        if self.orijinal is None:
            return
        self.dizi = self.orijinal.copy()
        self.taban = self.dizi.copy()
        self.kaydirici.set(0)
        self.goster()
        self.durum.config(text="Orijinale dönüldü.")

    def kaydet(self) -> None:
        if self.dizi is None:
            return
        yol = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if not yol:
            return
        F.kaydet(self.dizi, yol)
        self.durum.config(text=f"Kaydedildi: {yol}")


def calistir() -> None:
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()