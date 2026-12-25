#!/usr/bin/env python3
"""Builds ../../unit_maker.html from template.html, unit_data.json (export_data.py) and the repo's copy of three.js."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
read = lambda p: open(p, encoding="utf-8").read()
page = read("template.html").replace("/*DATA*/", read("unit_data.json").replace("</", "<\\/")).replace("/*THREE*/", read("../../../../games/domatiakia/lib/three.min.js").replace("</script", "<\\/script"))
open("../../unit_maker.html", "w", encoding="utf-8").write(page)
print("unit_maker.html", round(len(page) / 1e6, 2), "MB")
