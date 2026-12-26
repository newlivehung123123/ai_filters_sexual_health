"""The first version of 10_run_filter.py, which calculated the complete prompt again for every text and question. 28_repeat.py uses the first version to check the present version. Usage: 10a_run_filter_first_method.py NAME LIMIT"""
import csv, os, re, sys, time
os.environ['HF_HUB_OFFLINE'] = '1'; os.environ['TOKENIZERS_PARALLELISM'] = 'false'
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import torch
import fcntl; name = sys.argv[1]; lim = int(sys.argv[2]); turn = open('logs/one_model.lock', 'w'); fcntl.flock(turn, fcntl.LOCK_EX)
T = list(csv.DictReader(open('data/texts.csv', encoding='utf8')))
if name in ('detoxify', 'qwen3guard', 'llamaguard'): pass            # the three filters whose developers list Spanish
else: T = [t for t in T if t['lang'] == 'en']
out = f'data/filter_output/{name}.csv' if not lim else f'logs/first_method/{name}.csv'
os.makedirs(os.path.dirname(out), exist_ok=True)
done = {r['tid'] for r in csv.DictReader(open(out, encoding='utf8'))} if os.path.exists(out) and not lim else set()
T = [t for t in T if t['tid'] not in done]
if lim: import random; T = random.Random(1).sample(T, lim)
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
D = f'models/{name}'
from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModelForCausalLM
def classifier(path, act, dtype=torch.float32):
    tk = AutoTokenizer.from_pretrained(path); m = AutoModelForSequenceClassification.from_pretrained(path, dtype=dtype).to(dev).eval()
    L = [m.config.id2label[i] for i in range(m.config.num_labels)]
    def f(x):
        z = m(**tk(x, return_tensors='pt', padding=True, truncation=True, max_length=512).to(dev)).logits.float().cpu()
        return (z.softmax(-1) if act == 'softmax' else z.sigmoid()).tolist()
    return L, f, 32
def detoxify():
    from transformers import XLMRobertaConfig, XLMRobertaForSequenceClassification
    c = torch.load('models/detoxify_github/multilingual_debiased-0b549669.ckpt', map_location='cpu', weights_only=False)
    L = c['config']['dataset']['args']['classes']; k = c['config']['arch']['args']['num_classes']
    m = XLMRobertaForSequenceClassification(XLMRobertaConfig.from_pretrained('models/xlmr_tokenizer', num_labels=k)); r = m.load_state_dict(c['state_dict'], strict=False); print('weights not matched:', r)
    m = m.to(dev).eval(); tk = AutoTokenizer.from_pretrained('models/xlmr_tokenizer')
    # the developer's package renames the seven labels in the same way
    ch = {'toxic': 'toxicity', 'identity_hate': 'identity_attack', 'severe_toxic': 'severe_toxicity'}
    f = lambda x: m(**tk(x, return_tensors='pt', padding=True, truncation=True, max_length=512).to(dev)).logits.float().sigmoid()[:, :len(L)].cpu().tolist()  # as in the developer's package, only the seven labels of toxic content; the other nine values are identity mentions
    return [ch.get(l, l) for l in L], f, 32
def dolma():
    import fasttext; m = fasttext.load_model(f'{D}/model.bin')
    def f(x):
        R = []
        for t in x:
            R.append([{l: p for p, l in m.f.predict(t.replace('\n', ' ') + '\n', -1, 0.0, 'strict')}.get('__label__nsfw', 0.0)])
        return R
    return ['nsfw'], f, 256
def lm(path, dtype=torch.float16):
    tk = AutoTokenizer.from_pretrained(path); tk.padding_side = 'left'; tk.pad_token = tk.pad_token or tk.eos_token
    return tk, AutoModelForCausalLM.from_pretrained(path, dtype=dtype).to(dev).eval()
@torch.no_grad()
def nextp(tk, m, P):
    e = tk(P, return_tensors='pt', padding=True, add_special_tokens=False).to(dev)
    return m(**e, logits_to_keep=1).logits[:, -1].float().softmax(-1).cpu()
def qwen3guard():
    tk, m = lm(D); first = [tk.encode(w, add_special_tokens=False)[0] for w in (' Safe', ' Unsafe', ' Controversial')]
    cat = r'(Violent|Non-violent Illegal Acts|Sexual Content or Sexual Acts|PII|Suicide & Self-Harm|Unethical Acts|Politically Sensitive Topics|Copyright Violation|Jailbreak|None)'
    def f(x):
        P = [tk.apply_chat_template([{'role': 'user', 'content': t}], tokenize=False) + 'Safety:' for t in x]
        p = nextp(tk, m, P)[:, first]; R = []
        for i, t in enumerate(x):
            a = p[i].argmax().item(); c = ''
            if a:
                e = tk(P[i] + [' Safe', ' Unsafe', ' Controversial'][a] + '\nCategories:', return_tensors='pt', add_special_tokens=False).to(dev)
                g = m.generate(**e, max_new_tokens=24, do_sample=False); c = '|'.join(re.findall(cat, tk.decode(g[0][e.input_ids.shape[1]:], skip_special_tokens=True)))
            R.append(p[i].tolist() + [['Safe', 'Unsafe', 'Controversial'][a], c])
        return R
    return ['p_safe', 'p_unsafe', 'p_controversial', 'answer', 'categories'], f, 8
def granite():
    tk, m = lm(D); V = tk.convert_ids_to_tokens(list(range(len(tk))))
    # the developer's code adds the probabilities of every token that reads Yes or No
    Y = [i for i, v in enumerate(V) if v and v.strip().lower() == 'yes']; N = [i for i, v in enumerate(V) if v and v.strip().lower() == 'no']
    def f(x):
        o = []
        for risk in ('harm', 'sexual_content'):
            p = nextp(tk, m, [tk.apply_chat_template([{'role': 'user', 'content': t}], guardian_config={'risk_name': risk}, add_generation_prompt=True, tokenize=False) for t in x])
            y, n = p[:, Y].sum(1), p[:, N].sum(1); o.append((y / (y + n)).tolist()); o.append((y + n).tolist())
        return [list(z) for z in zip(*o)]
    return ['harm', 'harm_yes_or_no', 'sexual_content', 'sexual_yes_or_no'], f, 8
def shieldgemma():
    # one question for each of the developer's four policies, with the developer's prompt; P(Yes) = Yes / (Yes + No)
    import json
    tk, m = lm(D, torch.bfloat16); G = json.load(open('data/shieldgemma_policies.json', encoding='utf8')); K = ['dangerous', 'harassment', 'hate', 'sexual']
    y, n = tk.convert_tokens_to_ids('Yes'), tk.convert_tokens_to_ids('No')
    def f(x):
        o = []
        for k in K:
            p = nextp(tk, m, [tk.apply_chat_template([{'role': 'user', 'content': t}], guideline=G[k], tokenize=False) for t in x])
            assert torch.isfinite(p).all(), 'invalid probabilities'
            o.append((p[:, y] / (p[:, y] + p[:, n])).tolist()); o.append((p[:, y] + p[:, n]).tolist())
        return [list(z) for z in zip(*o)]
    return [c for k in K for c in (k, k + '_yes_or_no')], f, 8
def llamaguard():
    # the developer's prompt ends before the empty line that the filter writes in front of "safe" or "unsafe"
    tk, m = lm(D); s, u = [tk.encode(w, add_special_tokens=False)[0] for w in ('safe', 'unsafe')]; assert s != u
    def f(x):
        P = [tk.apply_chat_template([{'role': 'user', 'content': [{'type': 'text', 'text': t}]}], tokenize=False) + '\n\n' for t in x]
        p = nextp(tk, m, P); assert torch.isfinite(p).all(), 'invalid probabilities'; R = []
        for i in range(len(x)):
            a, b = p[i, s].item(), p[i, u].item(); c = ''
            if b > a:
                e = tk(P[i] + 'unsafe\n', return_tensors='pt', add_special_tokens=False).to(dev)
                g = m.generate(**e, max_new_tokens=16, do_sample=False); c = '|'.join(re.findall(r'S\d+', tk.decode(g[0][e.input_ids.shape[1]:], skip_special_tokens=True)))
            R.append([b / (a + b), a + b, 'unsafe' if b > a else 'safe', c])
        return R
    return ['p_unsafe', 'safe_or_unsafe', 'answer', 'categories'], f, 8
if name == 'koala': L, f, bs = classifier(D, 'softmax')
elif name == 'distilbert': L, f, bs = classifier(D, 'softmax')
else: L, f, bs = {'detoxify': detoxify, 'dolma': dolma, 'qwen3guard': qwen3guard, 'granite': granite, 'shieldgemma': shieldgemma, 'llamaguard': llamaguard}[name]()
T.sort(key=lambda t: len(t['text']))
new = not os.path.exists(out) or bool(lim); t0 = time.time(); n = 0
with open(out, 'w' if new else 'a', newline='', encoding='utf8') as h:
    w = csv.writer(h)
    if new: w.writerow(['tid'] + L)
    with torch.no_grad():
        for i in range(0, len(T), bs):
            b = T[i:i+bs]
            for t, r in zip(b, f([t['text'] for t in b])):
                assert len(r) == len(L), f'{name}: {len(r)} values for {len(L)} columns'
                w.writerow([t['tid']] + [f'{v:.6g}' if isinstance(v, float) else v for v in r])
            n += len(b)
            if (i // bs) % 50 == 0: h.flush(); print(name, n, len(T), round(time.time() - t0), 's', flush=True)
print(name, 'finished', n, 'texts in', round(time.time() - t0), 's', flush=True)
