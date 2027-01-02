"""Draws the terminal intro and the project cards for the profile README.

Palette comes from promax.dev's Mithila illustrations: red #D85D66 with ochre #E7B84D,
on GitHub's dark background so the cards sit flush on the profile page.
Usage: python3 cards.py            (animated terminal)
       python3 cards.py --static   (no animation, for previews)
"""
import html
import os
import sys
import textwrap

OUT = os.environ.get('OUT_DIR', 'dist')
ANIMATE = '--static' not in sys.argv

RED, OCHRE = '#D85D66', '#E7B84D'
BG, PANEL, LINE = '#0D1117', '#161B22', '#30363D'
HEAD, BODY, MUTED = '#F0F6FC', '#C9D1D9', '#8B949E'
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
esc = html.escape

# One card per featured repo: file, label, motif, title, one-line pitch, tags, corner note.
CARDS = [
    ('fluffy.svg', 'framework', 'tree', 'Fluffy',
     'A small React framework built to show how routing, server rendering and hydration fit together, with a trace panel for every request.',
     ['ssr', 'hydration', 'vite'], 'site ↗'),
    ('void-gladiator.svg', 'terminal game', 'grid', 'Void Gladiator',
     'Top-down ASCII arena shooter that runs in your terminal, on a deterministic fixed-tick simulation loop.',
     ['nx', 'ansi', 'vitest'], 'play in tty'),
    ('hanging-queen.svg', 'chess trainer', 'queen', 'Hanging Queen',
     'Replays your Chess.com and Lichess games, stops before each big mistake, and lets you play out the better move.',
     ['react', 'stockfish', 'wasm'], 'live ↗'),
    ('dotfiles.svg', 'dev environment', 'panes', 'dotfiles',
     'Terminal-first macOS setup: Ghostty, tmux, Neovim and Claude Code, with one tmux session per project and git worktrees per task.',
     ['tmux', 'neovim', 'claude code'], 'make doctor'),
    ('blog.svg', 'writing', 'lines', 'promax.dev',
     'Personal site and writing home: essays on software internals, notes, and project writeups. Plain, fast and Mithila-flavoured.',
     ['astro', 'mdx', 'netlify'], 'read ↗'),
    ('advent-of-code.svg', 'puzzles', 'stars', 'Advent of Code',
     'Every puzzle solved twice, once in TypeScript and once in C, with a shared scaffold for each day.',
     ['typescript', 'c', 'make'], '2022 · 2024 · 2026'),
]


def motif(kind):
    """Faint decoration in the bottom-right corner of a card."""
    if kind == 'tree':  # route tree
        pts = [(352, 138), (326, 172), (378, 172), (312, 196), (340, 196), (392, 196)]
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5)]
        s = ''.join(f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[b][0]}" y2="{pts[b][1]}" stroke="{RED}" stroke-opacity=".28" stroke-width="2"/>' for a, b in edges)
        return s + ''.join(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{OCHRE if i == 0 else RED}" opacity=".45"/>' for i, (x, y) in enumerate(pts))
    if kind == 'grid':  # ascii arena
        rows = ['#########', '#  @   x#', '#   x   #', '#########']
        return ''.join(f'<text x="318" y="{148 + i * 15}" xml:space="preserve" font-family="{MONO}" font-size="13" fill="{RED}" opacity=".32">{esc(r)}</text>' for i, r in enumerate(rows))
    if kind == 'queen':  # a queen on a corner of the board
        squares = ''.join(f'<rect x="{326 + c * 18}" y="{140 + r * 18}" width="18" height="18" fill="{RED}" opacity=".16"/>' for r in range(3) for c in range(4) if (r + c) % 2)
        return squares + (f'<g fill="{OCHRE}" opacity=".5"><path d="M346 158 L352 176 L372 176 L378 158 L369 167 L362 153 L355 167Z"/><rect x="351" y="179" width="22" height="4" rx="1.5"/>'
                          '<circle cx="346" cy="156" r="2.5"/><circle cx="362" cy="151" r="2.5"/><circle cx="378" cy="156" r="2.5"/></g>')
    if kind == 'panes':  # tmux panes
        return (f'<rect x="318" y="136" width="80" height="58" rx="5" fill="none" stroke="{RED}" stroke-opacity=".35" stroke-width="2"/>'
                f'<line x1="358" y1="136" x2="358" y2="194" stroke="{RED}" stroke-opacity=".35" stroke-width="2"/>'
                f'<line x1="358" y1="165" x2="398" y2="165" stroke="{RED}" stroke-opacity=".35" stroke-width="2"/>'
                f'<rect x="324" y="186" width="6" height="2" fill="{OCHRE}" opacity=".6"/>')
    if kind == 'lines':  # text lines
        ws = [70, 54, 76, 40]
        return ''.join(f'<rect x="{326}" y="{146 + i * 13}" width="{w}" height="4" rx="2" fill="{RED if i else OCHRE}" opacity=".3"/>' for i, w in enumerate(ws))
    if kind == 'stars':
        pts = [(330, 150, 6), (366, 140, 4), (390, 168, 7), (350, 186, 4)]
        return ''.join(f'<path d="M{x} {y - r} L{x + r * .3:.1f} {y - r * .3:.1f} L{x + r} {y} L{x + r * .3:.1f} {y + r * .3:.1f} L{x} {y + r} L{x - r * .3:.1f} {y + r * .3:.1f} L{x - r} {y} L{x - r * .3:.1f} {y - r * .3:.1f}Z" fill="{OCHRE}" opacity=".45"/>' for x, y, r in pts)
    return ''


def glow(w, h, strength):
    return (f'<defs><radialGradient id="glow" cx="1" cy="0" r="0.9">'
            f'<stop offset="0" stop-color="{RED}" stop-opacity="{strength}"/>'
            f'<stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{BG}" stroke="{LINE}"/>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="url(#glow)"/>')


def card(fn, label, kind, title, pitch, tags, corner):
    W, H = 420, 210
    body = ''.join(
        f'<text x="24" y="{98 + i * 19}" font-family="{SANS}" font-size="13.5" fill="{BODY}">{esc(line)}</text>'
        for i, line in enumerate(textwrap.wrap(pitch, 50)[:3]))
    x, chips = 24, ''
    for t in tags:
        w = len(t) * 6.6 + 18
        chips += (f'<rect x="{x}" y="164" width="{w:.0f}" height="22" rx="11" fill="{PANEL}" stroke="{LINE}"/>'
                  f'<text x="{x + w / 2:.0f}" y="179" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{BODY}">{esc(t)}</text>')
        x += w + 8
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           f'{glow(W, H, .2)}{motif(kind)}'
           f'<rect x="24" y="27" width="8" height="8" rx="1.5" fill="{RED}" transform="rotate(45 28 31)"/>'
           f'<text x="42" y="35" font-family="{MONO}" font-size="11" letter-spacing="1.2" fill="{MUTED}">{esc(label.upper())}</text>'
           f'<text x="{W - 24}" y="35" text-anchor="end" font-family="{MONO}" font-size="11" fill="{OCHRE}">{esc(corner)}</text>'
           f'<text x="24" y="70" font-family="{SANS}" font-size="23" font-weight="700" fill="{HEAD}">{esc(title)}</text>'
           f'{body}{chips}</svg>')
    with open(os.path.join(OUT, fn), 'w') as f:
        f.write(svg)


TERMINAL = [
    ('$', 'whoami'),
    ('', 'ashish nandan singh · engineering lead · frontend + platform · delhi ncr'),
    ('$', 'cat focus.txt'),
    ('', 'frontend platforms: monorepos, build tooling, the framework layer'),
    ('', 'learning by rebuilding: a react framework, a terminal game, my dev setup'),
    ('$', 'ls ~/now'),
    ('', 'fluffy/   void-gladiator/   hanging-queen/   promax.dev/'),
    ('$', 'cat contact.txt'),
    ('', 'happy to talk about interesting problems  →  linkedin.com/in/ashish-nandan-singh'),
]


def terminal():
    W, top, step = 840, 74, 24
    rows = ''
    for i, (prompt, text) in enumerate(TERMINAL):
        y = top + i * step
        style = f' style="opacity:0;animation:in .25s {0.35 + i * 0.32:.2f}s forwards"' if ANIMATE else ''
        if prompt:
            rows += (f'<g{style}><text x="28" y="{y}" font-family="{MONO}" font-size="14" fill="{RED}">❯</text>'
                     f'<text x="48" y="{y}" font-family="{MONO}" font-size="14" font-weight="600" fill="{HEAD}">{esc(text)}</text></g>')
        else:
            rows += f'<g{style}><text x="48" y="{y}" font-family="{MONO}" font-size="14" fill="{BODY}">{esc(text)}</text></g>'
    yc = top + len(TERMINAL) * step
    delay = 0.35 + len(TERMINAL) * 0.32
    cursor = f' style="opacity:0;animation:in .2s {delay:.2f}s forwards, blink 1s {delay + .2:.2f}s step-end infinite"' if ANIMATE else ''
    H = yc + 28
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           '<style>@keyframes in{to{opacity:1}}@keyframes blink{50%{opacity:0}}</style>'
           f'{glow(W, H, .14)}<path d="M1 44 H{W - 1}" stroke="{LINE}"/>'
           '<circle cx="26" cy="23" r="6" fill="#FF5F57" opacity=".85"/><circle cx="46" cy="23" r="6" fill="#FEBC2E" opacity=".85"/><circle cx="66" cy="23" r="6" fill="#28C840" opacity=".85"/>'
           f'<text x="{W / 2:.0f}" y="27" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">ashish@tmux: ~</text>'
           f'{rows}<rect x="28" y="{yc - 13}" width="9" height="17" fill="{RED}"{cursor}/></svg>')
    with open(os.path.join(OUT, 'terminal.svg'), 'w') as f:
        f.write(svg)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for c in CARDS:
        card(*c)
    terminal()
    print(f'wrote {len(CARDS)} cards + terminal to {OUT}/')
