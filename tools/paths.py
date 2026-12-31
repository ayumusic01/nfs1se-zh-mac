"""Configurable paths for the Simplified Chinese localisation toolchain.

Every location can be overridden with an environment variable; by default the
layout follows scripts/build.sh:
  <root>/upstream   upstream Spirited Drive checkout (patched by patches/)
  <root>/cd         extracted files of the player's own The Need for Speed SE CD
  <root>/work       generated intermediate + bilingual QFS output
"""
import os

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get('NFSSE_ZH_ROOT', os.path.join(TOOLS, '..')))
CD = os.path.abspath(os.environ.get('NFSSE_CD', os.path.join(ROOT, 'cd')))
SRC = os.path.abspath(os.environ.get('SPIRITED_DRIVE_SRC', os.path.join(ROOT, 'upstream')))
WORK = os.path.abspath(os.environ.get('NFSSE_WORK', os.path.join(ROOT, 'work')))
OUTDIR = os.path.abspath(os.environ.get('NFSSE_OUT', os.path.join(WORK, 'zh_bilingual_out')))
TOOL = os.path.join(TOOLS, 'qfs_tool')
RENDER = os.path.join(TOOLS, 'render_zh_bitmap.swift')
