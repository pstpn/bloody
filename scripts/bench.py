"""Benchmark the installed macOS terminals: throughput, launch time, memory, bundle size.
Usage: BENCH_FILE=/path/to/24mb.txt python3 scripts/bench.py [Terminal ...]
"""
import json, os, re, signal, subprocess, sys, time, statistics

FILE = os.environ.get('BENCH_FILE', '/tmp/bench_colored.txt')
RES = '/tmp/bench_res_%s.txt'

TERMS = {
 'bloody': {
   'owner': 'bloody',
   'startup_cmd': ['/usr/bin/env', 'SHELL=/bin/zsh', '/Applications/bloody.app/Contents/MacOS/bloody'],
   'app': '/Applications/bloody.app',
   'bin': '/Applications/bloody.app/Contents/MacOS/bloody',
   'kill': ['pkill', '-f', 'bloody.app/Contents/MacOS/bloody'],
 },
 'Ghostty': {
   'owner': 'Ghostty',
   'startup_cmd': ['/usr/bin/open', '-na', '/Applications/Ghostty.app'],
   'app': '/Applications/Ghostty.app',
   'bin': '/Applications/Ghostty.app/Contents/MacOS/ghostty',
   'kill': ['pkill', '-f', 'Ghostty.app/Contents/MacOS/ghostty'],
 },
 'kitty': {
   'owner': 'kitty',
   'startup_cmd': ['/Applications/kitty.app/Contents/MacOS/kitty', '--config', 'NONE', '-o', 'confirm_os_window_close=0'],
   'app': '/Applications/kitty.app',
   'bin': '/Applications/kitty.app/Contents/MacOS/kitty',
   'kill': ['pkill', '-f', 'kitty.app/Contents/MacOS/kitty'],
 },
 'Alacritty': {
   'owner': 'Alacritty',
   'startup_cmd': ['/Applications/Alacritty.app/Contents/MacOS/alacritty', '--config-file', '/dev/null'],
   'app': '/Applications/Alacritty.app',
   'bin': '/Applications/Alacritty.app/Contents/MacOS/alacritty',
   'kill': ['pkill', '-f', 'Alacritty.app/Contents/MacOS/alacritty'],
 },
 'WezTerm': {
   'owner': 'wezterm-gui',
   'startup_cmd': ['/opt/homebrew/bin/wezterm-gui', 'start', '--always-new-process'],
   'app': '/Applications/WezTerm.app',
   'bin': '/Applications/WezTerm.app/Contents/MacOS/wezterm-gui',
   'kill': ['pkill', '-f', 'wezterm-gui'],
 },
 'iTerm2': {
   'owner': 'iTerm2',
   'startup_cmd': ['/usr/bin/open', '-na', '/Applications/iTerm.app'],
   'app': '/Applications/iTerm.app',
   'bin': '/Applications/iTerm.app/Contents/MacOS/iTerm2',
   'kill': ['pkill', '-x', 'iTerm2'],
 },
 'Terminal': {
   'owner': 'Terminal',
   'startup_cmd': ['/usr/bin/open', '-na', '/System/Applications/Utilities/Terminal.app'],
   'app': '/System/Applications/Utilities/Terminal.app',
   'bin': '/System/Applications/Utilities/Terminal.app/Contents/MacOS/Terminal',
   'kill': ['pkill', '-x', 'Terminal'],
 },
}

def run(cmd, **kw):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **kw)

def kill_all(key):
    for k, t in TERMS.items():
        run(t['kill'])
    run(['pkill', '-f', 'bench_cat2.py'])
    run(['pkill', '-f', 'cat .*bench_colored'])
    time.sleep(0.8)

HELPER = '''import sys, time, subprocess
name, f = sys.argv[1], sys.argv[2]
out = '/tmp/bench_res_%s.txt' % name
t = time.perf_counter()
p = subprocess.Popen(['cat', f], stdout=sys.stdout)
p.wait()
open(out, 'w').write('%.6f' % (time.perf_counter() - t))
'''

def write_wrapper(key):
    open('/tmp/bench_cat2.py', 'w').write(HELPER)
    p = '/tmp/bench_%s.sh' % key
    with open(p, 'w') as f:
        f.write('#!/bin/sh\npython3 /tmp/bench_cat2.py %s %s\nsleep 20\n' % (key, FILE))
    os.chmod(p, 0o755)
    return p

def launch_with_script(key, script):
    t = TERMS[key]
    if key == 'bloody':
        env = dict(os.environ, SHELL=script)
        return subprocess.Popen([t['bin']], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if key == 'Terminal':
        subprocess.Popen(['/usr/bin/open', '-na', t['app']])
        time.sleep(1.5)
        run(['osascript', '-e', 'tell application "Terminal" to do script "%s"' % script])
        return None
    if key == 'iTerm2':
        subprocess.Popen(['/usr/bin/open', '-na', t['app']])
        time.sleep(1.5)
        run(['osascript', '-e', 'tell application "iTerm" to create window with default profile command "%s"' % script])
        return None
    if key == 'Ghostty':
        return subprocess.Popen(['/usr/bin/open', '-na', t['app'], '--args', '-e', script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if key == 'kitty':
        return subprocess.Popen([t['bin'], '--config', 'NONE', '-o', 'confirm_os_window_close=0', script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if key == 'Alacritty':
        return subprocess.Popen([t['bin'], '--config-file', '/dev/null', '-e', script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if key == 'WezTerm':
        return subprocess.Popen(['/opt/homebrew/bin/wezterm', 'start', '--always-new-process', '--', script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    raise ValueError(key)

def throughput(key, runs=3):
    script = write_wrapper(key)
    vals = []
    for r in range(runs):
        kill_all(key)
        try: os.remove(RES % key)
        except FileNotFoundError: pass
        launch_with_script(key, script)
        t0 = time.time()
        while time.time() - t0 < 25:
            if os.path.exists(RES % key):
                break
            time.sleep(0.05)
        if os.path.exists(RES % key):
            dt = float(open(RES % key).read().strip())
            vals.append(dt)
        else:
            vals.append(None)
        kill_all(key)
    good = [v for v in vals if v]
    med = statistics.median(good) if good else None
    mbps = (os.path.getsize(FILE) / 1e6) / med if med else None
    return {'runs': vals, 'median_s': med, 'mbps': mbps}

def launch_idle(key):
    t = TERMS[key]
    if key == 'bloody':
        env = dict(os.environ, SHELL='/bin/zsh')
        return subprocess.Popen([t['bin']], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return subprocess.Popen(t['startup_cmd'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main_pid(key):
    pats = {
      'bloody': ['-f', 'bloody.app/Contents/MacOS/bloody'],
      'Ghostty': ['-f', 'Ghostty.app/Contents/MacOS/ghostty'],
      'kitty': ['-f', 'kitty.app/Contents/MacOS/kitty'],
      'Alacritty': ['-f', 'Alacritty.app/Contents/MacOS/alacritty'],
      'WezTerm': ['-f', 'wezterm-gui'],
      'iTerm2': ['-x', 'iTerm2'],
      'Terminal': ['-x', 'Terminal'],
    }
    r = run(['pgrep'] + pats[key])
    lines = [l for l in r.stdout.strip().split('\n') if l]
    return int(lines[0]) if lines else None

def memory(key):
    kill_all(key)
    launch_idle(key)
    time.sleep(3.5)
    pid = main_pid(key)
    if not pid:
        return {'pid': None}
    r = run(['footprint', str(pid)])
    m = re.search(r'phys_footprint:\s*(\d+)\s*MB', r.stdout)
    p = re.search(r'phys_footprint_peak:\s*(\d+)\s*MB', r.stdout)
    kill_all(key)
    return {'pid': pid, 'footprint_mb': int(m.group(1)) if m else None,
            'peak_mb': int(p.group(1)) if p else None}

def startup(key, runs=3):
    if not os.path.exists('/tmp/launchbench'):
        here = os.path.dirname(os.path.abspath(__file__))
        run(['swiftc', '-O', os.path.join(here, 'launchbench.swift'), '-o', '/tmp/launchbench'])
    vals = []
    for r in range(runs):
        kill_all(key)
        res = run(['/tmp/launchbench', TERMS[key]['owner']] + TERMS[key]['startup_cmd'])
        parts = res.stdout.strip().split()
        if len(parts) >= 2 and parts[0] == 'ok':
            vals.append(int(parts[1]))
        else:
            vals.append(None)
        time.sleep(0.4)
        kill_all(key)
    good = [v for v in vals if v is not None]
    return {'runs': vals, 'median_ms': statistics.median(good) if good else None}

if __name__ == '__main__':
    which = sys.argv[1:] or list(TERMS.keys())
    out = {}
    outpath = '/tmp/bench_results.json'
    if os.path.exists(outpath):
        out = json.load(open(outpath))
    for key in which:
        print('==', key, flush=True)
        res = {}
        res['size_app_mb'] = round(sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(TERMS[key]['app']) for f in fs) / 1e6, 1)
        try: res['size_bin_mb'] = round(os.path.getsize(TERMS[key]['bin']) / 1e6, 2)
        except Exception: res['size_bin_mb'] = None
        res['startup'] = startup(key)
        print('  startup', res['startup'], flush=True)
        res['memory'] = memory(key)
        print('  memory', res['memory'], flush=True)
        res['throughput'] = throughput(key)
        print('  throughput', res['throughput'], flush=True)
        out[key] = res
        json.dump(out, open(outpath, 'w'), indent=1)
