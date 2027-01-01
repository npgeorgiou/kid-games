"""Shared places. W = scratch folder (PIECES_WORK, default ~/pieces_work): the mod's files staged from his PC and everything made, never in the repo."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));EB=os.path.dirname(os.path.dirname(HERE))
W=os.environ.get('PIECES_WORK',os.path.expanduser('~/pieces_work')).rstrip('/')+'/'
sys.path.insert(0,os.path.join(EB,'tools','eb2_shields'));sys.path.append(os.path.join(EB,'tools','accessories'))
