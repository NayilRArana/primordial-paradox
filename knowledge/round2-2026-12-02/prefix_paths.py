with open('D:/Temp/pp-tmp/r2_paths.txt', encoding='utf-8') as fh:
    paths = [l.strip() for l in fh if l.strip()]
with open('D:/Temp/pp-tmp/r2_paths_prefixed.txt', 'w', encoding='utf-8', newline='\n') as fh:
    for p in paths:
        fh.write('projects/primordial-paradox/' + p + '\n')
print(len(paths), "paths prefixed")
