# Iron Raptor Lowpoly

[![Tests](https://github.com/khanjal/iron-raptor-lowpoly/actions/workflows/tests.yml/badge.svg)](https://github.com/khanjal/iron-raptor-lowpoly/actions/workflows/tests.yml)
[![Pages](https://github.com/khanjal/iron-raptor-lowpoly/actions/workflows/pages.yml/badge.svg)](https://khanjal.github.io/iron-raptor-lowpoly/)
[![Release](https://img.shields.io/github/v/release/khanjal/iron-raptor-lowpoly?include_prereleases)](https://github.com/khanjal/iron-raptor-lowpoly/releases)

[![Quality gate](https://sonarcloud.io/api/project_badges/measure?project=khanjal_iron-raptor-lowpoly&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=khanjal_iron-raptor-lowpoly)
[![Bugs](https://sonarcloud.io/api/project_badges/measure?project=khanjal_iron-raptor-lowpoly&metric=bugs)](https://sonarcloud.io/summary/overall?id=khanjal_iron-raptor-lowpoly)
[![Vulnerabilities](https://sonarcloud.io/api/project_badges/measure?project=khanjal_iron-raptor-lowpoly&metric=vulnerabilities)](https://sonarcloud.io/summary/overall?id=khanjal_iron-raptor-lowpoly)

[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Models: CC BY 4.0](https://img.shields.io/badge/models-CC%20BY%204.0-green)](LICENSE-MODELS)

![Made with Blender](https://img.shields.io/badge/made%20with-Blender%20%2B%20Python-orange?logo=blender&logoColor=white)
![Built with Claude Code](https://img.shields.io/badge/built%20with-Claude%20Code-8A63D2)
`site/` is a static page (no build step, no framework; three.js is vendored under `site/vendor/three`, MIT) that browses 1,631 of the models: search as you type, a category tree, tag chips that filter together, a thumbnail grid and a 3D viewer with orbit / zoom / pan, a variant switcher, a choice of parts where a model has them (the buck's antlers: spike to 10-point, or none), doors / drawers / lids you click to open (and an "Open all" button), a walk-through building's storeys ("Show": the whole building, or up to a floor, to look into the rooms) and, for animals and people, a clip dropdown (Idle, Walk, Trot, Run, Sit; the tom turkey's Display) with a speed slider. `#GV_Sedan_01` in the URL opens a model; the filters are in the query string. It works at phone width, where the model stays in view while its settings scroll.
