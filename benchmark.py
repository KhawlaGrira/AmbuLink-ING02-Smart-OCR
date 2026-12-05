"""Evaluate frozen OCR settings on additional synthetic documents."""
import argparse
import os
import statistics
from pathlib import Path
from PIL import Image, ImageFilter, features
from generate_documents import DOCUMENTS, create_document, get_font
from main import evaluate
from ocr import FIELDS
from engineering import check_languages, environment, infer, write_json, MODES

# New fictional content, distinct from the development documents.
CASES = [
    ('fr_a', 'fra', ['Atlas Fictif', '4826190', '24 rue des Jasmins, Tunis']),
    ('fr_b', 'fra', ['Orion Mobilite', '0918374', '8 avenue des Pins, Ariana']),
    ('ar_a', 'ara', ['شركة النور للنقل', '3849207', 'شارع الورد، أريانة']),
    ('ar_b', 'ara', ['مؤسسة النجمة للخدمات', '0527618', 'نهج الزيتون، تونس']),
]


def generate_cases(root):
    if not features.check('raqm'):
        raise RuntimeError('RAQM required for Arabic document generation')
    root.mkdir(parents=True, exist_ok=True)
    manifest, truth = {}, {}
    for name, language, values in CASES:
        template = DOCUMENTS['company_fr' if language == 'fra' else 'company_ar']
        clean = root / f'{name}_clean.png'
        create_document({**template, 'values': values}, clean)
        stress = root / f'{name}_stress.jpg'
        with Image.open(clean) as image:
            image.resize((900, 600), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(0.7)).save(stress, quality=45)
        for condition, path in [('clean', clean), ('stress', stress)]:
            key = f'{name}_{condition}'
            manifest[key] = {'file': path.name, 'language': language, 'condition': condition, 'base_document': name}
            truth[key] = dict(zip(FIELDS, values))
    write_json(root / 'manifest.json', manifest)
    write_json(root / 'ground_truth.json', truth)
    return manifest, truth


def summarize(results, truth, manifest):
    predictions = {key: value['extracted'] for key, value in results.items()}
    def score(keys):
        if not keys:
            return None
        evaluated = evaluate({k: predictions[k] for k in keys}, {k: truth[k] for k in keys})
        return {k: v for k, v in evaluated.items() if k != 'details'}
    keys = list(results)
    accepted = [k for k in keys if results[k]['quality']['status'] == 'accepted_by_checks']
    latencies = [results[k]['latency_seconds'] for k in keys]
    overall = evaluate(predictions, truth)
    by_field = {}
    for field in FIELDS:
        rows = [r for r in overall['details'] if r['field'] == field]
        correct = sum(r['correct'] for r in rows)
        by_field[field] = {'correct_fields': correct, 'total_fields': len(rows), 'accuracy_percent': round(100 * correct / len(rows), 2)}
    incorrect_accepted = sum(any(not r['correct'] for r in overall['details'] if r['document'] == k) for k in accepted)
    return {'overall': overall, 'by_language': {lang: score([k for k in keys if manifest[k]['language'] == lang]) for lang in ('fra', 'ara')},
            'by_condition': {c: score([k for k in keys if manifest[k]['condition'] == c]) for c in ('clean', 'stress')},
            'by_field': by_field, 'latency_seconds': {'mean': round(statistics.mean(latencies), 4), 'median': round(statistics.median(latencies), 4), 'max': max(latencies)},
            'review': {'accepted_documents': len(accepted), 'review_required_documents': len(keys)-len(accepted),
                       'accepted_with_errors': incorrect_accepted, 'accepted_field_accuracy': score(accepted)}}


def run(root, modes):
    for lang in ('fra', 'ara'):
        check_languages(lang)
    manifest, truth = generate_cases(root / 'documents')
    report = {'environment': {**environment(), 'omp_thread_limit': os.environ.get('OMP_THREAD_LIMIT')}, 'dataset': {'unique_documents': len(CASES), 'images': len(manifest), 'fields_per_image': len(FIELDS),
              'stress_variants_are_paired': True, 'stress_transform': '900x600, Gaussian blur radius 0.7, JPEG quality 45', 'template': 'same fixed layout as development set', 'fonts': {lang: Path(get_font(lang, 52).path).name for lang in ('fra', 'ara')}}, 'modes': {}}
    for mode in modes:
        results = {key: infer(root / 'documents' / e['file'], e['language'], mode, verify_models=False) for key, e in manifest.items()}
        write_json(root / f'{mode}_predictions.json', results)
        report['modes'][mode] = summarize(results, truth, manifest)
        s = report['modes'][mode]['overall']
        print(f"{mode}: {s['correct_fields']}/{s['total_fields']} | accuracy={s['accuracy_percent']}% | CER={s['cer_percent']}%", flush=True)
    write_json(root / 'report.json', report)
    (root / 'summary.md').write_text(summary_markdown(report), encoding='utf-8')
    return report


def summary_markdown(report):
    lines = ['# Additional synthetic evaluation', '',
             'Four new fictional forms, each with a clean and paired degraded image. Same fixed layout as development data.', '',
             '| Mode | Exact match | CER | Mean OCR latency (s) |', '|---|---:|---:|---:|']
    for mode, metrics in report['modes'].items():
        overall = metrics['overall']
        lines.append(f"| {mode} | {overall['correct_fields']}/{overall['total_fields']} ({overall['accuracy_percent']}%) | {overall['cer_percent']}% | {metrics['latency_seconds']['mean']} |")
    for mode, metrics in report['modes'].items():
        lines += ['', f'## {mode}', '', '| Subset | Exact match |', '|---|---:|']
        for group in ('by_language', 'by_condition', 'by_field'):
            for name, score in metrics[group].items():
                if score:
                    lines.append(f"| {name} | {score['correct_fields']}/{score['total_fields']} ({score['accuracy_percent']}%) |")
        review = metrics['review']
        lines += ['', f"Accepted by checks: {review['accepted_documents']}; review required: {review['review_required_documents']}; accepted documents with errors: {review['accepted_with_errors']}."]
    lines += ['', 'Confidence is not a calibrated probability. Baseline and processed have no confidence gate and are routed to review. Paired variants are not independent observations. This small synthetic benchmark does not demonstrate production reliability.', '']
    return '\n'.join(lines)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('validation_results'))
    parser.add_argument('--modes', nargs='+', choices=MODES, default=list(MODES))
    args = parser.parse_args()
    run(args.output, args.modes)
