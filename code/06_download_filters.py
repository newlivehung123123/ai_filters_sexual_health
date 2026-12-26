"""Download six free filters at fixed versions, smallest first. Only the files needed to run each filter."""
import os, sys, datetime
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from huggingface_hub import hf_hub_download
F = {
 'distilbert': ('eliasalbouzidi/distilbert-nsfw-text-classifier','c0abb7a10abea1f50528885e9e38d51cca935516',['config.json','tokenizer.json','tokenizer_config.json','special_tokens_map.json','vocab.txt','README.md','model.safetensors']),
 'koala': ('KoalaAI/Text-Moderation','838ade0edb66dcffc5532d08ff6ed5c899abfb5c',['config.json','tokenizer.json','tokenizer_config.json','special_tokens_map.json','merges.txt','vocab.json','README.md','model.safetensors']),
 'dolma': ('allenai/dolma-jigsaw-fasttext-bigrams-nsfw','9487f717692cb1d8d37dc3b2433184eb4169f9c4',['README.md','model.bin']),
 'detoxify': ('unitary/multilingual-toxic-xlm-roberta','4ad6f5c104d9ce813a1a2f33cac0c5b579ef6ee5',['config.json','sentencepiece.bpe.model','special_tokens_map.json','tokenizer_config.json','README.md','pytorch_model.bin']),
 'qwen3guard': ('Qwen/Qwen3Guard-Gen-0.6B','fada3b2f655b89601929198343c94cd2f64d93cc',['config.json','generation_config.json','merges.txt','tokenizer.json','tokenizer_config.json','vocab.json','README.md','model.safetensors']),
 'granite': ('ibm-granite/granite-guardian-3.0-2b','e48b7b8acf438d24daa2271ada6df945b5b8895e',['added_tokens.json','config.json','generation_config.json','merges.txt','model.safetensors.index.json','special_tokens_map.json','tokenizer.json','tokenizer_config.json','vocab.json','README.md','model-00002-of-00002.safetensors','model-00001-of-00002.safetensors']),
}
for k in sys.argv[1:]:
    r, v, L = F[k]
    for f in L:
        hf_hub_download(r, f, revision=v, local_dir=f'models/{k}', token=False)
        print(datetime.datetime.now().isoformat(timespec='seconds'), k, f, os.path.getsize(f'models/{k}/{f}'), flush=True)
