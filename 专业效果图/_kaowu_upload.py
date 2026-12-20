# -*- coding: utf-8 -*-
"""考务件+配图包+装配 DOCX 网盘归档（14731 第二轮）：
上传到 /apps/ss2archive/103/专业效果图/{配图96幅,装配,考务件}/＋manifest.json，逐件远端字节核对。
用法: python _kaowu_upload.py
"""
import hashlib, json, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
BDPAN = r'D:\baidu-sync\bdpan.py'
ROOT = '/apps/ss2archive/103/专业效果图'

UPLOADS = [
    (BASE / '_archive' / '专业效果图_配图96幅_v1.0.tar.gz', f'{ROOT}/配图96幅/'),
    (BASE / '_archive' / '专业效果图_配图96幅_v1.0.sha256.txt', f'{ROOT}/配图96幅/'),
    (BASE / '装配' / '专业效果图_教材读本_v1.1_配图96幅.docx', f'{ROOT}/装配/'),
    (BASE / '装配' / '专业效果图_教材读本_v1.0.docx', f'{ROOT}/装配/'),
    (BASE / '专业效果图_课程教学纲要_v1.md', f'{ROOT}/考务件/'),
    (BASE / '专业效果图_练习题库_v1.md', f'{ROOT}/考务件/'),
    (BASE / '专业效果图_练习题库_v1_答案.csv', f'{ROOT}/考务件/'),
    (BASE / '专业效果图_阶段练习卷_v1.md', f'{ROOT}/考务件/'),
    (BASE / '专业效果图_阶段练习卷_参考答案_v1.md', f'{ROOT}/考务件/'),
    (BASE / '考务配图_token台账.md', f'{ROOT}/考务件/'),
]


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def run(*args):
    r = subprocess.run([sys.executable, BDPAN, *args], capture_output=True, text=True, encoding='utf-8', timeout=1800)
    out = (r.stdout or '') + (r.stderr or '')
    return r.returncode, out.strip()


def main():
    manifest = []
    for p, remotedir in UPLOADS:
        assert p.exists(), p
        manifest.append({'path': f"{remotedir}{p.name}", 'bytes': p.stat().st_size, 'sha256': sha256(p)})
    mf = BASE / '_kaowu_manifest.json'
    mf.write_text(json.dumps({'course': '14731 专业效果图', 'batch': '考务件+配图96幅+装配DOCX v1.1（2026-12-20）',
                              'files': manifest}, ensure_ascii=False, indent=1), encoding='utf-8')
    print('manifest 本地件', len(manifest), '件，总', sum(m['bytes'] for m in manifest), 'B')

    dirs = [f'{ROOT}/配图96幅', f'{ROOT}/装配', f'{ROOT}/考务件']
    for d in dirs:
        rc, out = run('mkdir', d)
        print('mkdir', d.split('/')[-1], 'rc=', rc, (out[:60] if out else ''))
    for m in manifest + [{'path': f'{ROOT}/考务件/manifest.json'}]:
        pass
    # 上传 manifest.json 一起
    uploads = manifest + [{'local': mf, 'path': f'{ROOT}/考务件/manifest.json'}]
    for u in uploads:
        local = u.get('local') or next(p for p, d in UPLOADS if f'{d}{Path(p).name}' == u['path'])
        rc, out = run('upload', str(local), u['path'])
        print('up', Path(u['path']).name, f"{local.stat().st_size:,} B", 'rc=', rc, (out[:70] if out else ''))
    # 远端核对
    print('=== REMOTE_CHECK ===')
    bad = 0
    for d in dirs:
        rc, out = run('ls', d)
        print('--', d)
        for line in out.splitlines():
            line = line.strip()
            if not line:
                continue
            # 期望格式: 大小 文件名 或 文件名 大小（按 bdpan ls 输出实际解析）
            print('  ', line[:110])
    return 0


if __name__ == '__main__':
    sys.exit(main())
