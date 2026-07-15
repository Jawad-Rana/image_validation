# Image Validator Web App

Ye ek simple Flask app hai jo CSV file se images uthata hai, unhe ek professional
viewer mein dikhata hai, aur har image ke liye **True / False** validation CSV mein
save karta hai (`image_validation` naam ke naye column mein).

## Features
- Category aur Brand ke dropdown filters
- Har filter pe live count (kitni images match hui)
- Bara, clear image viewer (left/right arrow se navigate karein)
- True (✓) / False (✕) buttons — click karte hi CSV mein turant save ho jata hai
- Keyboard shortcuts: `←` `→` navigate, `T` = True, `F` = False
- Status filter: All / Pending / True / False (dubara review karna ho to)

## Setup (pehli martaba)

```bash
cd image_validator
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Apni CSV lagana

`app.py` file kholein, upar **CONFIG** section hai:

```python
CSV_PATH = "data.csv"                # <-- apni CSV ka path/naam
IMAGE_URL_COL = "image_url"          # <-- main image link wala column
CATEGORY_COL = "category"            # <-- category wala column
STORE_ID_COL = "store_id"            # <-- store/brand id wala column
VALIDATION_COL = "image_validation"  # <-- yeh naya column apne aap banega

TWO_D_ICON_COL = "two_d_icon"
TWO_D_ICON_BASE_URL = "https://zory-temporary-uploads-backup.s3.ap-south-1.amazonaws.com"

STORE_BRAND_MAP = {
    21: "mesaky", 50: "cityw", 54: "panhome", 58: "ikea",
    60: "alrugaib", 62: "abyat", 64: "homecentre", 100: "baytonia",
}
```

**Brand kaise ban raha hai:** is CSV mein alag se "brand" column nahi tha, isliye
`store_id` (jo sirf 8 unique values hain) ko `STORE_BRAND_MAP` ke zariye readable
naam (jaise `alrugaib`, `ikea`) mein convert kar diya jata hai. Agar aapki CSV
mein naya store_id aaye jo map mein na ho, wo apne aap store_id number hi
dikha dega — bas `STORE_BRAND_MAP` mein naya entry add kar dein.

**2D Icon kaise ban raha hai:** `two_d_icon` column mein sirf relative path hota
hai (jaise `2D_icons/alrugaib/sofa-55942.svg`). App khud `TWO_D_ICON_BASE_URL`
ke aage yeh path laga kar poora link bana leta hai aur usse ek chhoti si box mein
main image ke sath dikhata hai.

CSV file ko `image_validator` folder ke andar rakh dein (ya CSV_PATH mein
uska pura path likh dein, jaise `"C:/Users/.../my_images.csv"`).

## Chalana

```bash
python app.py
```

Browser mein kholein: **http://127.0.0.1:5000**

## Kaam kaise karta hai

1. Jab aap True ya False pe click karte hain, backend seedha aapki CSV file
   ko dobara likh deta hai (`df.to_csv`) — yani validation turant save ho jati hai.
2. `image_validation` column pehli baar khud bann jayega agar CSV mein pehle se
   na ho.
3. Agar dubara app khol ke pehle se review ki hui images dekhni hon, to
   "Status" filter mein **True** ya **False** select kar lein.

## Note

- Agar images URLs internet pe hain (jaise `https://...jpg`), to internet
  connection chahiye hoga taake browser images load kar sake.
- Agar images local files hain, to unka path CSV mein sahi tarah likha hona
  chahiye (ya unhe `static/images/` folder mein rakh kar relative path use karein).
