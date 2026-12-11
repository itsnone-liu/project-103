# -*- coding: utf-8 -*-
import re
p = r'D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\bsd-4-01\code\index.html'
t = open(p, encoding='utf-8', errors='replace').read()
kws = ['padStart', 'toFixed(0)', 'progress', 'Progress', '\\u8fdb\\u5ea6', 'tEnd', '/ 47', 'timeline', 'seek']
for kw in kws:
    kk = kw.encode().decode('unicode_escape') if '\\u' in kw else kw
    m = re.search(re.escape(kk), t)
    if m:
        s = max(0, m.start() - 130)
        print('--- [%s] @%d ---' % (kk, m.start()))
        print(t[s:m.start() + 170].replace('\n', ' ')[:300])
    else:
        print('--- [%s] not found ---' % kk)
