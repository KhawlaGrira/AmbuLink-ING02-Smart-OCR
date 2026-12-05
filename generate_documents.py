from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, features

DATA = Path('data')
DATA.mkdir(exist_ok=True)
FIELDS = ('company_name', 'tax_id', 'address')

DOCUMENTS = {
    'company_fr': {
        'language': 'fra',
        'title': "FICHE D'ENTREPRISE",
        'labels': ["Nom de l'entreprise", 'Matricule fiscal', 'Adresse'],
        'values': ['Nova Transit', '1234567', '12 rue des Oliviers, Tunis'],
        'footer': 'DOCUMENT FICTIF - TEST OCR'
    },
    'company_ar': {
        'language': 'ara',
        'title': 'بطاقة تعريف المؤسسة',
        'labels': ['اسم المؤسسة', 'المعرف الجبائي', 'العنوان'],
        'values': ['شركة الأفق للنقل', '7654321', 'شارع الياسمين، تونس'],
        'footer': 'وثيقة خيالية للاختبار'
    }
}


def get_font(language, size):
    paths = []
    if language == 'ara':
        paths += [Path('fonts/NotoSansArabic-Regular.ttf')]
    paths += [Path('C:/Windows/Fonts/arial.ttf')]
    if language == 'ara':
        paths += [Path('/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf')]
    paths += [Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    for path in paths:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    raise FileNotFoundError('Police compatible introuvable.')


def create_document(doc, path):
    rtl = doc['language'] == 'ara'
    im = Image.new('RGB', (1200, 800), 'white')
    draw = ImageDraw.Draw(im)
    x, anchor = (1100, 'rt') if rtl else (100, 'lt')

    def write(text, y, size, color='black', numeric=False):
        draw.text((x, y), text, font=get_font(doc['language'], size),
                  fill=color, anchor=anchor,
                  direction='rtl' if rtl and not numeric else 'ltr')

    write(doc['title'], 45, 40, '#174E6B')
    draw.line((75, 115, 1125, 115), fill='#174E6B', width=3)
    for i, (label, value) in enumerate(zip(doc['labels'], doc['values'])):
        y = 205 + 180 * i
        write(label, y - 50, 28, '#174E6B')
        write(value, y, 52, numeric=(i == 1))
    draw.line((75, 690, 1125, 690), fill='#174E6B', width=2)
    write(doc['footer'], 720, 28, '#174E6B')
    im.save(path, dpi=(300, 300))


if __name__ == '__main__':
    if not features.check('raqm'):
        raise RuntimeError('Pillow doit prendre en charge libraqm pour le texte arabe.')
    truth = {}
    for name, doc in DOCUMENTS.items():
        create_document(doc, DATA / f'{name}.png')
        truth[name] = dict(zip(FIELDS, doc['values']))
    (DATA / 'ground_truth.json').write_text(json.dumps(truth, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Fiches et vérité terrain générées.')
