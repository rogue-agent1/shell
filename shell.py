#!/usr/bin/env python3
"""Tiny shell with pipes, redirects, and builtins."""
import sys, os, subprocess, shlex
BUILTINS={'cd':lambda args:os.chdir(args[0] if args else os.path.expanduser('~')),
          'pwd':lambda args:print(os.getcwd()),
          'exit':lambda args:sys.exit(0),
          'echo':lambda args:print(' '.join(args)),
          'export':lambda args:os.environ.update(dict(a.split('=',1) for a in args if '=' in a))}
def execute(cmd):
    # Handle pipes
    if '|' in cmd:
        parts=cmd.split('|'); prev=None
        for i,part in enumerate(parts):
            args=shlex.split(part.strip())
            stdin=prev; stdout=subprocess.PIPE if i<len(parts)-1 else None
            p=subprocess.Popen(args,stdin=stdin,stdout=stdout)
            prev=p.stdout
        p.wait(); return
    args=shlex.split(cmd)
    if not args: return
    # Handle redirects
    stdout=None; stdin=None
    if '>' in args: i=args.index('>'); stdout=open(args[i+1],'w'); args=args[:i]
    if '<' in args: i=args.index('<'); stdin=open(args[i+1]); args=args[:i]
    if args[0] in BUILTINS: BUILTINS[args[0]](args[1:]); return
    try: subprocess.run(args,stdin=stdin,stdout=stdout)
    except FileNotFoundError: print(f"sh: {args[0]}: not found")
if len(sys.argv)>1: execute(' '.join(sys.argv[1:]))
else:
    while True:
        try: cmd=input(f"$ "); execute(cmd)
        except (EOFError,KeyboardInterrupt): print(); break
