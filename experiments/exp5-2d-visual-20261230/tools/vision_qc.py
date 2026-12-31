# -*- coding: utf-8 -*-
"""vision_qc.py — 主持侧视觉终检（8080 限流期间的替代眼睛：llmapi gpt-6.3-astra）
用法: python vision_qc.py <image> <question>
"""
import sys, json, base64, urllib.request, winreg

sys.stdout.reconfigure(encoding='utf-8')

def ask(image_path, question):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as rk:
        key, _ = winreg.QueryValueEx(rk, 'LMAPI_RELAY_KEY')
    b64 = base64.b64encode(open(image_path, 'rb').read()).decode()
    payload = {
        'model': 'gpt-6.3-astra',
        'max_tokens': 2000,
        'messages': [{'role': 'user', 'content': [
            {'type': 'text', 'text': question},
            {'type': 'image_url', 'image_url': {'url': 'data:image/png;base64,' + b64}},
        ]}],
    }
    req = urllib.request.Request('https://llmapi.pro/v1/chat/completions',
        data=json.dumps(payload).encode(),
        headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key})
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.loads(r.read())
    return out['choices'][0]['message']['content']

if __name__ == '__main__':
    print(ask(sys.argv[1], sys.argv[2]))
