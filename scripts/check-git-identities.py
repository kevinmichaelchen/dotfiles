#!/usr/bin/env python3
"""Check the shared Git identity, local overrides, linked worktrees, and ghq root."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

REPO = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix='git-identities-') as temporary:
    home = Path(temporary)
    config_dir = home / '.config/git'
    config_dir.mkdir(parents=True)
    shutil.copy2(REPO / 'dotfiles/.config/git/identity', config_dir / 'identity')
    config = home / '.gitconfig'
    config.write_text('[include]\n    path = ~/.config/git/identity\n')
    env = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_', 'XDG_'))}
    env.update(HOME=temporary, GIT_CONFIG_GLOBAL=str(config), GIT_CONFIG_NOSYSTEM='1')

    def git(path, *args):
        return subprocess.check_output(['git', '-C', str(path), *args], env=env, text=True,
                                       stderr=subprocess.PIPE).strip()

    def identity(path, email):
        for kind in ('AUTHOR', 'COMMITTER'):
            value = git(path, 'var', f'GIT_{kind}_IDENT')
            assert value.startswith(f'Kevin Chen <{email}> '), value

    personal = 'kevinmichaelchen@gmail.com'
    for relative in ('dotfiles', 'dev/github.com/kevinmichaelchen/skills', 'other/project'):
        path = home / relative
        path.mkdir(parents=True)
        git(path, 'init', '-b', 'main')
        identity(path, personal)

    main = home / 'dev/github.com/kevinmichaelchen/skills'
    git(main, 'commit', '--allow-empty', '-m', 'Fixture')
    worktree = home / 'elsewhere-worktree'
    git(main, 'worktree', 'add', '-b', 'fixture', str(worktree))
    identity(worktree, personal)
    git(main, 'config', 'user.email', 'override@example.test')
    identity(main, 'override@example.test')
    assert git(home, 'config', '--path', '--get', 'ghq.root') == str(home / 'dev')

print('Verified the shared author and committer identity, worktrees, local overrides, and ghq root')
