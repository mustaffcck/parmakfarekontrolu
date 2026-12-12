# Bagimsiz Hava Faresi

El hareketleriyle mouse kontrolü sağlar. Göz takibi sistemi yoktur. Program açıldığında el faresi otomatik olarak çalışır.

## Başlatma

`baslat.bat` dosyasına çift tıklayın. Eksik Python paketleri yalnızca ilk açılışta kurulur. El takip modeli (`hand_landmarker.task`) depoda hazır gelir; silinirse program açılırken otomatik indirir. Kamera izni gereklidir.

## Manuel Kurulum

```
pip install -r requirements.txt
python hava_faresi.py
```

Gereksinimler: Windows, Python 3.10–3.13 (`baslat.bat` kurulu olanı kendisi bulur), webcam.

## Kontroller

- `ESC`: Tek basışta programı, kamerayı ve tüm sistemi kapatır.
- `+` veya `=`: Hassasiyeti 0.1 artırır.
- `-`: Hassasiyeti 0.1 azaltır.
- Hassasiyet aralığı: 0.2x–3.0x.
- `A`: El faresi modunu açıp kapatır. Program ilk açıldığında mod zaten açıktır.
- `0`: El faresi modunu kapatır.
- İşaret parmağını hareket ettirerek imleci yönetin.
- Başparmak ve işaret parmağını kısa süre birleştirip ayırarak sol tıklayın.
- İki parmak birleşikken elinizi yukarı/aşağı hareket ettirerek kaydırın.

Mouse hareketi Windows üzerinde `ctypes` ile gerçekleştirilir.
