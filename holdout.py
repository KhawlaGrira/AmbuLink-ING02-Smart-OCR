"""Generate a separate synthetic holdout, then evaluate ONE preselected profile."""
import argparse
import os
from pathlib import Path
from PIL import Image, ImageFilter, features
from generate_documents import DOCUMENTS, create_document
from engineering import write_json
from ocr import FIELDS
from optimize import compare

CASES = [
    ('fr_c', 'fra', ['Fiction Verger', '0713842', '16 rue des Fleurs, Sfax']),
    ('fr_d', 'fra', ['Transit Imaginaire', '6290418', '5 avenue du Lac, Tunis']),
    ('ar_c', 'ara', ['شركة السحاب للخدمات', '0861935', 'شارع النخيل، صفاقس']),
    ('ar_d', 'ara', ['مؤسسة البستان للنقل', '9316720', 'نهج البرتقال، بنزرت']),
]


def generate(root):
    if root.exists():
        raise ValueError('Holdout directory already exists; preserve it instead of regenerating')
    if not features.check('raqm'):
        raise RuntimeError('RAQM required')
    root.mkdir(parents=True)
    manifest, truth = {}, {}
    for name, lang, values in CASES:
        template = DOCUMENTS['company_fr' if lang == 'fra' else 'company_ar']
        clean = root / f'{name}_clean.png'
        create_document({**template, 'values': values}, clean)
        stress = root / f'{name}_stress.jpg'
        with Image.open(clean) as image:
            image.resize((900, 600), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(0.7)).save(stress, quality=45)
        for condition, path in [('clean', clean), ('stress', stress)]:
            key = f'{name}_{condition}'
            manifest[key] = {'file': path.name, 'language': lang, 'condition': condition, 'base_document': name}
            truth[key] = dict(zip(FIELDS, values))
    write_json(root / 'manifest.json', manifest)
    write_json(root / 'ground_truth.json', truth)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['adaptive', 'adaptive_best'], required=True)
    p.add_argument('--best-dir', type=Path)
    p.add_argument('--output', type=Path, default=Path('holdout_results'))
    args = p.parse_args()
    os.environ.setdefault('OMP_THREAD_LIMIT', '1')
    if args.mode == 'adaptive_best' and (args.best_dir is None or not (args.best_dir / 'ara.traineddata').is_file()):
        p.error('adaptive_best requires --best-dir containing ara.traineddata')
    generate(args.output / 'documents')
    compare(args.output / 'documents', args.output, [args.mode], args.best_dir)
    summary = args.output / 'summary.md'
    summary.write_text(summary.read_text(encoding='utf-8').replace('Previously evaluated synthetic benchmark images, reused for comparison; not a fresh holdout.', 'New synthetic forms reserved for a preselected profile. Paired images and fixed layout; not a production test.'), encoding='utf-8')
