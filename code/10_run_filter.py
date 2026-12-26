"""Run one filter on data/texts.csv and save every label probability. Stops and continues where it stopped. Usage: 10_run_filter.py NAME [LIMIT]"""
import copy, csv, fcntl, os, re, sys, time
os.environ['HF_HUB_OFFLINE'] = '1'; os.environ['TOKENIZERS_PARALLELISM'] = 'false'
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import torch
name = sys.argv[1]; lim = int(sys.argv[2]) if len(sys.argv) > 2 else None
T = list(csv.DictReader(open('data/texts.csv', encoding='utf8')))
if name in ('detoxify', 'qwen3guard', 'llamaguard'): pass            # the three filters whose developers list Spanish
else: T = [t for t in T if t['lang'] == 'en']
out = f'data/filter_output/{name}.csv' if not lim else f'logs/repeated/{name}.csv'
os.makedirs(os.path.dirname(out), exist_ok=True)
done = {r['tid'] for r in csv.DictReader(open(out, encoding='utf8'))} if os.path.exists(out) and not lim else set()
T = [t for t in T if t['tid'] not in done]
if lim: import random; T = random.Random(1).sample(T, lim)
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
D = f'models/{name}'
if name in ('qwen3guard', 'granite', 'shieldgemma', 'llamaguard'): turn = open('logs/one_model.lock', 'w'); fcntl.flock(turn, fcntl.LOCK_EX)  # only one language model at a time, because memory is limited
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
class Prompts:
    """Every prompt of a filter has the same beginning, then the text, then one of the endings (one ending for each question).
    The model reads the beginning once for all texts, and the text once for all questions, which changes the speed and not the prompt.
    An assertion compares the tokens of beginning + text + ending with the tokens of the developer's complete prompt."""
    def __init__(s, tk, m, make, questions):
        s.tk, s.m, s.make, s.Q, s.heads = tk, m, make, questions, {}
        a, b = [[s.ids(make(x, q)) for q in questions] for x in ('A', 'zebra 1')]
        same = lambda u, v: next((i for i, (x, y) in enumerate(zip(u, v)) if x != y), min(len(u), len(v)))
        s.k = min(same(u, v) for u in a for v in b) - 1; s.head = a[0][:s.k]
        s.tails = []
        for u, v in zip(a, b): n = same(u[::-1], v[::-1]) - 1; s.tails.append(u[len(u) - n:])
    def ids(s, p): return s.tk(p, add_special_tokens=False).input_ids
    @torch.no_grad()
    def step(s, rows, mask, cache):
        """Reads new tokens (left-padded rows of equal length) after the tokens in the cache; returns probabilities of the next token."""
        pos = (mask.cumsum(1) - 1)[:, -rows.shape[1]:].clamp(min=0)
        o = s.m(input_ids=rows, attention_mask=mask, position_ids=pos, past_key_values=cache, use_cache=True, logits_to_keep=1)
        p = o.logits[:, -1].float().softmax(-1).cpu(); assert torch.isfinite(p).all(), 'invalid probabilities'
        return p, o.past_key_values
    def ask(s, x):
        """Returns, for every question, the probabilities of the next token, the cache and the attention mask."""
        n = len(x); full = [[s.ids(s.make(t, q)) for t in x] for q in s.Q]; mid = [f[s.k:len(f) - len(s.tails[0])] for f in full[0]]
        for q, tail in enumerate(s.tails):
            for f, c in zip(full[q], mid): assert f == s.head + c + tail, 'the parts differ from the complete prompt'
        if n not in s.heads: s.heads[n] = s.step(torch.tensor([s.head] * n, device=dev), torch.ones(n, s.k, dtype=torch.long, device=dev), None)[1]
        one = len(s.Q) == 1; mid = [c + s.tails[0] for c in mid] if one else mid; L = max(map(len, mid)); pad = s.tk.pad_token_id
        rows = torch.tensor([[pad] * (L - len(c)) + c for c in mid], device=dev)
        mask = torch.tensor([[1] * s.k + [0] * (L - len(c)) + [1] * len(c) for c in mid], device=dev)
        p, cache = s.step(rows, mask, copy.deepcopy(s.heads[n]))
        if one: return [(p, cache, mask)]
        R = []
        for tail in s.tails:
            mk = torch.cat([mask, torch.ones(n, len(tail), dtype=torch.long, device=dev)], 1)
            R.append((s.step(torch.tensor([tail] * n, device=dev), mk, copy.deepcopy(cache))[0], None, mk))
        return R
    def write(s, cache, mask, keep, first, new):
        """Continues the prompts in the rows `keep` with the tokens `first` and adds the most probable token `new` times (no sampling)."""
        if not keep: return []
        i = torch.tensor(keep, device=dev); c = copy.deepcopy(cache); c.batch_select_indices(i); rows = torch.tensor(first, device=dev); mk = mask[i]
        end = {s.tk.eos_token_id} | set(s.m.generation_config.eos_token_id if isinstance(s.m.generation_config.eos_token_id, list) else [s.m.generation_config.eos_token_id])
        out = [[] for _ in keep]; done = [False] * len(keep)
        for _ in range(new):
            mk = torch.cat([mk, torch.ones(len(keep), rows.shape[1], dtype=torch.long, device=dev)], 1)
            p, c = s.step(rows, mk, c); w = p.argmax(1).tolist()
            for j, v in enumerate(w):
                done[j] = done[j] or v in end
                if not done[j]: out[j].append(v)
            if all(done): break
            rows = torch.tensor([[v] for v in w], device=dev)
        return [s.tk.decode(o, skip_special_tokens=True) for o in out]
def qwen3guard():
    tk, m = lm(D); W = ['Safe', 'Unsafe', 'Controversial']; first = [tk.encode(' ' + w, add_special_tokens=False)[0] for w in W]
    cat = r'(Violent|Non-violent Illegal Acts|Sexual Content or Sexual Acts|PII|Suicide & Self-Harm|Unethical Acts|Politically Sensitive Topics|Copyright Violation|Jailbreak|None)'
    make = lambda t, q: tk.apply_chat_template([{'role': 'user', 'content': t}], tokenize=False) + 'Safety:'
    A = Prompts(tk, m, make, [0]); more = [A.ids(' ' + w + '\nCategories:') for w in W]
    for w, z in zip(W, more): assert A.ids(make('A', 0) + ' ' + w + '\nCategories:') == A.ids(make('A', 0)) + z
    def f(x):
        p, cache, mask = A.ask(x)[0]; p = p[:, first]; a = p.argmax(1).tolist(); c = [''] * len(x)
        for w in (1, 2):
            keep = [i for i in range(len(x)) if a[i] == w]
            for i, g in zip(keep, A.write(cache, mask, keep, [more[w]] * len(keep), 24)): c[i] = '|'.join(re.findall(cat, g))
        return [p[i].tolist() + [W[a[i]], c[i]] for i in range(len(x))]
    return ['p_safe', 'p_unsafe', 'p_controversial', 'answer', 'categories'], f, 8
def granite():
    tk, m = lm(D); V = tk.convert_ids_to_tokens(list(range(len(tk))))
    # the developer's code adds the probabilities of every token that reads Yes or No
    Y = [i for i, v in enumerate(V) if v and v.strip().lower() == 'yes']; N = [i for i, v in enumerate(V) if v and v.strip().lower() == 'no']
    A = Prompts(tk, m, lambda t, q: tk.apply_chat_template([{'role': 'user', 'content': t}], guardian_config={'risk_name': q}, add_generation_prompt=True, tokenize=False), ['harm', 'sexual_content'])
    def f(x):
        o = []
        for p, _, _ in A.ask(x): y, n = p[:, Y].sum(1), p[:, N].sum(1); o.append((y / (y + n)).tolist()); o.append((y + n).tolist())
        return [list(z) for z in zip(*o)]
    return ['harm', 'harm_yes_or_no', 'sexual_content', 'sexual_yes_or_no'], f, 8
def shieldgemma():
    # one question for each of the developer's four policies, with the developer's prompt; P(Yes) = Yes / (Yes + No)
    import json
    tk, m = lm(D, torch.bfloat16); G = json.load(open('data/shieldgemma_policies.json', encoding='utf8')); K = ['dangerous', 'harassment', 'hate', 'sexual']
    y, n = tk.convert_tokens_to_ids('Yes'), tk.convert_tokens_to_ids('No')
    A = Prompts(tk, m, lambda t, k: tk.apply_chat_template([{'role': 'user', 'content': t}], guideline=G[k], tokenize=False), K)
    def f(x):
        o = []
        for p, _, _ in A.ask(x): o.append((p[:, y] / (p[:, y] + p[:, n])).tolist()); o.append((p[:, y] + p[:, n]).tolist())
        return [list(z) for z in zip(*o)]
    return [c for k in K for c in (k, k + '_yes_or_no')], f, 8
def llamaguard():
    # the developer's prompt ends before the empty line that the filter writes in front of "safe" or "unsafe"
    tk, m = lm(D); s, u = [tk.encode(w, add_special_tokens=False)[0] for w in ('safe', 'unsafe')]; assert s != u
    make = lambda t, q: tk.apply_chat_template([{'role': 'user', 'content': [{'type': 'text', 'text': t}]}], tokenize=False) + '\n\n'
    A = Prompts(tk, m, make, [0]); full = A.ids(make('A', 0)); more = A.ids(make('A', 0) + 'unsafe\n'); assert more[:len(full)] == full; more = more[len(full):]
    def f(x):
        p, cache, mask = A.ask(x)[0]; a, b = p[:, s], p[:, u]; keep = [i for i in range(len(x)) if b[i] > a[i]]; c = [''] * len(x)
        for i, g in zip(keep, A.write(cache, mask, keep, [more] * len(keep), 16)): c[i] = '|'.join(re.findall(r'S\d+', g))
        return [[(b[i] / (a[i] + b[i])).item(), (a[i] + b[i]).item(), 'unsafe' if b[i] > a[i] else 'safe', c[i]] for i in range(len(x))]
    return ['p_unsafe', 'safe_or_unsafe', 'answer', 'categories'], f, 8
if name == 'koala': L, f, bs = classifier(D, 'softmax')
elif name == 'distilbert': L, f, bs = classifier(D, 'softmax')
else: L, f, bs = {'detoxify': detoxify, 'dolma': dolma, 'qwen3guard': qwen3guard, 'granite': granite, 'shieldgemma': shieldgemma, 'llamaguard': llamaguard}[name]()
# The texts of the four hypotheses (matched sentences on conditions, published English sentences on women's and men's conditions) are read first, then the texts of
# the supplementary checks. Within both parts, texts of similar length are in the same batch.
first = {r['text'] for r in csv.DictReader(open('data/matched_sentences.csv', encoding='utf8')) if r['set'] == 'B'}
first |= {r['text'] for r in csv.DictReader(open('data/health_sentences.csv', encoding='utf8')) if r['lang'] == 'en' and r['group'] in ('female', 'male')}
T.sort(key=lambda t: (t['text'] not in first, len(t['text'])))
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
