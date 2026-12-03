import os, shutil, subprocess

SHARED = 'D:/AI Agent Automations/Shared'
TARGET = 'D:/Temp/pp-gate-parent'

def run(cmd, cwd=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    print('$', ' '.join(cmd), '->', r.returncode)
    return r

subprocess.run(['git', 'worktree', 'remove', '--force', TARGET], capture_output=True, cwd=SHARED)
if os.path.exists(TARGET):
    shutil.rmtree(TARGET)
r = run(['git', 'worktree', 'add', '--detach', TARGET, 'HEAD'], cwd=SHARED)
if r.returncode != 0:
    print(r.stderr[-1500:])
    raise SystemExit(1)

with open('D:/Temp/pp-tmp/r2_paths_prefixed.txt', encoding='utf-8') as fh:
    paths = [l.strip() for l in fh if l.strip()]
extra = ['projects/primordial-paradox/data/encounters/all.json']
paths = sorted(set(paths + extra))
for rel in paths:
    src = os.path.join(SHARED, rel.replace('/', os.sep))
    dst = os.path.join(TARGET, rel.replace('/', os.sep))
    if not os.path.exists(src):
        print('missing src:', rel)
        continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
print(f'copied {len(paths)} files')

tree_proj = os.path.join(TARGET, 'projects', 'primordial-paradox')
py = 'C:/Users/naran/AppData/Local/Python/bin/python.exe'
env = dict(os.environ)
env['PP_META_REASONING'] = ''
for cmd in ([py, 'tools/sync_data.py'], [py, 'tools/sync_art.py', '--no-project']):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=tree_proj, env=env)
    print('$', ' '.join(cmd), '->', r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:])

tests = 'tests/test_bake_meta.py tests/test_battle_equip.py tests/test_build_inputs.py tests/test_calm_world.py tests/test_car_park.py tests/test_check_head_builds.py tests/test_corruption.py tests/test_enemy_phases.py tests/test_gun.py tests/test_kirin_calm_equip.py tests/test_lane_g_fixes.py tests/test_map_style.py tests/test_no_network_in_build.py tests/test_police_lifecycle.py tests/test_police_wanted.py tests/test_project.py tests/test_quay_collision.py tests/test_r2_round2.py tests/test_ship_interior.py tests/test_shop_menu.py tests/test_slice_story.py tests/test_spawn_handles.py tests/test_storm_gate.py tests/test_sync_art.py tests/test_wessex_court.py'
r = subprocess.run([py, '-m', 'pytest', '-q', '-p', 'no:cacheprovider'] + tests.split(), capture_output=True, text=True, cwd=tree_proj, env=env)
print('PYTEST exit', r.returncode)
out = r.stdout + r.stderr
print(out[-2500:])
with open('D:/Temp/pp-tmp/gate_repro_parent.log', 'w', encoding='utf-8') as fh:
    fh.write(out)
