"""Download ShieldGemma 2B and Llama Guard 3 1B at fixed versions.
The developers give access after the user has accepted the terms on Hugging Face, so the script waits until access is given."""
import datetime, os, shutil, sys, time
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from huggingface_hub import hf_hub_download
from huggingface_hub.errors import GatedRepoError
F = {
 'llamaguard': ('meta-llama/Llama-Guard-3-1B', 'acf7aafa60f0410f8f42b1fa35e077d705892029', ['config.json', 'generation_config.json', 'special_tokens_map.json', 'tokenizer.json', 'tokenizer_config.json', 'README.md', 'model.safetensors'], 5),
 'shieldgemma': ('google/shieldgemma-2b', 'd1dffc9c8c9237a90aab09c61383791e718ef9e8', ['config.json', 'generation_config.json', 'special_tokens_map.json', 'tokenizer.json', 'tokenizer.model', 'tokenizer_config.json', 'README.md', 'model.safetensors.index.json', 'model-00002-of-00002.safetensors', 'model-00001-of-00002.safetensors'], 7),
}
F = {k: F[k] for k in (sys.argv[1:] or F)}  # names of filters after the script name, or both filters
now = lambda: datetime.datetime.now().isoformat(timespec='seconds')
while not (os.path.exists('logs/filters.log') and 'all six filters complete' in open('logs/filters.log').read()): time.sleep(60)
while F:
    for k in list(F):
        r, v, L, gb = F[k]
        try:
            hf_hub_download(r, L[0], revision=v, local_dir=f'models/{k}')
            have = sum(os.path.getsize(os.path.join(p, f)) for p, _, L2 in os.walk(f'models/{k}') for f in L2)  # part already downloaded
            if shutil.disk_usage('.').free < gb * 1e9 - have: print(now(), k, 'waits for disk space', flush=True); continue
            for f in L: hf_hub_download(r, f, revision=v, local_dir=f'models/{k}'); print(now(), k, f, os.path.getsize(f'models/{k}/{f}'), flush=True)
            print(now(), k, 'complete', flush=True); del F[k]
        except GatedRepoError: print(now(), k, 'access not given yet', flush=True)
        except Exception as e: print(now(), k, 'stopped and will continue:', type(e).__name__, flush=True)
    if F: time.sleep(300)
print(now(), 'finished', *sys.argv[1:], flush=True)
