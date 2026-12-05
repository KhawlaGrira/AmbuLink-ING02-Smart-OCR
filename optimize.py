"""Compare OCR profiles on existing images; use a distinct output directory for each run."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from engineering import infer, environment, write_json, check_languages
from benchmark import summarize, summary_markdown
from ocr_next import infer_next, PROFILES


def compare(root, output, modes, best_dir=None, development=False):
    truth=json.loads((root/'ground_truth.json').read_text(encoding='utf-8'))
    manifest=({'company_fr':{'file':'company_fr.png','language':'fra','condition':'clean'}, 'company_ar':{'file':'company_ar.png','language':'ara','condition':'clean'}} if development else json.loads((root/'manifest.json').read_text(encoding='utf-8')))
    if set(truth)!=set(manifest):
        raise ValueError('Manifest and reference mismatch')
    output.mkdir(parents=True,exist_ok=True)
    for lang in {item['language'] for item in manifest.values()}:
        check_languages(lang)
    report={'environment':{**environment(),'omp_thread_limit':os.environ.get('OMP_THREAD_LIMIT')},
            'dataset':{'development':development,'images':len(manifest),'source':str(root),'sha256':{k:hashlib.sha256((root/e['file']).read_bytes()).hexdigest() for k,e in manifest.items()}},'modes':{}}
    if best_dir is not None:
        p=best_dir/'ara.traineddata'
        if not p.is_file(): raise ValueError(f'Missing {p}')
        report['best_arabic_model_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    for mode in modes:
        results={k:(infer(root/e['file'],e['language'],mode,verify_models=False) if mode in ('baseline','processed','optimized') else infer_next(root/e['file'],e['language'],mode,best_dir,verify_models=False)) for k,e in manifest.items()}
        score=summarize(results,truth,manifest)
        score['ocr_calls']={k:r.get('ocr_calls') for k,r in results.items()}
        report['modes'][mode]=score
        write_json(output/f'{mode}_predictions.json',results)
        overall=score['overall']
        print(f"{mode}: {overall['correct_fields']}/{overall['total_fields']} | accuracy={overall['accuracy_percent']}% | CER={overall['cer_percent']}% | mean={score['latency_seconds']['mean']} s",flush=True)
    write_json(output/'report.json',report)
    text=summary_markdown(report).replace('Four new fictional forms, each with a clean and paired degraded image. Same fixed layout as development data.', 'Development documents; not independent validation.' if development else 'Previously evaluated synthetic benchmark images, reused for comparison; not a fresh holdout.')
    (output/'summary.md').write_text(text,encoding='utf-8')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',type=Path,default=Path('validation_results/documents'))
    parser.add_argument('--output',type=Path,default=Path('optimization_results'))
    parser.add_argument('--development',action='store_true')
    parser.add_argument('--best-dir',type=Path)
    parser.add_argument('--modes',nargs='+',choices=('baseline','processed','optimized')+PROFILES,default=['optimized','single_pass','adaptive'])
    args=parser.parse_args()
    os.environ.setdefault('OMP_THREAD_LIMIT','1')
    compare(args.dataset,args.output,args.modes,args.best_dir,args.development)
